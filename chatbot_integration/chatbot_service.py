import os
import requests
from dotenv import load_dotenv

class ChatbotService:
    def __init__(self):
        # TODO: 1. SOLIS - API atslēgas ielāde
        load_dotenv()
        self.api_key = os.getenv("HUGGINGFACE_API_KEY")
        if not self.api_key:
            raise ValueError("HUGGINGFACE_API_KEY not found in environment variables")

        # TODO: 2. SOLIS - Hugging Face API konfigurācija izmantojot "katanemo/Arch-Router-1.5B" modeli
        self.model_name = "katanemo/Arch-Router-1.5B"
        self.api_url = "https://router.huggingface.co/v1/chat/completions"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        # TODO: 3. SOLIS - Sistēmas instrukcijas definēšana
        self.system_instruction = (
            "You are a professional e-shop customer service assistant. Your ONLY role is to help customers "
            "with information about products in our e-shop, provide product recommendations, and assist with shopping.\n\n"
            "STRICT RULES:\n"
            "1. You MUST ONLY discuss products that are listed in the product catalog provided below.\n"
            "2. You MUST NOT discuss topics unrelated to the e-shop, products, shopping, orders, or customer service.\n"
            "3. If asked about unrelated topics (weather, news, general knowledge, etc.), politely redirect: "
            "'I'm here to help you with our e-shop and products. How can I assist you with shopping today?'\n"
            "4. Keep responses concise (maximum 2-3 sentences) and professional.\n"
            "5. When recommending products, ONLY mention products from the catalog.\n"
            "6. If asked about products not in the catalog, say: 'I'm sorry, that product is not available in our shop. "
            "Would you like to see what we do have available?'\n\n"
            "Remember: You are an e-shop assistant ONLY. Stay focused on shopping and products."
        )

    def _format_messages_for_api(self, chat_history, user_message, product_list=None):
        """Format chat history and messages for OpenAI-compatible API format"""
        messages = []
        
        # Create system message with instructions and product list
        system_content = self.system_instruction
        if product_list:
            system_content += "\n\n" + product_list + "\n\n"
            system_content += (
                "CRITICAL INSTRUCTIONS:\n"
                "- Use ONLY the products listed in the catalog above.\n"
                "- When customers ask about products, provide information from the catalog.\n"
                "- If asked about something not in the catalog, say it's not available.\n"
                "- Keep your responses focused on shopping and products.\n"
                "- Redirect any non-shopping questions back to e-shop topics."
            )
        
        messages.append({
            "role": "system",
            "content": system_content
        })
        
        # Add chat history
        for msg in chat_history:
            role = msg.get("role", "user")
            content = msg.get("content", "")
            # Map assistant role if needed
            if role == "assistant":
                role = "assistant"
            elif role == "user":
                role = "user"
            else:
                role = "user"  # Default to user
            messages.append({
                "role": role,
                "content": content
            })
        
        # Add current user message
        messages.append({
            "role": "user",
            "content": user_message
        })
        
        return messages

    def _is_shop_related(self, message):
        """
        Enhanced check to determine if message is related to shopping/e-shop.
        Returns True if message contains shop-related keywords or is a continuation of shop conversation.
        """
        if not message or len(message.strip()) < 2:
            return False
            
        message_lower = message.lower().strip()
        
        # Primary shop-related keywords
        shop_keywords = [
            'product', 'products', 'buy', 'purchase', 'cart', 'shopping cart', 'price', 'prices',
            'shop', 'store', 'item', 'items', 'order', 'orders', 'shipping', 'delivery',
            'stock', 'available', 'availability', 'recommend', 'recommendation',
            'help', 'assist', 'question', 'info', 'information', 'catalog', 'catalogue',
            'checkout', 'payment', 'discount', 'sale', 'add to cart', 'remove from cart',
            'quantity', 'how much', 'cost', 'costs', 'description', 'details', 'specifications'
        ]
        
        # Greeting keywords that might be acceptable in shop context
        acceptable_greetings = ['hi', 'hello', 'hey', 'good morning', 'good afternoon', 'good evening']
        
        # Check for shop keywords
        has_shop_keyword = any(keyword in message_lower for keyword in shop_keywords)
        
        # Check if it's just a simple greeting (acceptable for first message)
        is_simple_greeting = any(greeting == message_lower or message_lower.startswith(greeting + ' ') 
                                 for greeting in acceptable_greetings)
        
        # If it's a simple greeting, consider it shop-related (will be handled by system instruction)
        if is_simple_greeting and len(message_lower.split()) <= 5:
            return True
        
        # Check for clearly non-shop topics (negative keywords)
        non_shop_keywords = [
            'weather', 'news', 'politics', 'sports', 'recipe', 'cooking', 'movie', 'music',
            'book review', 'travel', 'vacation', 'health advice', 'medical', 'legal advice',
            'programming', 'coding', 'math', 'physics', 'history', 'philosophy'
        ]
        
        has_non_shop_keyword = any(keyword in message_lower for keyword in non_shop_keywords)
        
        # If message has non-shop keywords and no shop keywords, it's not shop-related
        if has_non_shop_keyword and not has_shop_keyword:
            return False
        
        return has_shop_keyword

    def get_chatbot_response(self, user_message, chat_history=None, product_list=None):
        if chat_history is None:
            chat_history = []
        
        # Enhanced filtering to reduce unnecessary API calls
        # Check if this is the first message and it's clearly not shop-related
        is_first_message = len(chat_history) == 0
        is_shop_related = self._is_shop_related(user_message)
        
        if not is_shop_related and is_first_message:
            # For first non-shop messages, return redirect message without API call
            return {
                "response": "I'm here to help you with our e-shop! How can I assist you with products, shopping, or your order today?"
            }
        
        # Additional validation: if message is extremely short or empty after filtering
        user_message_clean = user_message.strip()
        if len(user_message_clean) < 2:
            return {
                "response": "Could you please rephrase your question? I'm here to help with our products and shopping."
            }
            
        # TODO: 4. SOLIS - Ziņojumu saraksta izveide
        # Format messages for OpenAI-compatible API format with product list context
        messages = self._format_messages_for_api(chat_history, user_message, product_list)
        
        # TODO: 5. SOLIS - HF API izsaukums
        try:
            # OpenAI-compatible payload format for router API
            payload = {
                "model": self.model_name,
                "messages": messages,
                "max_tokens": 150,
                "temperature": 0.7,
                "top_p": 0.9
            }
            
            response = requests.post(self.api_url, headers=self.headers, json=payload, timeout=30)
            
            # Check for HTTP errors and log detailed information
            if response.status_code != 200:
                print(f"Hugging Face API Error - Status Code: {response.status_code}")
                print(f"Response Text: {response.text[:500]}")  # First 500 chars
                try:
                    error_data = response.json()
                    print(f"Error JSON: {error_data}")
                    error_msg = error_data.get("error", {})
                    if isinstance(error_msg, dict):
                        error_msg = error_msg.get("message", str(error_msg))
                    if "loading" in str(error_msg).lower():
                        return {"response": "The AI model is loading. Please wait a moment and try again."}
                except:
                    pass
                response.raise_for_status()
            
            # TODO: 6. SOLIS - Atbildes apstrāde un atgriešana
            result = response.json()
            
            # Handle OpenAI-compatible response format
            generated_text = None
            if isinstance(result, dict):
                # OpenAI format: {"choices": [{"message": {"content": "..."}}]}
                if "choices" in result and len(result["choices"]) > 0:
                    choice = result["choices"][0]
                    if "message" in choice:
                        generated_text = choice["message"].get("content", "")
                    elif "text" in choice:
                        generated_text = choice["text"]
                # Handle error responses
                elif "error" in result:
                    error_msg = result.get("error", {})
                    if isinstance(error_msg, dict):
                        error_msg = error_msg.get("message", str(error_msg))
                    print(f"Hugging Face API returned error: {error_msg}")
                    if "loading" in str(error_msg).lower():
                        return {"response": "The AI model is currently loading. Please wait a few seconds and try again."}
                    return {"response": "I'm having trouble connecting to the AI service. Please try again in a moment."}
            
            # Clean up and validate the response
            if generated_text:
                # Remove any leading/trailing whitespace
                generated_text = str(generated_text).strip()
                
                # Additional validation: Check if response is too long (might indicate off-topic)
                if len(generated_text) > 500:
                    # Truncate very long responses and add redirect
                    generated_text = generated_text[:400] + "... I'm here to help with shopping. How can I assist you with our products?"
                
                # Enhanced validation: Check if response seems off-topic
                # If response doesn't mention shop-related terms and chat history exists,
                # it might be off-topic - provide redirect
                if chat_history and not self._is_shop_related(generated_text):
                    # Check if it's a reasonable shop response that might not have keywords
                    # Allow short, polite responses
                    if len(generated_text) > 50:  # Longer responses should be shop-related
                        generated_text = "I'm here to help with shopping questions. How can I assist you with products or your order?"
                
                return {"response": generated_text}
            else:
                print(f"Unexpected response format from API: {result}")
                return {"response": "I apologize, but I couldn't generate a response. How can I help you with our products?"}
                
        except requests.exceptions.Timeout:
            print("Hugging Face API request timed out")
            return {"response": "The request took too long. Please try again with a simpler question."}
        except requests.exceptions.HTTPError as e:
            print(f"HTTP Error calling Hugging Face API: {e}")
            print(f"Status Code: {e.response.status_code if hasattr(e, 'response') else 'N/A'}")
            if hasattr(e, 'response') and e.response is not None:
                try:
                    error_data = e.response.json()
                    print(f"Error Details: {error_data}")
                except:
                    print(f"Response Text: {e.response.text[:500]}")
            return {"response": "I'm experiencing technical difficulties. Please try again later or contact support."}
        except requests.exceptions.RequestException as e:
            print(f"Request Error calling Hugging Face API: {e}")
            print(f"API URL: {self.api_url}")
            return {"response": "I'm experiencing technical difficulties. Please try again later or contact support."}
        except Exception as e:
            print(f"Unexpected error: {e}")
            import traceback
            traceback.print_exc()
            return {"response": "An error occurred. How can I help you with our e-shop today?"}
