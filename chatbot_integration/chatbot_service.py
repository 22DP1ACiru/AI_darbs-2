# chatbot_service.py

import os
import json
from datetime import datetime
from transformers import AutoTokenizer, AutoModelForCausalLM
import torch

class ChatbotService:
    def __init__(self):
        """
        Inicializē Arch-Router-1.5B modeli lokāli.
        Pārliecinies, ka tavā mašīnā ir PyTorch un pietiekami resursi.
        """
        self.model_name = "katanemo/Arch-Router-1.5B"
        self.history_file = "chat_history.json"

        # Izveido JSON failu, ja neeksistē
        if not os.path.exists(self.history_file):
            with open(self.history_file, "w", encoding="utf-8") as f:
                json.dump([], f, indent=4)

        print("Loading tokenizer...")
        self.tokenizer = AutoTokenizer.from_pretrained(
            self.model_name,
            trust_remote_code=True
        )

        print("Loading model...")
        self.model = AutoModelForCausalLM.from_pretrained(
            self.model_name,
            trust_remote_code=True,
            device_map="auto"
        )
        print("Model loaded successfully!")

    def get_chatbot_response(self, user_message, chat_history=None):
        """
        Saņem lietotāja ziņu un atgriež bota atbildi.
        chat_history var saturēt iepriekšējās sarunas.
        """
        if chat_history is None:
            chat_history = []

        # Veido promptu no sistēmas instrukcijas + vēstures + pēdējās ziņas
        system_instruction = "You are a helpful e-commerce assistant. Answer only questions related to our online store and products."
        history_text = "\n".join([f"{msg['role']}: {msg['content']}" for msg in chat_history])
        prompt = f"{system_instruction}\n{history_text}\nuser: {user_message}\nassistant:"

        # Tokenizē un ģenerē atbildi
        inputs = self.tokenizer(prompt, return_tensors="pt").to(self.model.device)
        outputs = self.model.generate(
            **inputs,
            max_new_tokens=150,
            temperature=0.7,
            do_sample=True,
            top_p=0.9,
            pad_token_id=self.tokenizer.eos_token_id
        )

        response_text = self.tokenizer.decode(outputs[0], skip_special_tokens=True)

        # Izgriež tikai pēdējo atbildi (pēc "assistant:")
        if "assistant:" in response_text:
            response_text = response_text.split("assistant:")[-1].strip()

        # Saglabā lietotāja ziņu un bota atbildi JSON failā
        self.save_to_json(user_message, response_text)

        return {"response": response_text}

    def save_to_json(self, user_message, bot_response):
        """
        Pievieno sarunu ierakstu chat_history.json failam
        """
        entry = {
            "timestamp": datetime.now().isoformat(),
            "user_message": user_message,
            "bot_response": bot_response
        }

        try:
            with open(self.history_file, "r+", encoding="utf-8") as f:
                try:
                    data = json.load(f)
                except json.JSONDecodeError:
                    data = []

                data.append(entry)
                f.seek(0)
                json.dump(data, f, indent=4)
                f.truncate()
        except Exception as e:
            print(f"Error saving chat to JSON: {e}")
