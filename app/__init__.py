from flask import Flask
from .routes.rasa_routes import main as main_bp

def create_app():
    app = Flask(__name__, static_folder='static')
    app.register_blueprint(main_bp)
    return app
