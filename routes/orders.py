import uuid
from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify, abort
from models import db, FoodItem, Order, OrderItem, User
from routes import login_required

orders_bp = Blueprint('orders', __name__)

def get_cart_details():
    """Helper to retrieve and validate cart contents with live DB data."""
    cart = session.get('cart', {})
    cart_items = []
    total_amount = 0.0
    has_unavailable = False

    if not cart:
        return cart_items, total_amount, has_unavailable

    # Fetch food items
    item_ids = [int(item_id) for item_id in cart.keys() if item_id.isdigit()]
    if not item_ids:
        session['cart'] = {}
        return cart_items, total_amount, has_unavailable

    food_items = FoodItem.query.filter(FoodItem.id.in_(item_ids)).all()
    food_map = {item.id: item for item in food_items}

    for item_id_str, quantity in cart.items():
        try:
            item_id = int(item_id_str)
            qty = int(quantity)
        except (ValueError, TypeError):
            continue

        if qty <= 0:
            continue

        food_item = food_map.get(item_id)
        if not food_item:
            continue

        if not food_item.availability:
            has_unavailable = True

        subtotal = round(food_item.price * qty, 2)
        total_amount += subtotal

        cart_items.append({
            'food_item': food_item,
            'quantity': qty,
            'subtotal': subtotal
        })

    total_amount = round(total_amount, 2)
    return cart_items, total_amount, has_unavailable


@orders_bp.route('/cart')
def view_cart():
    cart_items, total_amount, has_unavailable = get_cart_details()
    return render_template(
        'student/cart.html',
        cart_items=cart_items,
        total_amount=total_amount,
        has_unavailable=has_unavailable
    )


@orders_bp.route('/cart/add/<int:item_id>', methods=['POST'])
def add_to_cart(item_id):
    food_item = FoodItem.query.get_or_404(item_id)

    if not food_item.availability:
        flash(f'Sorry, "{food_item.name}" is currently unavailable.', 'warning')
        return redirect(request.referrer or url_for('student.menu'))

    try:
        quantity = int(request.form.get('quantity', 1))
        if quantity < 1:
            quantity = 1
        elif quantity > 50:
            quantity = 50
    except (ValueError, TypeError):
        quantity = 1

    cart = session.get('cart', {})
    item_id_str = str(item_id)

    cart[item_id_str] = cart.get(item_id_str, 0) + quantity
    if cart[item_id_str] > 50:
        cart[item_id_str] = 50

    session['cart'] = cart
    session.modified = True

    flash(f'Added {quantity}x "{food_item.name}" to your cart.', 'success')
    return redirect(request.referrer or url_for('orders.view_cart'))


@orders_bp.route('/cart/update/<int:item_id>', methods=['POST'])
def update_cart_item(item_id):
    cart = session.get('cart', {})
    item_id_str = str(item_id)

    action = request.form.get('action')
    try:
        new_qty = int(request.form.get('quantity', 0))
    except (ValueError, TypeError):
        new_qty = 0

    if item_id_str in cart:
        if action == 'increase':
            cart[item_id_str] += 1
        elif action == 'decrease':
            cart[item_id_str] -= 1
            if cart[item_id_str] <= 0:
                del cart[item_id_str]
        elif action == 'set':
            if new_qty > 0:
                cart[item_id_str] = min(new_qty, 50)
            else:
                del cart[item_id_str]

        session['cart'] = cart
        session.modified = True

    return redirect(url_for('orders.view_cart'))


@orders_bp.route('/cart/remove/<int:item_id>', methods=['POST'])
def remove_from_cart(item_id):
    cart = session.get('cart', {})
    item_id_str = str(item_id)

    if item_id_str in cart:
        del cart[item_id_str]
        session['cart'] = cart
        session.modified = True
        flash('Item removed from cart.', 'info')

    return redirect(url_for('orders.view_cart'))


@orders_bp.route('/cart/clear', methods=['POST'])
def clear_cart():
    session['cart'] = {}
    session.modified = True
    flash('Cart has been cleared.', 'info')
    return redirect(url_for('orders.view_cart'))


