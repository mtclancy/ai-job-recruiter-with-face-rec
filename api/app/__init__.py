from flask import Flask
from flask_cors import CORS
from app.db import db
from app.face_detect import register_face_detect
from app.routes import register_logger
from app.service import register_service

def create_app():
    app = Flask(__name__)
    app.config.from_object('app.config.Config')
    CORS(app, resources={r"/*": {"origins": "*"}})
    # Register Blueprints
    from app.routes import main
    register_service(app)
    register_face_detect(app)
    register_logger(app)
    app.register_blueprint(main)
    db.init_app(app)
    return app
