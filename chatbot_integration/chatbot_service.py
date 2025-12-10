import os
from openai import OpenAI
from dotenv import load_dotenv

class ChatbotService:
    def __init__(self, product_list_str=""):
        # 1. SOLIS – ielādē .env un API atslēgu
        load_dotenv()
        api_key = os.getenv("HUGGINGFACE_API_KEY")

        if not api_key:
            raise ValueError("❌ HUGGINGFACE_API_KEY nav atrodams .env failā!")

        # 2. SOLIS – inicializē OpenAI klientu
        self.client = OpenAI(
            api_key=api_key,
            base_url="https://router.huggingface.co/v1"
        )

        # Saglabā produktu sarakstu
        self.product_list_str = product_list_str

        # 3. SOLIS – sagatavo sistēmas instrukciju
        self.system_instruction = self._define_system_instruction()

    def _define_system_instruction(self):
        """Definē sistēmas instrukciju, iekļaujot produktu sarakstu."""
        instruction = (
            "You are a helpful and STRICT e-commerce CUSTOMER SUPPORT assistant. "
            "Your sole purpose is to answer questions that are DIRECTLY related to "
            "the products available in the e-shop (pricing, descriptions, stock availability) "
            "or general e-shop services (shipping, orders). "
            "You MUST NOT answer any unrelated questions. "
            "If the user asks something off-topic, RESPOND ONLY WITH THIS EXACT SENTENCE: "
            "'I apologize, I can only answer questions about our e-shop products and services. "
            "Please ask about a specific product or service.'"
        )

        # Pievieno produktu sarakstu
        instruction += "\n\nPRODUCT LIST:\n"
        instruction += self.product_list_str if self.product_list_str else "No product information available."

        return instruction

    def get_chatbot_response(self, user_message, chat_history=None):
        if chat_history is None:
            chat_history = []

        # Vienmēr atjaunina instrukciju (ja produkti mainās)
        system_instruction = self._define_system_instruction()

        # 4. SOLIS – izveido ziņojumu sarakstu
        messages = [
            {"role": "system", "content": system_instruction}
        ]

        # Pievieno sarunas vēsturi
        messages.extend(chat_history)

        # Pievieno jaunāko lietotāja ziņu
        messages.append({"role": "user", "content": user_message})

        try:
            # 5. SOLIS – API izsaukums
            response = self.client.chat.completions.create(
                model="katanemo/Arch-Router-1.5B",
                messages=messages,
                max_tokens=300,
                temperature=0.7
            )

            # 6. SOLIS – Apstrādā atbildi
            if response.choices and response.choices[0].message:
                reply = response.choices[0].message.content
                return {"response": reply}

            return {"response": "No response from the model. Please try again."}

        except Exception as e:
            print(f"❌ API ERROR: {e}")
            return {"response": f"Error communicating with AI service: {str(e)}"}
