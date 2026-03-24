import os
import json
import subprocess
from generate_ideas import generate_refined_ideas
from generate_video_module import generate_single_video

def run_full_batch():
    print("--- 1. 10 Yeni Fikir Üretiliyor (5 Mentoras, 5 Berakleitos) ---")
    generate_refined_ideas()
    
    with open('fascia-app/public/content_ideas.json', 'r') as f:
        ideas = json.load(f)
    
    all_tasks = []
    if "mentoras" in ideas: 
        all_tasks.extend([(i, "mentoras") for i in ideas["mentoras"]])
    if "berakleitos" in ideas: 
        all_tasks.extend([(i, "berakleitos") for i in ideas["berakleitos"]])
    
    print(f"--- 2. {len(all_tasks)} Video İçin Prodüksiyon Başladı ---")
    
    success_count = 0
    for idea, acc_type in all_tasks:
        print(f"\n>> İşleniyor: {idea['theme']} ({acc_type})")
        
        # Daha keskin arama sorguları
        if acc_type == "mentoras":
            query = f"ytsearch1:{idea['video']} meme green screen original"
        else:
            query = f"ytsearch1:{idea['video']} scenepack logless no text 4k"
            
        config = {
            "id": f"{acc_type}_{idea['id']}",
            "video_query": query,
            "upper": idea['upper'],
            "lower": idea['lower'],
            "start": "00:00:02" if acc_type == "mentoras" else "00:00:15",
            "duration": 7
        }
        
        path = generate_single_video(config)
        if path:
            # Dashboard public klasörüne taşı
            dest = f"content-dashboard/public/{path}"
            if os.path.exists(dest): os.remove(dest)
            os.rename(path, dest)
            success_count += 1
            print(f"BAŞARILI: {path}")
        else:
            print(f"BAŞARISIZ: {idea['theme']}")

    print(f"\n--- 3. Vercel'e Senkronize Ediliyor ({success_count} Başarı) ---")
    subprocess.run("cd content-dashboard && npx vercel --prod --yes", shell=True)
    print("--- TÜM SÜREÇ TAMAMLANDI ---")

if __name__ == "__main__":
    run_full_batch()
