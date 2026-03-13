def create_app():
    app = Flask(__name__)

    # Use the correct DB path
    app.config['DATABASE'] = r'C:\Users\alama\OneDrive\Desktop\utility_project\database\utility_bills.db'

    from app.utils.db import init_db
    init_db(app)

    print("✅ Flask using DB:", app.config['DATABASE'])

    from app.routes.auth_routes import auth_bp
    from app.routes.user_routes import user_bp
    from app.routes.admin_routes import admin_bp
    from app.routes.ui_routes import ui_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(ui_bp)

    return app