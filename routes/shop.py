"""
Veikala maršruti ar čatbota endpoint
"""

from flask import Blueprint, request, jsonify, render_template
import sqlite3
from chatbot_integration.chatbot_service import get_chatbot_response

shop_bp = Blueprint('shop', __name__)

def get_db_connection():
    conn = sqlite3.connect('shop.db')
    conn.row_factory = sqlite3.Row
    return conn

@shop_bp.route('/')
def index():
    return render_template('base.html')

@shop_bp.route('/chatbot', methods=['POST'])
def chatbot():
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'Nav datu'}), 400
        
        user_message = data.get('message')
        conversation_history = data.get('history', [])
        
        if not user_message:
            return jsonify({'error': 'message ir obligāts'}), 400
        
        products = []
        try:
            conn = get_db_connection()
            rows = conn.execute('SELECT id, name, price, description FROM products').fetchall()
            products = [dict(row) for row in rows]
            conn.close()
        except:
            pass
        
        bot_response = get_chatbot_response(user_message, conversation_history, products)
        
        return jsonify({'response': bot_response}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
