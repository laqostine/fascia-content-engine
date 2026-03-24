import os
import json
import google.generativeai as genai
from dotenv import load_dotenv

# Ensure we load the .env file
load_dotenv()

MODEL_NAME = 'models/gemini-2.5-flash' 

def generate_refined_ideas():
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        print("Error: GOOGLE_API_KEY not found.")
        return

    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(MODEL_NAME)

    prompt = """
    Sen dünyanın en iyi VIRAL içerik stratejistisin. İnsanların scroll yaparken DURAMAYACAĞI 10 içerik fikri üret.
    
    HESAP 1: @mentorasai (Disiplin ve Sınav Odaklı)
    - STRATEJİ: "Tough Love" (Sert Sevgi). Öğrenciyi tokatlayıp masaya oturtan, bahanelerini yüzüne vuran içerikler.
    - KANCA (UPPER): Çok kısa, vurucu, POV veya "Anladığın o an" tarzı. (Max 6 kelime)
    - ALT KANCA (LOWER): Eylem odaklı, sert komut. Parantez İÇERMEZ.
    - CAPTION: Bir "manifesto" gibi. Kısa paragraflar, emojiden kaçın, disiplini yücelt.

    HESAP 2: @berakleitos (Felsefe ve Derinlik)
    - STRATEJİ: "Existential Dread" (Varoluşsal Sancı) ve "Literally Me". 
    - KANCA (UPPER): Derin bir soru veya acı bir gerçek. Filozof adı GEÇMEZ.
    - ALT KANCA (LOWER): (Parantez içinde) ruhun derinliğine hitap eden bir fısıltı gibi.
    - CAPTION: Şiirsel ama ağır. Carl Jung, Nietzsche veya Marcus Aurelius öğretilerini MODERN hayata uyarla.

    FORMAT (Sadece JSON):
    {
        "mentoras": [
            {"id": 1, "style": "Aggressive POV", "upper": "DENEME BATINCA GELEN O HİS", "lower": "ACINI DİSİPLİNE DÖNÜŞTÜR", "theme": "Disiplin", "caption": "..."},
            ...
        ],
        "berakleitos": [
            {"id": 6, "style": "Cinematic Melancholy", "upper": "KALABALIKLARIN İÇİNDE YALNIZSIN", "lower": "(Kaderinden kaçamazsın)", "theme": "Amor Fati", "caption": "..."}
            ...
        ]
    }
    """

    response = model.generate_content(prompt, generation_config={"response_mime_type": "application/json"})
    ideas = json.loads(response.text)
    
    # Path relative to the production script on the server
    output_path = 'fascia-app/public/content_ideas.json'
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(ideas, f, ensure_ascii=False, indent=4)
    
    # Sync to dashboard
    dashboard_path = 'content-dashboard/public/content_ideas.json'
    os.makedirs(os.path.dirname(dashboard_path), exist_ok=True)
    with open(dashboard_path, 'w', encoding='utf-8') as f:
        json.dump(ideas, f, ensure_ascii=False, indent=4)
    
    print(f"10 yeni VIRAL fikir üretildi.")

if __name__ == "__main__":
    generate_refined_ideas()
