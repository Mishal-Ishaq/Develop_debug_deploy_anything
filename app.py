# app.py
from flask import Flask, render_template, request, session, jsonify, redirect, url_for
from flask_session import Session
from products import products

app = Flask(__name__)

# Secret key for session management
app.config['SECRET_KEY'] = 'your-secret-key-here-change-in-production'
app.config['SESSION_TYPE'] = 'filesystem'
app.config['SESSION_PERMANENT'] = False
Session(app)

# ------------------- ROUTES -------------------

@app.route('/')
def index():
    """Homepage - Show all products"""
    # Get cart count for badge
    cart = session.get('cart', [])
    cart_count = sum(item['quantity'] for item in cart)
    
    moods = [
        '🌸 Girls shopping?',
        '🍸 Girls day out or dinner?',
        '👑 Feeling royal?',
        '💐 Soft, sweet & charming?'
    ]
    
    return render_template('index.html', 
                         products=products, 
                         moods=moods,
                         cart_count=cart_count)


@app.route('/product/<int:product_id>')
def product_detail(product_id):
    """Single product detail page"""
    product = next((p for p in products if p['id'] == product_id), None)
    
    if not product:
        return redirect(url_for('index'))
    
    cart = session.get('cart', [])
    cart_count = sum(item['quantity'] for item in cart)
    
    return render_template('product_detail.html', 
                         product=product,
                         cart_count=cart_count)


@app.route('/add-to-cart', methods=['POST'])
def add_to_cart():
    """Add product to cart"""
    product_id = request.json.get('product_id')
    quantity = request.json.get('quantity', 1)
    
    # Find product
    product = next((p for p in products if p['id'] == product_id), None)
    
    if not product:
        return jsonify({'success': False, 'message': 'Product not found'}), 404
    
    # Get current cart from session
    cart = session.get('cart', [])
    
    # Check if product already in cart
    existing_item = next((item for item in cart if item['id'] == product_id), None)
    
    if existing_item:
        existing_item['quantity'] += quantity
    else:
        cart.append({
            'id': product_id,
            'name': product['name'],
            'price': product['price'],
            'quantity': quantity,
            'image': product['image']
        })
    
    # Save to session
    session['cart'] = cart
    session.modified = True
    
    cart_count = sum(item['quantity'] for item in cart)
    
    return jsonify({
        'success': True,
        'message': f"{product['name']} added to cart!",
        'cart_count': cart_count
    })


@app.route('/remove-from-cart', methods=['POST'])
def remove_from_cart():
    """Remove product from cart"""
    product_id = request.json.get('product_id')
    
    cart = session.get('cart', [])
    cart = [item for item in cart if item['id'] != product_id]
    
    session['cart'] = cart
    session.modified = True
    
    cart_count = sum(item['quantity'] for item in cart)
    
    return jsonify({
        'success': True,
        'cart_count': cart_count
    })


@app.route('/update-cart', methods=['POST'])
def update_cart():
    """Update product quantity in cart"""
    product_id = request.json.get('product_id')
    quantity = request.json.get('quantity', 1)
    
    cart = session.get('cart', [])
    
    for item in cart:
        if item['id'] == product_id:
            if quantity <= 0:
                cart.remove(item)
            else:
                item['quantity'] = quantity
            break
    
    session['cart'] = cart
    session.modified = True
    
    cart_count = sum(item['quantity'] for item in cart)
    cart_total = sum(item['price'] * item['quantity'] for item in cart)
    
    return jsonify({
        'success': True,
        'cart_count': cart_count,
        'cart_total': round(cart_total, 2)
    })


@app.route('/cart')
def view_cart():
    """View shopping cart"""
    cart = session.get('cart', [])
    cart_count = sum(item['quantity'] for item in cart)
    cart_total = sum(item['price'] * item['quantity'] for item in cart)
    
    return render_template('index.html', 
                         products=products,
                         cart=cart,
                         cart_count=cart_count,
                         cart_total=round(cart_total, 2),
                         show_cart=True)


@app.route('/checkout', methods=['POST'])
def checkout():
    """Checkout - clear cart"""
    cart = session.get('cart', [])
    
    if not cart:
        return jsonify({'success': False, 'message': 'Cart is empty'}), 400
    
    # Clear cart
    session['cart'] = []
    session.modified = True
    
    return jsonify({
        'success': True,
        'message': 'Thank you for your order! Your luxury scents are on the way! ✨'
    })


@app.route('/clear-cart', methods=['POST'])
def clear_cart():
    """Clear entire cart"""
    session['cart'] = []
    session.modified = True
    
    return jsonify({
        'success': True,
        'message': 'Cart cleared successfully'
    })


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)