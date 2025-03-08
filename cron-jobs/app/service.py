import uuid
from app.db import db
from data.face import Face
from data.person import Person
from sqlalchemy import select
import petname

app = None

def register_services(flask_app):
    global app
    app = flask_app  # Store app in the global variable
    app.logger.info("Service is registered!")

def process_face(face):
    query_results = db.session.execute(
        select(
            Person.id,
            Person.person_id,
            Person.name,
            Person.face_embedding.cosine_distance(face.face_embedding).label("distance"))
        .order_by(Person.face_embedding.cosine_distance(face.face_embedding)).limit(1))

    result_list = query_results.fetchall()
    length = len(result_list)

    if (length == 0):
        save_new_person(face)
    else:
        app.logger.info("before save")
        if (result_list[0].distance < 0.07):
            app.logger.info(result_list[0].distance)
            save_existing_person(result_list[0], face)
            app.logger.info("saved person")
        else:
            save_new_person(face)
    
 
    app.logger.info(length)

def save_new_person(face):
    name = petname.Generate(2, separator="-")
    new_row = Person(name=name, face_embedding=face.face_embedding, auto_generated_name=True)
    db.session.add(new_row)
    db.session.commit()

def save_existing_person(person, face):
    new_row = Person(person_id=person.person_id, name=person.name, face_embedding=face.face_embedding, auto_generated_name=True)
    db.session.add(new_row)
    db.session.commit()