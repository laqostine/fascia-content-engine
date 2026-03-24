import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

class ContentEngine:
    def __init__(self):
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_API_KEY bulunamadı. Lütfen .env dosyasına ekleyin.")
        
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-1.5-flash')

    def generate_post_content(self, agent, topic):
        """
        Agent'ın persona ve hafızasına göre içerik üretir.
        """
        prompt = f"""
        {agent.system_prompt}

        KONU: {topic}
        HAFIZA (Önceki temalar): {agent.memory.get('last_themes', [])}

        GÖREV: Bu konu hakkında @dogruyuarayanadam formatında bir post içeriği üret.
        
        KURALLAR:
        1. Üst Hook: "POV: ..." veya "... nasıl hissettiriyor :" kalıbıyla başlasın.
        2. Alt Hook: Parantez içinde ( ), felsefi bir tokat veya Mentoras için direkt bir eylem cümlesi olsun.
        3. Caption: Mini bir deneme gibi olsun (Sorun -> Felsefe/Psikoloji -> Çözüm/Soru).
        
        ÇIKTI FORMATI (JSON):
        {{
            "upper": "Üst metin",
            "lower": "Alt metin",
            "caption": "Tam açıklama metni",
            "visual_vibe": "Videonun hissi (rage, melancholy, cerebral, meme)"
        }}
        """
        
        response = self.model.generate_content(
            prompt,
            generation_config={"response_mime_type": "application/json"}
        )
        
        content = json.loads(response.text)
        # Belleği güncellemek için temayı kaydet
        agent.save_memory({"theme": topic, "content": content})
        
        return content

import json # For the json.loads inside the method
