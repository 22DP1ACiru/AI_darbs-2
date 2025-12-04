"""
Čatbota serviss Hugging Face API integrācijai
"""

import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

class ChatbotService:
    def __init__(self):
        self.api_key = os.getenv('HUGGINGFACE_API_KEY')
        if not self.api_key:
            raise ValueError("HUGGINGFACE_API_KEY nav atrasts")
        
        try:
            self.client = OpenAI(
                base_url="https://api-inference.huggingface.co/v1/",
                api_key=self.api_key
            )
        except TypeError:
            # Fallback for older OpenAI versions
            import httpx
            self.client = OpenAI(
                base_url="https://api-inference.huggingface.co/v1/",
                api_key=self.api_key,
                http_client=httpx.Client()
            )
        
        self.model = "katanemo/Arch-Router-1.5B"
        self.system_instruction = """Tu esi noderīgs e-veikala asistents.
Atbildi TIKAI uz jautājumiem par e-veikalu un produktiem.
Esi pieklājīgs un profesionāls."""
    
    def get_chatbot_response(self, user_message, conversation_history=None, products=None):
        try:
            if not user_message:
                return "Kļūda: tukšs ziņojums"
            
            forbidden_keywords = ['politika', 'valdība', 'prezidents']
            if any(k in user_message.lower() for k in forbidden_keywords):
                return "Atvainojiet, es varu palīdzēt tikai ar veikala jautājumiem."
            
            messages = []
            system_msg = self.system_instruction
            
            if products:
                system_msg += "\n\nPieejamie produkti:\n"
                for p in products:
                    system_msg += f"- {p['name']}: {p['price']} EUR\n"
            
            messages.append({"role": "system", "content": system_msg})
            
            if conversation_history:
                messages.extend(conversation_history)
            
            messages.append({"role": "user", "content": user_message})
            
            if len(messages) > 11:
                messages = [messages[0]] + messages[-10:]
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=500,
                temperature=0.7
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            print(f"Kļūda čatbotā: {e}")
            return f"Atvainojiet, radās kļūda. Lūdzu, mēģiniet vēlreiz."

try:
    chatbot_service = ChatbotService()
except Exception as e:
    print(f"Kļūda inicializējot: {e}")
    chatbot_service = None

def get_chatbot_response(user_message, conversation_history=None, products=None):
    if chatbot_service is None:
        return "Čatbots pagaidām nav pieejams."
    return chatbot_service.get_chatbot_response(user_message, conversation_history, products)
