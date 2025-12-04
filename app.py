from flask import Flask, render_template
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('FLASK_SECRET_KEY', 'dev-key')

from routes.shop import shop_bp
app.register_blueprint(shop_bp)

@app.route('/')
def index():
    return render_template('base.html')

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=True)
