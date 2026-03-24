import os
import json
import requests
import datetime
from dotenv import load_dotenv

load_dotenv()

# --- CONFIG ---
POSTIZ_API_KEY = os.getenv("POSTIZ_API_KEY")
ID_BERAKLEITOS = os.getenv("ID_BERAKLEITOS")
ID_MENTORASAI  = os.getenv("ID_MENTORASAI")
CONTENT_IDEAS_PATH = "fascia-app/public/content_ideas.json"

def upload_to_postiz(file_path):
    print(f"Uploading media: {file_path}")
    headers = {"Authorization": POSTIZ_API_KEY}
    
    file_name = os.path.basename(file_path)
    with open(file_path, 'rb') as f:
        # Pass the filename explicitly
        files = {"file": (file_name, f, 'video/mp4')}
        res = requests.post("https://api.postiz.com/public/v1/upload", headers=headers, files=files)
    
    if res.status_code == 201:
        data = res.json()
        print(f"Upload successful. ID: {data['id']}")
        return data # ID ve Path içeren objeyi döner
    else:
        print(f"Upload failed: {res.text}")
        return None

def schedule_post(media_data, caption, integration_id, days_offset):
    headers = {
        "Authorization": POSTIZ_API_KEY,
        "Content-Type": "application/json"
    }
    
    # ISO 8601 format: YYYY-MM-DDTHH:mm:ss.000Z
    now = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=days_offset)
    schedule_date = now.strftime("%Y-%m-%dT%H:%M:%S.000Z")
    
    payload = {
        "type": "schedule",
        "date": schedule_date,
        "shortLink": False,
        "tags": [],
        "posts": [{
            "integration": {"id": integration_id},
            "settings": {
                "post_type": "reel",
                "is_reel": true
            },
            "value": [{
                "content": caption,
                "image": [{
                    "id": media_data["id"],
                    "path": media_data["path"]
                }]
            }]
        }]
    }
    
    res = requests.post("https://api.postiz.com/public/v1/posts", headers=headers, json=payload)
    if res.status_code == 201:
        print(f"SUCCESS: Scheduled for +{days_offset} days.")
        return True
    else:
        print(f"Schedule failed: {res.text}")
        return False

import sys
import argparse

# ... existing code (upload_to_postiz, schedule_post, etc.) ...

def schedule_single_post(idea_id, acc_type, days_offset=1):
    if not os.path.exists(CONTENT_IDEAS_PATH): return False
    with open(CONTENT_IDEAS_PATH, 'r', encoding='utf-8') as f:
        data = json.load(f)

    idea = next((i for i in data.get(acc_type, []) if i['id'] == idea_id), None)
    if not idea:
        print(f"Idea {idea_id} not found for {acc_type}")
        return False

    search_dir = 'content-dashboard/public'
    file_name = f"viral_{acc_type}_{idea_id}.mp4"
    file_path = os.path.join(search_dir, file_name)

    if not os.path.exists(file_path):
        print(f"File not found: {file_path}")
        return False

    print(f"\n--- Scheduling: {idea['theme']} ---")
    media_data = upload_to_postiz(file_path)
    if media_data:
        target_id = ID_MENTORASAI if acc_type == 'mentoras' else ID_BERAKLEITOS
        return schedule_post(media_data, idea['caption'], target_id, days_offset)
    return False

def main():
    parser = argparse.ArgumentParser(description='Schedule posts to Postiz')
    parser.add_argument('--id', type=int, help='Idea ID')
    parser.add_argument('--account', type=str, help='Account type (mentoras/berakleitos)')
    parser.add_argument('--offset', type=int, default=1, help='Days offset')
    parser.add_argument('--all', action='store_true', help='Schedule all produced files')
    args = parser.parse_args()

    if args.all:
        # Original logic for batch scheduling
        if not os.path.exists(CONTENT_IDEAS_PATH): return
        with open(CONTENT_IDEAS_PATH, 'r', encoding='utf-8') as f:
            data = json.load(f)

        search_dir = 'content-dashboard/public'
        produced_files = sorted([f for f in os.listdir(search_dir) if f.startswith('viral_') and f.endswith('.mp4')])
        
        offset = 1
        for file_name in produced_files:
            file_path = os.path.join(search_dir, file_name)
            parts = file_name.split('_')
            if len(parts) < 3: continue
            
            acc_type = parts[1]
            try:
                idea_id = int(parts[2].replace('.mp4', '').replace('fix', ''))
            except: continue
            
            idea = next((i for i in data.get(acc_type, []) if i['id'] == idea_id), None)
            if idea:
                print(f"\n--- {idea['theme']} ---")
                media_data = upload_to_postiz(file_path)
                if media_data:
                    target_id = ID_MENTORASAI if acc_type == 'mentoras' else ID_BERAKLEITOS
                    if schedule_post(media_data, idea['caption'], target_id, offset):
                        offset += 1
    elif args.id and args.account:
        schedule_single_post(args.id, args.account, args.offset)
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
