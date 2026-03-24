import os, json, time, requests, chromadb, dotenv
from google import genai
from apify_client import ApifyClient

# Load env for local testing, though we hardcode for server reliability
dotenv.load_dotenv("/home/timtal/fascia-content-engine/.env")
KEY = os.getenv("GOOGLE_API_KEY")
APIFY_KEY = os.getenv("APIFY_API_TOKEN")

client = genai.Client(api_key=KEY)
apify_client = ApifyClient(APIFY_KEY)

class CustomEmbedding:
    def __init__(self, client): self.client = client
    def __call__(self, input):
        # Using text-embedding-004 for stable text indexing
        res = self.client.models.embed_content(model='text-embedding-004', contents=input)
        return [e.values for e in res.embeddings]
    def name(self): return "CustomGemini"

embedding_function = CustomEmbedding(client)
chroma_client = chromadb.PersistentClient(path='templates/chroma_db')
collection = chroma_client.get_or_create_collection(name='instagram_templates', embedding_function=embedding_function)

def scrape():
    print('--- 1. Syncing Templates from Instagram ---')
    accounts = ['ramp_agetemplates', 'new_guts', 'uygwa_']
    run_input = {'directUrls': [f'https://www.instagram.com/{acc}/reels/' for acc in accounts], 'resultsLimit': 15}
    run = apify_client.actor('apify/instagram-scraper').call(run_input=run_input)
    
    for item in apify_client.dataset(run['defaultDatasetId']).iterate_items():
        url = item.get('videoUrl') or item.get('url') or item.get('displayUrl')
        if not url: continue
        
        # Filter: 100k views or 5k likes
        if item.get('playCount', 0) < 100000 and item.get('likesCount', 0) < 5000: continue
        
        vid = item.get('id', str(time.time()))
        path = f"templates/raw/{vid}.mp4"
        os.makedirs('templates/raw', exist_ok=True)
        
        if not os.path.exists(path):
            print(f"Downloading {vid}...")
            with open(path, 'wb') as f: f.write(requests.get(url).content)
        
        # Upload and Analyze
        print(f"Analyzing {vid} with Gemini 2.0...")
        with open(path, 'rb') as f:
            f_genai = client.files.upload(file=f, config={'mime_type': 'video/mp4'})
        
        while f_genai.state == 'PROCESSING': 
            time.sleep(2)
            f_genai = client.files.get(name=f_genai.name)
        
        res = client.models.generate_content(
            model='gemini-2.0-flash', # Correct GA name
            contents=['Identify scene details and primary emotion. Return JSON {description, vibe}', f_genai],
            config={'response_mime_type': 'application/json'}
        )
        
        analysis = json.loads(res.text)
        collection.add(
            ids=[vid], 
            documents=[f"Desc: {analysis['description']} Vibe: {analysis['vibe']}"], 
            metadatas=[{'path': path, 'vibe': analysis['vibe'], 'source': item.get('ownerUsername')}]
        )
        print(f"Stored {vid} in RAG DB.")

if __name__ == '__main__':
    scrape()
