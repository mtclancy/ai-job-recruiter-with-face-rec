from data.person import Person
from app.db import db

app = None

def register_service(flask_app):
    global app
    app = flask_app  # Store app in the global variable
    app.logger.info("Service is registered!")

def update_name(name, id):
    db.session.query(Person).filter(Person.person_id == id).update(
       {Person.name: name, Person.auto_generated_name: False},
        synchronize_session="fetch"
    )
    db.session.commit()