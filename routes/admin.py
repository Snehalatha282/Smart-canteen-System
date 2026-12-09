import os
from datetime import datetime, date
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from werkzeug.utils import secure_filename
from sqlalchemy import func
from models import db, User, Category, FoodItem, Order, OrderItem
from routes import admin_required

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']


@admin_bp.route('/')
@admin_bp.route('/dashboard')
@admin_required
def dashboard():
    today_start = datetime.combine(date.today(), datetime.min.time())

    # Actual Database Aggregations
    total_orders = Order.query.count()
    total_revenue = db.session.query(func.coalesce(func.sum(Order.total_amount), 0.0))\
                              .filter(Order.order_status != 'Cancelled').scalar()

    total_students = User.query.filter_by(role='student').count()
    total_foods = FoodItem.query.count()
    available_foods = FoodItem.query.filter_by(availability=True).count()

    today_orders_count = Order.query.filter(Order.created_at >= today_start).count()
    today_sales = db.session.query(func.coalesce(func.sum(Order.total_amount), 0.0))\
                            .filter(Order.created_at >= today_start, Order.order_status != 'Cancelled').scalar()

    recent_orders = Order.query.order_by(Order.created_at.desc()).limit(8).all()
    pending_orders_count = Order.query.filter(Order.order_status.in_(['Pending', 'Confirmed', 'Preparing'])).count()

    return render_template(
        'admin/dashboard.html',
        total_orders=total_orders,
        total_revenue=round(total_revenue, 2),
        total_students=total_students,
        total_foods=total_foods,
        available_foods=available_foods,
        today_orders_count=today_orders_count,
        today_sales=round(today_sales, 2),
        recent_orders=recent_orders,
        pending_orders_count=pending_orders_count
    )


# ----------------- FOOD ITEMS MANAGEMENT ----------------- #

@admin_bp.route('/foods')
@admin_required
def foods():
    search_query = request.args.get('q', '').strip()
    category_id = request.args.get('category', type=int)

    query = FoodItem.query

    if search_query:
        query = query.filter(FoodItem.name.ilike(f'%{search_query}%'))
    if category_id:
        query = query.filter_by(category_id=category_id)

    food_items = query.order_by(FoodItem.id.desc()).all()
    categories = Category.query.order_by(Category.category_name.asc()).all()

    return render_template(
        'admin/foods.html',
        food_items=food_items,
        categories=categories,
        search_query=search_query,
        selected_category_id=category_id
    )


@admin_bp.route('/foods/add', methods=['GET', 'POST'])
@admin_required
def add_food():
    categories = Category.query.order_by(Category.category_name.asc()).all()

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        description = request.form.get('description', '').strip()
        category_id = request.form.get('category_id', type=int)
        price_str = request.form.get('price', '0')
        availability = True if request.form.get('availability') == 'on' else False

        try:
            price = float(price_str)
            if price <= 0:
                flash('Price must be greater than zero.', 'danger')
                return render_template('admin/food_form.html', categories=categories, action='Add')
        except ValueError:
            flash('Please enter a valid numeric price.', 'danger')
            return render_template('admin/food_form.html', categories=categories, action='Add')

        if not name or not category_id:
            flash('Item name and category are required.', 'danger')
            return render_template('admin/food_form.html', categories=categories, action='Add')

        # Image Upload handling
        image_filename = 'default_food.png'
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename != '' and allowed_file(file.filename):
                filename = secure_filename(f"{int(datetime.utcnow().timestamp())}_{file.filename}")
                upload_folder = current_app.config['UPLOAD_FOLDER']
                os.makedirs(upload_folder, exist_ok=True)
                file.save(os.path.join(upload_folder, filename))
                image_filename = filename

        new_food = FoodItem(
            name=name,
            description=description,
            price=price,
            category_id=category_id,
            availability=availability,
            image=image_filename
        )

        db.session.add(new_food)
        db.session.commit()
        flash(f'Food item "{name}" created successfully!', 'success')
        return redirect(url_for('admin.foods'))

    return render_template('admin/food_form.html', categories=categories, action='Add', food=None)


