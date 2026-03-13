from flask import Blueprint, render_template

ui_bp = Blueprint('ui_routes', __name__)

@ui_bp.route('/')
def home():
    return render_template('index.html')