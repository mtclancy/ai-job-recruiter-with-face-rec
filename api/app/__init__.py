from flask import Flask
from flask_cors import CORS
from app.db import db

def create_app():
    app = Flask(__name__)
    app.config.from_object('app.config.Config')
    CORS(app, resources={r"/*": {"origins": "*"}})
    # Register Blueprints
    from app.routes import main
    app.register_blueprint(main)
    db.init_app(app)
    return app
