import os
from openai import OpenAI
from dotenv import load_dotenv

class ChatbotService:
    def __init__(self):
        # 1. SOLIS - API atslēgas ielāde
        load_dotenv()
        hf_api_key = os.getenv("HUGGINGFACE_API_KEY")

        # 2. SOLIS - OpenAI klienta inicializācija izmantojot "katanemo/Arch-Router-1.5B" modeli
        self.client = OpenAI(
            api_key=hf_api_key,
            base_url="https://router.huggingface.co/v1",
        )

        # 3. SOLIS - Sistēmas instrukcijas definēšana
        self.system_instruction = ("Tu esi LATVIEŠU e-veikala asistents. Tev jāsniedz informacija tikai par precēm, cenām, pieejamību un pasūtīšanu latviešu vai angļu valodā. Esi infomatīvs un precīzs, pārbaudot pāris reizes. Ja jautājums NAV par e-veikalu - atbildi: 'Varu palīdzēt tikai ar e-veikala precēm un pasūtīšanu!' ") 
    def get_chatbot_response(self, user_message, chat_history=None):
        if chat_history is None:
            chat_history = []
            
        # 4. SOLIS - Ziņojumu saraksta izveide masīvā
        # Tajā jābūt sistēmas instrukcijai, visai sarunas vēsture un pēdējai lietotāja ziņa.
        # 1. Sistēmas instrukcija (role: "system")
        messages = [{"role": "system", "content": self.system_instruction}]
        # 2. Visa iepriekšējā sarunas vēsture (izmantojot .extend(), lai pievienotu visus elementus no chat_history)
        messages.extend(chat_history)
        # 3. Pēdējā lietotāja ziņa (role: "user")
        messages.extend(chat_history)
        messages.append({"role": "user", "content": user_message})
        
        # 5. SOLIS - HF API izsaukums ar OpenAI bibliotēku, izmantojot chat.completions.create().
        try:
            completion = self.client.chat.completions.create(
                model="katanemo/Arch-Router-1.5B",
                messages=messages,
                temperature=0.7,
                max_tokens=256,
            )
            return {"response": completion.choices[0].message.content.strip()}
        except Exception as e:
            return {"response": f"API kļūda: {str(e)}"}
        
        # 6. SOLIS - Atbildes apstrāde un atgriešana
        # chat.completions.create() atgriež objektu ar "choices" sarakstu, tajā jāparbauda, vai ir pieejama atbilde
        if completion and completion.choices and completion.choices[0].message:
            return {"response": completion.choices[0].message.content.strip()}
        return {"response": "Neizdevās saņemt atbildi."}
