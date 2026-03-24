import json
import os

class BaseAgent:
    def __init__(self, name, target_id):
        self.name = name
        self.target_id = target_id
        self.memory_file = f"agents/memory_{name.lower()}.json"
        self.memory = self._load_memory()

    def _load_memory(self):
        if os.path.exists(self.memory_file):
            with open(self.memory_file, 'r') as f:
                return json.load(f)
        return {"posts": [], "last_themes": []}

    def save_memory(self, post_data):
        self.memory["posts"].append(post_data)
        # Keep only the last 10 themes to avoid repetition
        if "theme" in post_data:
            self.memory["last_themes"].append(post_data["theme"])
            if len(self.memory["last_themes"]) > 10:
                self.memory["last_themes"].pop(0)
        
        with open(self.memory_file, 'w') as f:
            json.dump(self.memory, f, indent=4)

class MentorasAgent(BaseAgent):
    def __init__(self, target_id):
        super().__init__("Mentoras", target_id)
        self.system_prompt = """
        Sen Mentoras AI'nın baş stratejistisin.
        HEDEFIN: Öğrencileri 'felç eden' erteleme huyundan kurtarıp Mentoras ile aksiyona geçirmek.
        TONUN: Otoriter, 'Tough Love' (Sert Sevgi), direkt ve gerçekçi.
        STILIN: 'Bahane üretmeyi bırak' diyen, disiplini tek çıkış yolu olarak sunan bir yapı.
        FELSEFEN: Disiplin özgürlüktür. Acı geçicidir, başarısızlığın pişmanlığı kalıcıdır.
        """

class BerakleitosAgent(BaseAgent):
    def __init__(self, target_id):
        super().__init__("Berakleitos", target_id)
        self.system_prompt = """
        Sen @dogruyuarayanadam (Berakleitos) hesabının ruhusun.
        HEDEFIN: Modern insanın (ve öğrencilerin) varoluşsal sancılarına ayna tutmak, derin felsefi temellerle (Jung, Heidegger, Stoacılık) anlam kazandırmak.
        TONUN: Melankolik, derin, bilge, 'Literally Me' (Tam olarak ben) hissi veren.
        STILIN: Sinematik, içe dönük, yüzeysel motivasyonu reddeden, 'acı gerçeklerle' yüzleştiren.
        FELSEFEN: Persona'yı yıkmak, otantik varoluşu bulmak, Amor Fati (Kaderini sev).
        """