@admin_bp.route('/foods/edit/<int:item_id>', methods=['GET', 'POST'])
@admin_required
def edit_food(item_id):
    food = FoodItem.query.get_or_404(item_id)
    categories = Category.query.order_by(Category.category_name.asc()).all()

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        description = request.form.get('description', '').strip()
        category_id = request.form.get('category_id', type=int)
        price_str = request.form.get('price', '0')
        availability = True if request.form.get('availability') == 'on' else False

        try:
            price = float(price_str)
            if price <= 0:
                flash('Price must be greater than zero.', 'danger')
                return render_template('admin/food_form.html', categories=categories, action='Edit', food=food)
        except ValueError:
            flash('Please enter a valid numeric price.', 'danger')
            return render_template('admin/food_form.html', categories=categories, action='Edit', food=food)

        if not name or not category_id:
            flash('Item name and category are required.', 'danger')
            return render_template('admin/food_form.html', categories=categories, action='Edit', food=food)

        food.name = name
        food.description = description
        food.category_id = category_id
        food.price = price
        food.availability = availability

        # Image Upload handling
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename != '' and allowed_file(file.filename):
                filename = secure_filename(f"{int(datetime.utcnow().timestamp())}_{file.filename}")
                upload_folder = current_app.config['UPLOAD_FOLDER']
                os.makedirs(upload_folder, exist_ok=True)
                file.save(os.path.join(upload_folder, filename))
                food.image = filename

        db.session.commit()
        flash(f'Food item "{name}" updated successfully!', 'success')
        return redirect(url_for('admin.foods'))

    return render_template('admin/food_form.html', categories=categories, action='Edit', food=food)


@admin_bp.route('/foods/toggle-availability/<int:item_id>', methods=['POST'])
@admin_required
def toggle_availability(item_id):
    food = FoodItem.query.get_or_404(item_id)
    food.availability = not food.availability
    db.session.commit()
    status_str = "Available" if food.availability else "Unavailable"
    flash(f'"{food.name}" is now marked as {status_str}.', 'info')
    return redirect(request.referrer or url_for('admin.foods'))


@admin_bp.route('/foods/delete/<int:item_id>', methods=['POST'])
@admin_required
def delete_food(item_id):
    food = FoodItem.query.get_or_404(item_id)

    # Check if food item has been part of past orders
    has_orders = OrderItem.query.filter_by(food_item_id=food.id).first()
    if has_orders:
        # Soft-delete by setting unavailable to preserve historical order integrity
        food.availability = False
        db.session.commit()
        flash(f'"{food.name}" has existing order history. It has been marked Unavailable instead of being purged.', 'warning')
    else:
        db.session.delete(food)
        db.session.commit()
        flash(f'Food item "{food.name}" deleted successfully.', 'success')

    return redirect(url_for('admin.foods'))


# ----------------- CATEGORY MANAGEMENT ----------------- #

@admin_bp.route('/categories', methods=['GET', 'POST'])
@admin_required
def categories():
    if request.method == 'POST':
        action = request.form.get('action')

        if action == 'add':
            name = request.form.get('category_name', '').strip()
            description = request.form.get('description', '').strip()

            if not name:
                flash('Category name is required.', 'danger')
            else:
                existing = Category.query.filter(Category.category_name.ilike(name)).first()
                if existing:
                    flash(f'Category "{name}" already exists.', 'warning')
                else:
                    new_cat = Category(category_name=name, description=description)
                    db.session.add(new_cat)
                    db.session.commit()
                    flash(f'Category "{name}" created successfully!', 'success')

        elif action == 'edit':
            cat_id = request.form.get('category_id', type=int)
            name = request.form.get('category_name', '').strip()
            description = request.form.get('description', '').strip()

            cat = Category.query.get_or_404(cat_id)
            if not name:
                flash('Category name is required.', 'danger')
            else:
                cat.category_name = name
                cat.description = description
                db.session.commit()
                flash(f'Category updated to "{name}".', 'success')

        return redirect(url_for('admin.categories'))

    categories = Category.query.order_by(Category.category_name.asc()).all()
    return render_template('admin/categories.html', categories=categories)


@admin_bp.route('/categories/delete/<int:category_id>', methods=['POST'])
@admin_required
def delete_category(category_id):
    cat = Category.query.get_or_404(category_id)
    food_count = FoodItem.query.filter_by(category_id=cat.id).count()

    if food_count > 0:
        flash(f'Cannot delete category "{cat.category_name}" because it contains {food_count} food item(s). Reassign or delete them first.', 'danger')
    else:
        db.session.delete(cat)
        db.session.commit()
        flash(f'Category "{cat.category_name}" deleted successfully.', 'success')

    return redirect(url_for('admin.categories'))


