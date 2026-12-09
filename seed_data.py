import os
from datetime import datetime, timedelta
from app import create_app
from models import db, User, Category, FoodItem, Order, OrderItem

def generate_svg_image(filepath, title, bg_color, emoji_symbol):
    """Generates an aesthetic SVG image for food items so no internet connection is required."""
    svg_content = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 300" width="100%" height="100%">
  <defs>
    <linearGradient id="grad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" style="stop-color:{bg_color};stop-opacity:0.9" />
      <stop offset="100%" style="stop-color:#1b4332;stop-opacity:1" />
    </linearGradient>
    <filter id="shadow" x="-10%" y="-10%" width="120%" height="120%">
      <feDropShadow dx="0" dy="8" stdDeviation="6" flood-opacity="0.25"/>
    </filter>
  </defs>
  <rect width="400" height="300" rx="16" fill="url(#grad)"/>
  <circle cx="200" cy="130" r="70" fill="#ffffff" opacity="0.95" filter="url(#shadow)"/>
  <text x="200" y="152" font-size="64" text-anchor="middle" font-family="'Segoe UI Emoji', 'Apple Color Emoji', sans-serif">{emoji_symbol}</text>
  <rect x="30" y="225" width="340" height="50" rx="10" fill="#ffffff" opacity="0.92"/>
  <text x="200" y="258" font-size="20" font-weight="700" fill="#1b4332" text-anchor="middle" font-family="'Segoe UI', Roboto, sans-serif">{title}</text>
