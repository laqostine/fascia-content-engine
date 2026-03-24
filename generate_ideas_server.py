import os
import json
import google.generativeai as genai
from dotenv import load_dotenv

# Ensure we load the .env file from the current directory
load_dotenv()

MODEL_NAME = 'gemini-1.5-flash' # Using flash for reliability in production

def generate_refined_ideas():
    # Explicitly prioritize the environment variable, then fall back to the .env file
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        print("Error: GOOGLE_API_KEY not found in environment.")
        return

    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(MODEL_NAME)

    prompt = """
    Sen dünyanın en iyi sosyal medya stratejistisin. İki farklı hesap için 5'er adet (toplam 10) viral içerik fikri üret.
    
    HESAP 1: @mentorasai (Mentoras AI)
    - STRATEJİ: %80 oranında Mentoras'tan BAHSETMEYEN, tamamen viral ve relatable öğrenci meme'leri. %20 oranında (sadece 1 post) direkt Mentoras promo.
    - TEMA: TYT/AYT stresi, Reddit/r/liseliler tarzı absürt dertler, deneme batırma, uykusuzluk.
    - TON: Samimi, öğrenci dilinde, komik ama acı gerçekçi.
    - VIDEO: Viral meme template'leri (Pedro Pascal, Kevin Hart, yorgun kediler, ofis sahneleri vb.)
    - HOOK STİLİ: Karma (POV, 'nasıl hissettiriyor', 'anladığın o an').
    - ALT HOOK: Direkt, sert, eylem odaklı. Parantezsiz.

    HESAP 2: @dogruyuarayanadam (Berakleitos)
    - STRATEJİ: Tamamen kişisel ve relatable. Filozof isimlerini (Nietzsche, Heidegger vb.) KANCALARDA ASLA geçirme.
    - TON: Otoriter, melankolik, gerçekçi, içe dönük ve 'acı gerçekleri yüzüne vuran' (tough love).
    - FİLOZOF TEMELLERİ: Carl Jung (Gölge), Heidegger (Ölüm bilinci), Stoacılık.
    - FORMUL: 1. Video Fikri (Gosling, Shelby, White vb.), 2. Üst Hook, 3. Alt Hook (Parantez içinde), 4. Caption.

    FORMAT (Sadece JSON dön):
    {
        "mentoras": [
            {"id": 1, "style": "POV", "upper": "Üst metin", "video": "Meme karakter adı", "lower": "Alt hook", "theme": "Öğrenci Gerçekliği", "is_promo": false, "caption": "Caption metni"},
            ...
        ],
        "berakleitos": [
            {"id": 6, "style": "Hissiyat", "upper": "Üst metin", "video": "Film karakter adı", "lower": "Alt hook", "theme": "Kişisel Dönüşüm", "caption": "Caption metni"},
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
    
    # Also sync to dashboard public
    dashboard_path = 'content-dashboard/public/content_ideas.json'
    os.makedirs(os.path.dirname(dashboard_path), exist_ok=True)
    with open(dashboard_path, 'w', encoding='utf-8') as f:
        json.dump(ideas, f, ensure_ascii=False, indent=4)
    
    print(f"10 yeni fikir üretildi.")

if __name__ == "__main__":
    generate_refined_ideas()
