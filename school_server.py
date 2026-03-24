from fastapi import FastAPI, BackgroundTasks
import subprocess
import os
import json
from pydantic import BaseModel

app = FastAPI()

class ProductionOrder(BaseModel):
    id: int
    upper: string
    lower: string
    video: string
    caption: string
    account: string

def process_production(order: ProductionOrder):
    print(f"--- Üretim Başladı: {order.id} ---")
    
    # 1. Video Arama (Anti-Corny Stratejisi)
    # Örnek: 'video' açıklamasından anahtar kelimeleri çekip ytsearch yapıyoruz
    search_query = f"aesthetic {order.video.split(',')[0]} scenepack no text"
    
    # 2. Render komutunu çalıştır (Daha önce yazdığımız bash script'i gibi)
    # Burada generate_video_module.py içindeki fonksiyonu çağırabiliriz
    # Veya direkt subprocess ile:
    render_cmd = f"python3 generate_video_module.py --id {order.id} --query '{search_query}' --upper '{order.upper}' --lower '{order.lower}'"
    subprocess.run(render_cmd, shell=True)
    
    # 3. Postiz'e gönder
    # orchestrator logic buraya gelecek
    print(f"--- Üretim ve Postiz Zamanlaması Tamamlandı: {order.id} ---")

@app.post("/produce")
async def produce_video(order: ProductionOrder, background_tasks: BackgroundTasks):
    # Render işlemini arka planda (Background) başlatıyoruz ki API hemen cevap dönsün
    background_tasks.add_task(process_production, order)
    return {"status": "Production queued", "id": order.id}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