# ----------------- ORDER MANAGEMENT ----------------- #

@admin_bp.route('/orders')
@admin_required
def orders():
    status_filter = request.args.get('status', 'all')
    search_query = request.args.get('q', '').strip()

    query = Order.query

    if status_filter != 'all':
        query = query.filter_by(order_status=status_filter)

    if search_query:
        query = query.filter(
            (Order.order_number.ilike(f'%{search_query}%')) |
            (Order.customer.has(User.name.ilike(f'%{search_query}%')))
        )

    orders_list = query.order_by(Order.created_at.desc()).all()

    # Status counts for filter pills
    status_counts = {
        'all': Order.query.count(),
        'Pending': Order.query.filter_by(order_status='Pending').count(),
        'Confirmed': Order.query.filter_by(order_status='Confirmed').count(),
        'Preparing': Order.query.filter_by(order_status='Preparing').count(),
        'Ready for Pickup': Order.query.filter_by(order_status='Ready for Pickup').count(),
        'Completed': Order.query.filter_by(order_status='Completed').count(),
        'Cancelled': Order.query.filter_by(order_status='Cancelled').count(),
    }

    return render_template(
        'admin/orders.html',
        orders=orders_list,
        current_status=status_filter,
        search_query=search_query,
        status_counts=status_counts
    )


@admin_bp.route('/orders/<int:order_id>')
@admin_required
def order_detail(order_id):
    order = Order.query.get_or_404(order_id)
    return render_template('admin/order_detail.html', order=order)


@admin_bp.route('/orders/<int:order_id>/update-status', methods=['POST'])
@admin_required
def update_order_status(order_id):
    order = Order.query.get_or_404(order_id)
    new_status = request.form.get('order_status')
    new_payment_status = request.form.get('payment_status')

    valid_statuses = ['Pending', 'Confirmed', 'Preparing', 'Ready for Pickup', 'Completed', 'Cancelled']
    valid_payment_statuses = ['Pending', 'Paid']

    if new_status in valid_statuses:
        order.order_status = new_status

    if new_payment_status in valid_payment_statuses:
        order.payment_status = new_payment_status

    # If completed and was cash pending, mark as paid automatically if desired
    if new_status == 'Completed' and order.payment_status == 'Pending':
        order.payment_status = 'Paid'

    db.session.commit()
    flash(f'Order {order.order_number} status updated to "{order.order_status}" (Payment: {order.payment_status}).', 'success')

    return redirect(request.referrer or url_for('admin.order_detail', order_id=order.id))


# ----------------- SALES REPORTS ----------------- #

@admin_bp.route('/reports')
@admin_required
def reports():
    total_sales = db.session.query(func.coalesce(func.sum(Order.total_amount), 0.0))\
                            .filter(Order.order_status != 'Cancelled').scalar()

    total_orders = Order.query.filter(Order.order_status != 'Cancelled').count()
    completed_orders = Order.query.filter_by(order_status='Completed').count()
    avg_order_val = round(total_sales / total_orders, 2) if total_orders > 0 else 0.0

    # Orders count by status
    status_distribution = db.session.query(
        Order.order_status, func.count(Order.id)
    ).group_by(Order.order_status).all()

    # Top 5 food items by quantity sold
    top_items = db.session.query(
        FoodItem.name,
        Category.category_name,
        func.sum(OrderItem.quantity).label('units_sold'),
        func.sum(OrderItem.subtotal).label('revenue_generated')
    ).join(OrderItem, FoodItem.id == OrderItem.food_item_id)\
     .join(Category, FoodItem.category_id == Category.id)\
     .join(Order, OrderItem.order_id == Order.id)\
     .filter(Order.order_status != 'Cancelled')\
     .group_by(FoodItem.id)\
     .order_by(func.sum(OrderItem.quantity).desc())\
     .limit(5).all()

    # Payment method breakdown
    payment_breakdown = db.session.query(
        Order.payment_method,
        func.count(Order.id).label('count'),
        func.sum(Order.total_amount).label('total')
    ).filter(Order.order_status != 'Cancelled')\
     .group_by(Order.payment_method).all()

    return render_template(
        'admin/sales_report.html',
        total_sales=round(total_sales, 2),
        total_orders=total_orders,
        completed_orders=completed_orders,
        avg_order_val=avg_order_val,
        status_distribution=status_distribution,
        top_items=top_items,
        payment_breakdown=payment_breakdown
    )
