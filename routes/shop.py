from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from models import Product, CartItem, Order, OrderItem
from database import db
from flask_login import current_user, login_required
from forms import AddToCartForm, CheckoutForm
from chatbot_integration.chatbot_service import ChatbotService

shop_bp = Blueprint('shop', __name__, template_folder='../templates')

# --- Funkcija produktu iegūšanai ---
def get_products_from_db():
    """
    Fetches all products from the database and formats them into a simple string for the chatbot.
    """
    try:
        products = Product.query.all()
        product_list_str = "Here is a list of available products:\n"
        for p in products:
            product_list_str += f"- Name: {p.name}, Price: ${p.price:.2f}, Stock: {p.stock}\n"
        return product_list_str
    except Exception as e:
        print(f"Error fetching products from DB: {e}")
        return "I was unable to access the product catalog."

# --- Veikala maršruti ---
@shop_bp.route('/shop')
def product_list():
    products = Product.query.all()
    return render_template('shop/product_list.html', title="Shop", products=products)

@shop_bp.route('/shop/<int:product_id>', methods=['GET', 'POST'])
def product_detail(product_id):
    product = Product.query.get_or_404(product_id)
    form = AddToCartForm()

    if form.validate_on_submit():
        if not current_user.is_authenticated:
            flash('You need to log in to add items to your cart.', 'info')
            return redirect(url_for('auth.login'))
        
        # Pievieno grozam
        cart_item = CartItem.query.filter_by(user_id=current_user.id, product_id=product.id).first()
        if cart_item:
            cart_item.quantity += form.quantity.data
        else:
            cart_item = CartItem(user_id=current_user.id, product_id=product.id, quantity=form.quantity.data)
            db.session.add(cart_item)
        db.session.commit()
        flash(f'Added {form.quantity.data} x {product.name} to your cart.', 'success')
        return redirect(url_for('shop.cart'))

    return render_template('shop/product_detail.html', title=product.name, product=product, form=form)

# --- Čatbota endpoint ---
@shop_bp.route('/chatbot', methods=['POST'])
def chatbot_endpoint():
    data = request.get_json()
    user_message = data.get('message')
    chat_history = data.get('history', [])

    if not user_message:
        return jsonify({"response": "Nav saņemts ziņojums."}), 400

    # Iegūst produktus kontekstam
    product_list_str = get_products_from_db()

    # Inicializē ChatbotService
    chatbot_service = ChatbotService(product_list_str=product_list_str)

    # Saņem atbildi
    api_response = chatbot_service.get_chatbot_response(user_message, chat_history)

    return jsonify(api_response)

# --- Iepirkumu groza maršruti ---
@shop_bp.route('/cart')
@login_required
def cart():
    cart_items = CartItem.query.filter_by(user_id=current_user.id).all()
    total_amount = sum(item.product.price * item.quantity for item in cart_items)
    return render_template('shop/cart.html', title="Your Cart", cart_items=cart_items, total=total_amount)

@shop_bp.route('/checkout', methods=['GET', 'POST'])
@login_required
def checkout():
    cart_items = CartItem.query.filter_by(user_id=current_user.id).all()
    if not cart_items:
        flash("Your cart is empty.", "info")
        return redirect(url_for('shop.product_list'))

    total_amount = sum(item.product.price * item.quantity for item in cart_items)
    form = CheckoutForm()

    if form.validate_on_submit():
        # Izveido jaunu pasūtījumu
        new_order = Order(user_id=current_user.id, total_amount=total_amount, status='Processing')
        db.session.add(new_order)
        db.session.commit()

        # Pievieno OrderItem
        for item in cart_items:
            order_item = OrderItem(order_id=new_order.id, product_id=item.product_id, quantity=item.quantity)
            db.session.add(order_item)
            db.session.delete(item)  # izdzēš no groza
        db.session.commit()

        flash("Order placed successfully!", "success")
        return redirect(url_for('shop.product_list'))

    return render_template('shop/checkout.html', title="Checkout", cart_items=cart_items, total=total_amount, form=form)
