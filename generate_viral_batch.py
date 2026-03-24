import json
import os
import subprocess
from generate_video_module import generate_single_video

# --- CONFIG ---
SCORED_IDEAS_PATH = "fascia-app/public/scored_ideas.json"

def main():
    if not os.path.exists(SCORED_IDEAS_PATH):
        print("Scored ideas not found.")
        return

    with open(SCORED_IDEAS_PATH, 'r', encoding='utf-8') as f:
        ideas = json.load(f)

    # Sort by score descending and take top 3
    top_ideas = sorted(ideas, key=lambda x: x.get('score', 0), reverse=True)[:3]

    results = []
    for idea in top_ideas:
        print(f"\n--- Producing: {idea['theme']} (Score: {idea['score']}) ---")
        
        # Construct a high-quality aesthetic search query based on the idea
        char_name = idea['video'].split('(')[0].split('-')[0].strip()
        search_query = f"ytsearch1:{char_name} aesthetic cinematic edit 4k"
        
        post_config = {
            "id": idea['id'],
            "video_query": search_query,
            "upper": idea['upper'],
            "lower": idea['lower'],
            "start": "00:00:10", # Often a good spot for edits
            "duration": 7
        }
        
        video_path = generate_single_video(post_config)
        if video_path:
            results.append(video_path)

    if results:
        print(f"\nBatch complete. Opening {len(results)} videos...")
        subprocess.run(["open"] + results)
    else:
        print("\nNo videos generated successfully.")

if __name__ == "__main__":
    main()
