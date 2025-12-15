import os
import httpx
from dotenv import load_dotenv

class ChatbotService:
    def __init__(self):
        # 1. Load environment variables and API key
        load_dotenv()
        self.api_key = os.getenv("HUGGINGFACE_API_KEY")
        if not self.api_key:
            raise ValueError("HUGGINGFACE_API_KEY is not set in the environment.")

        # 2. Hugging Face endpoint and model
        self.api_url = "https://api-inference.huggingface.co/models/mistralai/Mistral-7B-Instruct-v0.2"
        self.model = "mistralai/Mistral-7B-Instruct-v0.2"

        # 3. Define system instructions for e-shop assistant, restricting to e-shop/product context
        self.system_instruction = {
            "role": "system",
            "content": (
                "You are an AI assistant for an e-shop. "
                "Only answer questions related to the e-shop, its products, and shopping. "
                "If asked about anything else, politely refuse. "
                "Always use the provided product list to answer product-related questions. "
                "Do not answer questions unrelated to the e-shop or its products."
            )
        }



    def get_chatbot_response(self, user_message, chat_history=None, product_list=None):
        if chat_history is None:
            chat_history = []

        # 4. Build prompt: system instruction, chat history, user message, and product list
        prompt = self.system_instruction["content"] + "\n"
        for msg in chat_history:
            if msg["role"] == "user":
                prompt += f"User: {msg['content']}\n"
            elif msg["role"] == "assistant":
                prompt += f"Assistant: {msg['content']}\n"
        prompt += f"User: {user_message}\n"
        if product_list:
            prompt += f"Product catalog:\n{product_list}\n"

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "inputs": prompt,
            "parameters": {
                "max_new_tokens": 256,
                "temperature": 0.7,
                "return_full_text": False
            }
        }
        try:
            with httpx.Client(timeout=30.0) as client:
                resp = client.post(self.api_url, headers=headers, json=payload)
                resp.raise_for_status()
                data = resp.json()
        except Exception as e:
            return {"response": f"Error communicating with AI API: {e}"}

        # 6. Process and return the response
        if data and isinstance(data, list) and "generated_text" in data[0]:
            return {"response": data[0]["generated_text"].strip()}
        elif data and "error" in data:
            return {"response": f"API error: {data['error']}"}
        return {"response": "No response from AI model."}
