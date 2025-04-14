from flask import Flask
from flask_cors import CORS
from app.db import db
from app.jobs import create_job_scheduler
from app.service import register_services
from app.routes import main

def create_app():
    app = Flask(__name__)
    app.config.from_object('app.config.Config')
    CORS(app, resources={r"/*": {"origins": "*"}})
    db.init_app(app)
    register_services(app)
    scheduler = create_job_scheduler(app)
    scheduler.start()
    app.register_blueprint(main)
    
    return app
