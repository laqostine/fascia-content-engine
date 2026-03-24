import os, json, chromadb, dotenv, subprocess, random
import google.generativeai as genai
from generate_ideas import generate_refined_ideas
from generate_video_module import create_adaptive_text_image

dotenv.load_dotenv("/home/timtal/fascia-content-engine/.env")
KEY = os.getenv("GOOGLE_API_KEY")
genai.configure(api_key=KEY)

class StandaloneEmbedding:
    def __call__(self, input):
        res = genai.embed_content(model="models/gemini-embedding-2-preview", content=input, task_type="retrieval_document")
        return res["embedding"]
    def embed_query(self, input): return self.__call__(input)
    def embed_documents(self, input): return self.__call__(input)
    def name(self): return "StandaloneGemini"

chroma_client = chromadb.PersistentClient(path="templates/chroma_db")
collection = chroma_client.get_or_create_collection(name="instagram_templates", embedding_function=StandaloneEmbedding())

def run():
    print("--- [AGENT] GENERATING VIRAL CONCEPTS ---")
    generate_refined_ideas()
    with open("fascia-app/public/content_ideas.json", "r") as f: ideas = json.load(f)
    all_tasks = []
    if "mentoras" in ideas: all_tasks.extend([(i, "mentoras") for i in ideas["mentoras"]])
    if "berakleitos" in ideas: all_tasks.extend([(i, "berakleitos") for i in ideas["berakleitos"]])
    
    success_count = 0
    used_templates = set()

    print(f"--- [PRODUCTION] RENDERING {len(all_tasks)} CINEMATIC VIDEOS ---")
    for idea, acc in all_tasks:
        print(f"\n>> Analyzing Vibe: {idea['theme']} ({acc})")
        
        # Intelligent Search
        results = collection.query(query_texts=[f"{idea['theme']} {idea['upper']} {idea['caption'][:50]}"], n_results=5)
        
        selected_tpl = None
        if results["metadatas"] and results["metadatas"][0]:
            candidates = results["metadatas"][0]
            # Prioritize variety
            for c in candidates:
                if c["path"] not in used_templates:
                    selected_tpl = c["path"]
                    break
            if not selected_tpl: selected_tpl = candidates[random.randint(0, len(candidates)-1)]["path"]
            
            used_templates.add(selected_tpl)
            print(f"   Selected Template: {os.path.basename(selected_tpl)}")
            
            u_img = f"u_{acc}_{idea['id']}.png"
            l_img = f"l_{acc}_{idea['id']}.png"
            out = f"viral_{acc}_{idea['id']}.mp4"
            
            try:
                create_adaptive_text_image(idea['upper'], u_img)
                create_adaptive_text_image(idea['lower'], l_img)
                
                # Pro Cinema FFmpeg Pipeline
                # eq: brightness, contrast, saturation
                # unsharp: sharpens the image
                # scale+crop: ensures 1:1 mobile perfection
                ffmpeg_cmd = [
                    "ffmpeg", "-y", 
                    "-t", "7", "-i", selected_tpl,
                    "-loop", "1", "-t", "7", "-i", u_img,
                    "-loop", "1", "-t", "7", "-i", l_img,
                    "-filter_complex",
                    "[0:v]eq=brightness=0.02:contrast=1.15:saturation=1.25,"
                    "unsharp=3:3:1.2,"
                    "crop='min(iw,ih)':'min(iw,ih)',scale=1080:1080[cropped];"
                    "color=c=black:s=1080x1920[bg];"
                    "[bg][cropped]overlay=(W-w)/2:(H-h)/2[base];"
                    "[1:v]format=rgba,fade=in:st=0.5:d=0.8:alpha=1[v1];"
                    "[2:v]format=rgba,fade=in:st=1.2:d=0.8:alpha=1[v2];"
                    "[base][v1]overlay=0:0[top];"
                    "[top][v2]overlay=0:1500",
                    "-c:v", "libx264", "-preset", "ultrafast", "-crf", "20", "-c:a", "aac", "-shortest", out
                ]
                
                subprocess.run(ffmpeg_cmd, check=True, capture_output=True)
                
                if os.path.exists(out):
                    os.makedirs("content-dashboard/public", exist_ok=True)
                    dest = f"content-dashboard/public/{out}"
                    if os.path.exists(dest): os.remove(dest)
                    os.rename(out, dest)
                    success_count += 1
                    print(f"   SUCCESS: Rendered {out}")
            except Exception as e:
                print(f"   ERROR rendering {idea['theme']}: {e}")
            finally:
                for f in [u_img, l_img]:
                    if os.path.exists(f): os.remove(f)
    
    print(f"\n--- [COMPLETED] {success_count} VIDEOS PRODUCED ---")
    
    if success_count > 0:
        print("--- [SYNC] DEPLOYING TO VERCEL ---")
        token = os.getenv("VERCEL_TOKEN")
        if token:
            subprocess.run(f"cd content-dashboard && npx vercel --prod --token {token} --yes", shell=True)
        else:
            print("ERROR: VERCEL_TOKEN not found in environment. Sync skipped.")

if __name__ == "__main__":
    run()