@orders_bp.route('/checkout', methods=['GET', 'POST'])
@login_required
def checkout():
    cart_items, total_amount, has_unavailable = get_cart_details()

    if not cart_items:
        flash('Your cart is empty. Please add items to proceed.', 'warning')
        return redirect(url_for('student.menu'))

    if has_unavailable:
        flash('Some items in your cart are currently unavailable. Please remove them before checkout.', 'danger')
        return redirect(url_for('orders.view_cart'))

    user = User.query.get_or_404(session['user_id'])

    if request.method == 'POST':
        payment_method = request.form.get('payment_method', 'Cash at Counter')
        upi_id = request.form.get('upi_id', '').strip()

        # Security & Integrity Check: Re-validate total amount directly against DB
        db_total = 0.0
        order_items_to_create = []

        for item in cart_items:
            f_item = FoodItem.query.get(item['food_item'].id)
            if not f_item or not f_item.availability:
                flash(f'Item "{item["food_item"].name}" is no longer available.', 'danger')
                return redirect(url_for('orders.view_cart'))

            item_price = f_item.price  # Server-side DB price
            subtotal = round(item_price * item['quantity'], 2)
            db_total += subtotal

            order_items_to_create.append({
                'food_item_id': f_item.id,
                'quantity': item['quantity'],
                'item_price': item_price,
                'subtotal': subtotal
            })

        db_total = round(db_total, 2)

        # Generate unique order number (e.g. ORD-20261117-A1B2)
        date_str = datetime.utcnow().strftime('%Y%m%d')
        unique_suffix = uuid.uuid4().hex[:5].upper()
        order_number = f"ORD-{date_str}-{unique_suffix}"

        # Payment simulation logic
        if payment_method == 'UPI (Simulation)':
            payment_status = 'Paid'
            actual_payment_method = f"UPI (Simulation: {upi_id or 'Demo-UPI'})"
        else:
            payment_method = 'Cash at Counter'
            payment_status = 'Pending'
            actual_payment_method = 'Cash at Counter'

        new_order = Order(
            order_number=order_number,
            user_id=user.id,
            total_amount=db_total,
            payment_method=actual_payment_method,
            payment_status=payment_status,
            order_status='Pending',
            created_at=datetime.utcnow()
        )

        try:
            db.session.add(new_order)
            db.session.flush()  # to obtain new_order.id

            for oi_data in order_items_to_create:
                order_item = OrderItem(
                    order_id=new_order.id,
                    food_item_id=oi_data['food_item_id'],
                    quantity=oi_data['quantity'],
                    item_price=oi_data['item_price'],
                    subtotal=oi_data['subtotal']
                )
                db.session.add(order_item)

            db.session.commit()

            # Clear cart from session
            session['cart'] = {}
            session.modified = True

            flash(f'Order placed successfully! Order ID: {order_number}', 'success')
            return redirect(url_for('orders.order_confirmation', order_number=order_number))

        except Exception as e:
            db.session.rollback()
            flash('Failed to process order. Please try again.', 'danger')
            return redirect(url_for('orders.checkout'))

    return render_template(
        'student/checkout.html',
        user=user,
        cart_items=cart_items,
        total_amount=total_amount
    )


@orders_bp.route('/orders/confirmation/<string:order_number>')
@login_required
def order_confirmation(order_number):
    order = Order.query.filter_by(order_number=order_number).first_or_404()

    # Access control: Only order owner or admin can view
    if order.user_id != session['user_id'] and session.get('role') != 'admin':
        abort(403)

    return render_template('student/order_success.html', order=order)


@orders_bp.route('/orders')
@login_required
def my_orders():
    user_id = session['user_id']
    status_filter = request.args.get('status', 'all')

    query = Order.query.filter_by(user_id=user_id)

    if status_filter == 'active':
        query = query.filter(Order.order_status.in_(['Pending', 'Confirmed', 'Preparing', 'Ready for Pickup']))
    elif status_filter == 'completed':
        query = query.filter_by(order_status='Completed')
    elif status_filter == 'cancelled':
        query = query.filter_by(order_status='Cancelled')

    orders = query.order_by(Order.created_at.desc()).all()

    return render_template('student/orders.html', orders=orders, current_filter=status_filter)


@orders_bp.route('/orders/<string:order_number>')
@login_required
def track_order(order_number):
    order = Order.query.filter_by(order_number=order_number).first_or_404()

    # Access control: Ensure student can only view their own order
    if order.user_id != session['user_id'] and session.get('role') != 'admin':
        flash('You are not authorized to view this order.', 'danger')
        return redirect(url_for('orders.my_orders'))

    return render_template('student/order_track.html', order=order)


@orders_bp.route('/api/orders/<string:order_number>/status')
@login_required
def api_order_status(order_number):
    order = Order.query.filter_by(order_number=order_number).first()
    if not order:
        return jsonify({'error': 'Order not found'}), 404

    if order.user_id != session['user_id'] and session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403

    return jsonify({
        'order_number': order.order_number,
        'order_status': order.order_status,
        'payment_status': order.payment_status,
        'payment_method': order.payment_method,
        'total_amount': order.total_amount
    })
