import os
import requests
import json
import datetime
from generate_video_module import generate_single_video # Import the video generation function

# --- CONFIGURATION ---
POSTIZ_API_KEY = os.getenv("POSTIZ_API_KEY")
POSTIZ_BASE_URL = "https://api.postiz.com/public/v1"

# Real Integration IDs for your accounts
ID_BERAKLEITOS = "cmmsxt7g60p1qo60yapgyuk9y"
ID_MENTORASAI  = "cmmsxn2gb0p0wo60y6ptmx2hk"

# Define posts to be generated and scheduled
POSTS_TO_PROCESS = [
    {
        "id": "mentoras_promo_procrastination_orchestrated",
        "target_id": ID_MENTORASAI, # Real ID
        "video_url_direct": "https://www.learningcontainer.com/wp-content/uploads/2020/05/sample-mp4-file.mp4",
        "start": "00:00:00",
        "upper": "POV: 'Sadece 5 dakika' mola vermek için telefonu eline aldığında, aradan 2 saat geçtiğini ve hala aynı koltukta oturduğunu fark edersin :",
        "lower": "Masaya otur. Bahane üretmek, kendini bitirmektir.", 
        "caption_body": "Herkesin yaşadığı o an... Telefonu eline alıp 'sadece bir bakacağım' dediğin ve kendini bir girdabın içinde bulduğun o lanet olası an! 🤦‍♂️ Unutma, en büyük savaş zihinde kazanılır. Başlamak, ertelemenin tek panzehiridir. Mentoras ile o ilk adımı at, gerisini biz hallederiz. #YKS #TYT #AYT #Motivasyon #Erteleme #Mentoras #Disiplin",
        "duration": 7
    },
    {
        "id": "philosophical_hustle_lie_orchestrated",
        "target_id": ID_BERAKLEITOS, # Real ID
        "video_url_direct": "https://www.learningcontainer.com/wp-content/uploads/2020/05/sample-mp4-file.mp4",
        "start": "00:00:00",
        "upper": "Deneme sonucunu gördükten sonra, aslında tüm gün 'ders çalışmadığını' sadece kitaplarla ayn odada bulunduğunu anladığın o saniye :",
        "lower": "(Kendini kandırmak, bir başkasını kandırmaktan daha kolaydır. - Nietzsche)", 
        "caption_body": "Hustle kültürü sana ne kadar 'meşgul' olduğunu söylüyor? Peki gerçekten ne kadar 'üretken'sin? Kendini kandırmak, çoğu zaman rahatlatıcı gelse de, gerçekle yüzleştiğinde can yakar. Nietzsche'nin dediği gibi: 'Kendini kandırmak, bir başkasını kandırmaktan daha kolaydır.' Ne kadar acı değil mi? #Felsefe #Nietzsche #Gerçek #KişiselGelişim #Psikoloji",
        "duration": 7
    }
]

# --- POSTIZ API FUNCTIONS ---
def postiz_api_call(method, endpoint, headers=None, data=None, files=None):
    if not POSTIZ_API_KEY:
        print("Error: POSTIZ_API_KEY not set in environment variables.")
        return None

    url = f"{POSTIZ_BASE_URL}{endpoint}"
    if headers is None:
        headers = {}
    headers["Authorization"] = POSTIZ_API_KEY

    try:
        if method == "GET":
            response = requests.get(url, headers=headers)
        elif method == "POST":
            if files:
                response = requests.post(url, headers=headers, data=data, files=files)
            else:
                headers["Content-Type"] = "application/json"
                response = requests.post(url, headers=headers, data=json.dumps(data))
        else:
            print(f"Unsupported HTTP method: {method}")
            return None
        
        response.raise_for_status() # Raise an exception for HTTP errors
        return response.json()

    except requests.exceptions.RequestException as e:
        print(f"Postiz API error ({method} {endpoint}): {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"Response: {e.response.text}")
        return None

def upload_media_to_postiz(file_path):
    print(f"Uploading media {file_path} to Postiz...")
    with open(file_path, 'rb') as f:
        files = {'file': f}
        response = postiz_api_call("POST", "/upload", files=files)
        if response and response.get('fileId'):
            print(f"Media uploaded, fileId: {response['fileId']}")
            return response['fileId']
        print(f"Media upload failed for {file_path}.")
    return None

def schedule_post_via_postiz(channel_id, caption, file_id=None, schedule_time=None):
    print(f"Scheduling post for channel {channel_id}...")
    
    post_data = {
        "type": "schedule",
        "date": schedule_time.isoformat() + ".000Z" if schedule_time else (datetime.datetime.now() + datetime.timedelta(minutes=5)).isoformat() + ".000Z", # Schedule 5 mins from now if not specified
        "posts": [
            {
                "integration": {"id": channel_id},
                "value": [{"content": caption}]
            }
        ]
    }
    if file_id:
        post_data["posts"][0]["value"][0]["image"] = [{"id": file_id}] # Use "image" for video too

    response = postiz_api_call("POST", "/posts", data=post_data)
    if response:
        print(f"Post scheduled successfully! Response: {response}")
        return True
    print("Post scheduling failed.")
    return False

# --- MAIN ORCHESTRATOR LOGIC ---
if __name__ == "__main__":
    if not POSTIZ_API_KEY:
        print("Please set the POSTIZ_API_KEY environment variable.")
        exit(1)
    if TARGET_CHANNEL_ID == "YOUR_INSTAGRAM_CHANNEL_ID":
        print("Please update TARGET_CHANNEL_ID in the script with your actual Postiz Instagram channel ID.")
        print("You can get it by calling the /integrations API endpoint.")
        exit(1)

    print("Starting content orchestration...")
    for post_config in POSTS_TO_PROCESS:
        video_file_path = generate_single_video(post_config)
        
        if video_file_path:
            # Step 1: Upload video to Postiz
            uploaded_file_id = upload_media_to_postiz(video_file_path)
            
            if uploaded_file_id:
                # Step 2: Schedule the post
                full_caption = f"{post_config['upper']}

{post_config['lower']}

{post_config['caption_body']}"
                # Schedule 10 minutes from now for testing
                schedule_time = datetime.datetime.now() + datetime.timedelta(minutes=10) 
                
                schedule_post_via_postiz(TARGET_CHANNEL_ID, full_caption, uploaded_file_id, schedule_time)
            
            # Clean up local video file after processing
            if os.path.exists(video_file_path):
                os.remove(video_file_path)
        else:
            print(f"Skipping Post {post_config['id']} due to video generation failure.")

    print("
Content orchestration process finished.")
