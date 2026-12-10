import os
from flask import Flask, render_template, session
from config import config_by_name
from models import db, User

def create_app(config_name=None):
    if config_name is None:
        config_name = os.environ.get('FLASK_CONFIG', 'development')

    app = Flask(__name__)
    app.config.from_object(config_by_name.get(config_name, config_by_name['default']))

    # Ensure upload and instance directories exist
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(os.path.join(app.root_path, 'instance'), exist_ok=True)

    # Initialize extensions
    db.init_app(app)

    # Register blueprints
    from routes.auth import auth_bp
    from routes.student import student_bp
    from routes.orders import orders_bp
    from routes.admin import admin_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(student_bp)
    app.register_blueprint(orders_bp)
    app.register_blueprint(admin_bp)

    # Global Context Processors for all templates
    @app.context_processor
    def inject_global_data():
        current_user = None
        if 'user_id' in session:
            current_user = User.query.get(session['user_id'])

        cart = session.get('cart', {})
        cart_count = sum(cart.values()) if isinstance(cart, dict) else 0

        return {
            'current_user': current_user,
            'cart_count': cart_count,
            'is_admin': session.get('role') == 'admin'
        }

    # Custom Jinja Template Filters
    @app.template_filter('currency')
    def currency_filter(value):
        try:
            return f"₹{float(value):,.2f}"
        except (ValueError, TypeError):
            return f"₹{value}"

    @app.template_filter('datetimeformat')
    def datetime_format_filter(value, format='%d %b %Y, %I:%M %p'):
        if value is None:
            return ""
        return value.strftime(format)

    # Custom HTTP Error Handlers
    @app.errorhandler(403)
    def forbidden(e):
        return render_template('base.html', error_code=403, error_message="Access Forbidden. You do not have permission to view this resource."), 403

    @app.errorhandler(404)
    def page_not_found(e):
        return render_template('base.html', error_code=404, error_message="Oops! The page you are looking for does not exist."), 404

    @app.errorhandler(500)
    def internal_server_error(e):
        return render_template('base.html', error_code=500, error_message="Internal Server Error. Please try again later."), 500

    return app

app = create_app()

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(
        debug=False,
        host='0.0.0.0',
        port=5000
    )