</svg>'''
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(svg_content)


def seed_database():
    app = create_app()

    with app.app_context():
        # Create all tables
        db.create_all()

        # Check if already seeded
        if User.query.first():
            print("Database already contains data. Skipping re-seed.")
            return

        print("Seeding Smart Canteen Ordering System database...")

        # Setup image directory
        img_dir = os.path.join(app.root_path, 'static', 'images')
        uploads_dir = os.path.join(img_dir, 'uploads')
        os.makedirs(img_dir, exist_ok=True)
        os.makedirs(uploads_dir, exist_ok=True)

        # Default fallback image
        default_svg_path = os.path.join(img_dir, 'default_food.png')
        generate_svg_image(default_svg_path, "Smart Canteen", "#e67e22", "🍲")

        # 1. Create Users
        admin_user = User(
            name="Canteen Chief Administrator",
            email="admin@canteen.edu",
            phone="9876543210",
            role="admin"
        )
        admin_user.set_password("admin123")
        db.session.add(admin_user)

        student1 = User(
            name="Rahul Sharma",
            email="rahul.cse@college.edu",
            phone="9812345678",
            role="student"
        )
        student1.set_password("student123")
        db.session.add(student1)

        student2 = User(
            name="Priya Patel",
            email="priya.it@college.edu",
            phone="9823456789",
            role="student"
        )
        student2.set_password("student123")
        db.session.add(student2)

        # 2. Create Categories
        categories_data = [
            ("South Indian Delights", "Authentic crispy dosas, fluffy idlis and traditional sambar"),
            ("Breakfast & Snacks", "Quick, energizing college snacks and warm savories"),
            ("North Indian & Meals", "Wholesome lunch thalis, aromatic biryanis and curries"),
            ("Beverages & Shakes", "Chilled cold coffee, refreshing lassi, tea and fresh juices"),
            ("Desserts & Quick Bites", "Sweet gulab jamuns, ice creams and bakery treats")
        ]

        cat_objs = {}
        for cat_name, desc in categories_data:
            cat = Category(category_name=cat_name, description=desc)
            db.session.add(cat)
            cat_objs[cat_name] = cat

        db.session.flush()

        # 3. Create Food Items
        foods_data = [
            # South Indian
            ("Masala Dosa", "Crispy golden crepe with spiced potato filling, served with coconut chutney & piping hot sambar.", 60.0, "South Indian Delights", "masala_dosa.svg", "#e76f51", "🥞", True),
            ("Idli Vada Combo", "Two soft steamed rice cakes & one crispy medu vada with hot sambar and fresh chutney.", 50.0, "South Indian Delights", "idli_vada.svg", "#2a9d8f", "🥟", True),
            ("Onion Uttapam", "Thick savory rice pancake topped with chopped onions, green chilies and fresh coriander.", 55.0, "South Indian Delights", "uttapam.svg", "#f4a261", "🍳", True),

            # Breakfast & Snacks
            ("Crispy Punjabi Samosa (2 pcs)", "Flaky crust stuffed with spicy potatoes and peas, served with sweet tamarind and mint chutney.", 30.0, "Breakfast & Snacks", "samosa.svg", "#e76f51", "🥟", True),
            ("Paneer Tikka Roll", "Char-grilled spicy paneer cubes rolled in a soft paratha with onion salad and mint mayo.", 75.0, "Breakfast & Snacks", "paneer_roll.svg", "#264653", "🌯", True),
            ("Veg Grilled Sandwich", "Tri-layer toasted sandwich stuffed with cucumbers, tomatoes, cheese slice and spiced potato mash.", 45.0, "Breakfast & Snacks", "veg_sandwich.svg", "#2a9d8f", "🥪", True),
            ("Batata Vada Pav (2 pcs)", "Mumbai style spiced potato fritters served inside pav buns with dry garlic chutney.", 35.0, "Breakfast & Snacks", "vada_pav.svg", "#e76f51", "🍔", True),

            # North Indian & Meals
            ("Special Canteen Veg Thali", "Complete meal with 3 butter rotis, dal tadka, paneer butter masala, jeera rice, papad, curd and pickle.", 110.0, "North Indian & Meals", "veg_thali.svg", "#e67e22", "🍱", True),
            ("Hyderabadi Veg Dum Biryani", "Fragrant basmati rice layered with garden fresh vegetables and aromatic spices, served with raita.", 95.0, "North Indian & Meals", "veg_biryani.svg", "#e76f51", "🍚", True),
            ("Chole Bhature (2 Bhature)", "Fluffy fried bhature served with tangy and spicy Delhi style chickpea curry and pickled onions.", 80.0, "North Indian & Meals", "chole_bhature.svg", "#f4a261", "🍲", True),
            ("Paneer Butter Masala Combo", "Rich creamy tomato gravy with cottage cheese cubes served with 2 layered parathas.", 90.0, "North Indian & Meals", "paneer_butter.svg", "#e76f51", "🥘", False), # Unavailable demo

            # Beverages & Shakes
            ("Chilled Canteen Cold Coffee", "Creamy blend of dark roasted coffee, cold milk and vanilla ice cream scoop.", 40.0, "Beverages & Shakes", "cold_coffee.svg", "#6f4e37", "🧋", True),
            ("Cutting Masala Chai", "Aromatic college cutting tea infused with fresh ginger, cardamom and cloves.", 15.0, "Beverages & Shakes", "masala_chai.svg", "#b07d62", "☕", True),
            ("Sweet Punjabi Lassi", "Thick chilled churned yogurt drink topped with malai and cardamom powder.", 35.0, "Beverages & Shakes", "punjabi_lassi.svg", "#e9c46a", "🥛", True),
            ("Fresh Mango Shake", "Seasonal Alphonso mango pulp blended with rich chilled milk.", 45.0, "Beverages & Shakes", "mango_shake.svg", "#f4a261", "🥭", True),

            # Desserts
            ("Gulab Jamun (2 pcs)", "Warm milk-solid dumplings soaked in aromatic rose and cardamom flavored sugar syrup.", 30.0, "Desserts & Quick Bites", "gulab_jamun.svg", "#d62828", "🍨", True),
            ("Chocolate Brownie", "Fudgy rich dark chocolate brownie slice, baked fresh daily.", 50.0, "Desserts & Quick Bites", "brownie.svg", "#3d2618", "🍰", True)
        ]

        food_objs = []
        for name, desc, price, cat_name, img_file, bg_col, emoji, avail in foods_data:
            img_path = os.path.join(img_dir, img_file)
            generate_svg_image(img_path, name, bg_col, emoji)

            f_item = FoodItem(
                name=name,
                description=desc,
                price=price,
                category_id=cat_objs[cat_name].id,
                image=img_file,
                availability=avail
            )
            db.session.add(f_item)
            food_objs.append(f_item)

        db.session.flush()

        # 4. Create Initial Sample Orders for live testing and admin dashboard
        # Order 1: Completed order for Rahul
        order1 = Order(
            order_number="ORD-20261117-001A",
            user_id=student1.id,
            total_amount=135.0,
            payment_method="UPI (Simulation: rahul@okhdfc)",
            payment_status="Paid",
            order_status="Completed",
            created_at=datetime.utcnow() - timedelta(hours=3)
        )
        db.session.add(order1)
        db.session.flush()

        item1_1 = OrderItem(order_id=order1.id, food_item_id=food_objs[0].id, quantity=1, item_price=60.0, subtotal=60.0)
        item1_2 = OrderItem(order_id=order1.id, food_item_id=food_objs[4].id, quantity=1, item_price=75.0, subtotal=75.0)
        db.session.add_all([item1_1, item1_2])

        # Order 2: Active Preparing order for Priya
        order2 = Order(
            order_number="ORD-20261117-002B",
            user_id=student2.id,
            total_amount=95.0,
            payment_method="Cash at Counter",
            payment_status="Pending",
            order_status="Preparing",
            created_at=datetime.utcnow() - timedelta(minutes=25)
        )
        db.session.add(order2)
        db.session.flush()

        item2_1 = OrderItem(order_id=order2.id, food_item_id=food_objs[8].id, quantity=1, item_price=95.0, subtotal=95.0)
        db.session.add(item2_1)

        # Order 3: Ready for pickup order for Rahul
        order3 = Order(
            order_number="ORD-20261117-003C",
            user_id=student1.id,
            total_amount=70.0,
            payment_method="UPI (Simulation: rahul@okhdfc)",
            payment_status="Paid",
            order_status="Ready for Pickup",
            created_at=datetime.utcnow() - timedelta(minutes=15)
        )
        db.session.add(order3)
        db.session.flush()

        item3_1 = OrderItem(order_id=order3.id, food_item_id=food_objs[11].id, quantity=1, item_price=40.0, subtotal=40.0)
        item3_2 = OrderItem(order_id=order3.id, food_item_id=food_objs[14].id, quantity=1, item_price=30.0, subtotal=30.0)
        db.session.add_all([item3_1, item3_2])

        db.session.commit()
        print("Database successfully seeded with categories, food items, test users, and orders!")

if __name__ == '__main__':
    seed_database()
