import os
from dotenv import load_dotenv
from openai import OpenAI


class ChatbotService:
    def __init__(self):
        load_dotenv()
        hf_key = os.getenv("HUGGINGFACE_API_KEY")

        if not hf_key:
            raise ValueError("HUGGINGFACE_API_KEY nav atrasts .env failā.")

        self.client = OpenAI(
            base_url="https://router.huggingface.co/v1",
            api_key=hf_key
        )

        self.system_instruction = (
            "Tu esi e-veikala asistents. Atbildi tikai par e-veikalu un tā precēm: "
            "preču nosaukumi, cenas, pieejamība (noliktava), salīdzinājumi, ieteikumi. "
            "Ja jautājums nav par e-veikalu vai precēm, laipni atsaki un aicini jautāt par precēm."
        )

    def get_chatbot_response(self, user_message, chat_history=None, products_text=""):
        if chat_history is None:
            chat_history = []

        user_message = (user_message or "").strip()
        if not user_message:
            return {"response": "Lūdzu ievadi jautājumu."}

        text = user_message.lower()
        keywords = [
            "prece", "preces", "produkts", "produkti", "cena", "maksā",
            "noliktav", "pieejam", "stock", "€", "$"
        ]
        if not any(k in text for k in keywords):
            return {"response": "Es varu palīdzēt tikai ar informāciju par e-veikala precēm (preces, cenas, pieejamība)."}

        messages = []
        messages.append({"role": "system", "content": self.system_instruction})

        if products_text:
            messages.append({"role": "system", "content": f"Produktu saraksts no datubāzes:\n{products_text}"})

        if isinstance(chat_history, list) and chat_history:
            messages.extend(chat_history)

        messages.append({"role": "user", "content": user_message})

        try:
            completion = self.client.chat.completions.create(
                model="katanemo/Arch-Router-1.5B",
                messages=messages,
                temperature=0.3,
                max_tokens=250
            )

            if not completion or not completion.choices:
                return {"response": "Nav atbildes no MI modeļa. Pamēģini vēlreiz."}

            content = completion.choices[0].message.content
            if not content:
                return {"response": "MI neatgrieza tekstu. Pamēģini vēlreiz."}

            return {"response": content.strip()}
        except Exception:
            return {"response": "Kļūda sazinoties ar MI. Pamēģini vēlreiz."}
