from flask import Flask
from app.routes.auth_routes import auth_bp
from app.routes.user_routes import user_bp
from app.routes.admin_routes import admin_bp
from app.routes.ui_routes import ui_bp
from app.utils.db import init_db
import os
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables from .env
load_dotenv()

# Configure Google AI API key from environment
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

# Initialize Flask app
app = Flask(
    __name__,
    template_folder='app/templates',
    static_folder='app/static'
)

# Set secret key from environment
app.secret_key = os.getenv("FLASK_SECRET_KEY")

# Register blueprints
app.register_blueprint(auth_bp)
app.register_blueprint(user_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(ui_bp)

@app.route('/')
def home():
    return "Welcome to the Utility Billing System!"

# Initialize database
init_db(app)

# Start notification scheduler if not in debug mode
if not os.environ.get("FLASK_DEBUG"):
    from app.notification_scheduler import start_scheduler
    start_scheduler()

if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)