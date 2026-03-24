import json
import os
import subprocess
from generate_video_module import generate_single_video

# --- CONFIG ---
SCORED_IDEAS_PATH = "fascia-app/public/content_ideas.json"

def get_scenepack_query(video_desc, account_type):
    """
    Constructs a specific yt-dlp search query for high-quality, text-free clips.
    """
    if account_type == "mentoras":
        # For memes, we want the specific viral template
        if "Pedro Pascal" in video_desc:
            return "ytsearch1:Pedro Pascal laughing then crying meme green screen original"
        elif "Kevin Hart" in video_desc:
            return "ytsearch1:Kevin Hart staring blankly meme green screen"
        elif "kedi" in video_desc.lower() or "cat" in video_desc.lower():
            return "ytsearch1:tired cat staring computer meme green screen"
        elif "Homelander" in video_desc:
            return "ytsearch1:Homelander staring mirror meme green screen"
        elif "Walter White" in video_desc:
            return "ytsearch1:Walter White we need to cook meme template"
        elif "Shelby" in video_desc: # For the student struggle one
             return "ytsearch1:Thomas Shelby sigma male grindset meme template"
        else:
            return f"ytsearch1:{video_desc} meme green screen"
            
    else: # berakleitos
        # For cinematic posts, we want clean scenepacks without text
        base_query = ""
        if "Ryan Gosling" in video_desc or "Drive" in video_desc:
            base_query = "Ryan Gosling Drive scenepack no text logless 4k"
        elif "Thomas Shelby" in video_desc:
            base_query = "Thomas Shelby Peaky Blinders scenepack no text 4k"
        elif "Walter White" in video_desc:
            base_query = "Walter White Breaking Bad Ozymandias scenepack no text"
        elif "Evangelion" in video_desc or "Shinji" in video_desc:
            base_query = "Shinji Ikari Neon Genesis Evangelion scenepack no text aesthetic"
        elif "Blade Runner" in video_desc:
            base_query = "Blade Runner 2049 Officer K snow scenepack no text"
        elif "Batman" in video_desc or "Robert Pattinson" in video_desc:
            base_query = "The Batman Robert Pattinson rain scenepack no text"
        else:
            base_query = f"{video_desc} cinematic scenepack no text"
            
        return f"ytsearch1:{base_query}"

def main():
    if not os.path.exists(SCORED_IDEAS_PATH):
        print("Ideas file not found.")
        return

    with open(SCORED_IDEAS_PATH, 'r', encoding='utf-8') as f:
        data = json.load(f)

    all_ideas = []
    if "mentoras" in data:
        all_ideas.extend([(item, "mentoras") for item in data["mentoras"]])
    if "berakleitos" in data:
        all_ideas.extend([(item, "berakleitos") for item in data["berakleitos"]])

    results = []
    for idea, account_type in all_ideas:
        print(f"\n--- Processing: {idea['theme']} ({account_type}) ---")
        
        search_query = get_scenepack_query(idea['video'], account_type)
        print(f"Search Query: {search_query}")
        
        post_config = {
            "id": f"{account_type}_{idea['id']}",
            "video_query": search_query,
            "upper": idea['upper'],
            "lower": idea['lower'],
            "start": "00:00:00" if account_type == "mentoras" else "00:00:10", # Memes start at 0, scenes usually need skipping intro
            "duration": 7
        }
        
        video_path = generate_single_video(post_config)
        if video_path:
            results.append(video_path)

    if results:
        print(f"\nBatch complete. Generated {len(results)} videos.")
        # Optional: Open all generated videos
        # subprocess.run(["open"] + results)
    else:
        print("\nNo videos generated successfully.")

if __name__ == "__main__":
    main()
