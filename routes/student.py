from flask import Blueprint, render_template, request, session, redirect, url_for
from models import db, FoodItem, Category, Order, User
from routes import login_required

student_bp = Blueprint('student', __name__)

@student_bp.route('/')
def index():
    categories = Category.query.all()
    # Featured items: available items, max 6
    featured_items = FoodItem.query.filter_by(availability=True).limit(6).all()
    total_items = FoodItem.query.count()
    total_orders = Order.query.count()
    total_students = User.query.filter_by(role='student').count()

    return render_template(
        'index.html',
        categories=categories,
        featured_items=featured_items,
        total_items=total_items,
        total_orders=total_orders,
        total_students=total_students
    )

@student_bp.route('/menu')
def menu():
    search_query = request.args.get('q', '').strip()
    selected_category_id = request.args.get('category', type=int)

    query = FoodItem.query

    if search_query:
        query = query.filter(FoodItem.name.ilike(f'%{search_query}%'))

    if selected_category_id:
        query = query.filter(FoodItem.category_id == selected_category_id)

    food_items = query.order_by(FoodItem.availability.desc(), FoodItem.name.asc()).all()
    categories = Category.query.order_by(Category.category_name.asc()).all()

    return render_template(
        'student/menu.html',
        food_items=food_items,
        categories=categories,
        search_query=search_query,
        selected_category_id=selected_category_id
    )

@student_bp.route('/food/<int:item_id>')
def food_detail(item_id):
    food_item = FoodItem.query.get_or_404(item_id)
    # Related items in same category
    related_items = FoodItem.query.filter(
        FoodItem.category_id == food_item.category_id,
        FoodItem.id != food_item.id,
        FoodItem.availability == True
    ).limit(3).all()

    return render_template(
        'student/food_detail.html',
        item=food_item,
        related_items=related_items
    )

@student_bp.route('/dashboard')
@login_required
def dashboard():
    user_id = session.get('user_id')
    user = User.query.get_or_404(user_id)

    # Active orders (not completed or cancelled)
    active_orders = Order.query.filter(
        Order.user_id == user_id,
        Order.order_status.in_(['Pending', 'Confirmed', 'Preparing', 'Ready for Pickup'])
    ).order_by(Order.created_at.desc()).all()

    recent_orders = Order.query.filter_by(user_id=user_id).order_by(Order.created_at.desc()).limit(5).all()
    total_orders_count = Order.query.filter_by(user_id=user_id).count()

    return render_template(
        'student/dashboard.html',
        user=user,
        active_orders=active_orders,
        recent_orders=recent_orders,
        total_orders_count=total_orders_count
    )
