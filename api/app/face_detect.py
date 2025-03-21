import cv2
import numpy as np
import uuid
import dlib
from app.db import db
from data.face import Face
from data.person import Person
from sqlalchemy import select

LANDMARK_MODEL_PATH = "/models/shape_predictor_68_face_landmarks.dat"
FACE_RECOGNITION_MODEL_PATH = "/models/dlib_face_recognition_resnet_model_v1.dat"

face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
face_recognition_model = dlib.face_recognition_model_v1(FACE_RECOGNITION_MODEL_PATH)
shape_predictor = dlib.shape_predictor(LANDMARK_MODEL_PATH)

app = None

def register_face_detect(flask_app):
    global app
    app = flask_app  # Store app in the global variable
    app.logger.info("Service is registered!")

def detect_faces(image):
    rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    face_detector = dlib.get_frontal_face_detector()
    faces = face_detector(rgb_image)
    
    results = []
    
    for index, face in enumerate(faces):
        bounding_box = get_bounding_box(face)

        landmarks = shape_predictor(rgb_image, face)
        embedding = generate_face_embedding(rgb_image, landmarks)
        lookupResult = check_for_face_match(embedding)
        detected_face = DetectedFace(bounding_box, lookupResult)
        results.append(detected_face.to_dict())

        if lookupResult["match"] == False:
            save_face_embedding(name=lookupResult["name"], embedding=embedding)
        
    return results

def generate_face_embedding(image, landmarks):
    embedding = face_recognition_model.compute_face_descriptor(image, landmarks)
    embedding_array = np.array(embedding)
    return embedding_array

def get_bounding_box(face):
    left = face.left()
    top = face.top()
    right = face.right()
    bottom = face.bottom()
    width = right - left
    height = bottom - top

    return [int(left), int(top), int(width), int(height)]

def save_face_embedding(embedding, name):
    new_row = Face(name=name, face_embedding=embedding)
    db.session.add(new_row)
    db.session.commit()

def check_for_face_match(embedding):
    app.logger.info("checking for faces")
    query_results = db.session.execute(
        select(
            Person.id,
            Person.person_id,
            Person.name,
            Person.auto_generated_name,
            Person.face_embedding.cosine_distance(embedding).label("distance"))
        .order_by(Person.face_embedding.cosine_distance(embedding)).limit(1))

    result_list = query_results.fetchall()
    length = len(result_list)
    
    if length > 0:
        count = db.session.query(Person).filter(Person.person_id == result_list[0].person_id).count()
        app.logger.info(count)
        if result_list[0].distance < 0.07 and count > 9:
            return {
                "match": True,
                "name": result_list[0].name,
                "person_id": str(result_list[0].person_id),
                "auto_generated_name": result_list[0].auto_generated_name
            }

    return {
        "match": False,
        "name": "unknown",
        "person_id": None,
        "auto_generated_name": False
    }

class DetectedFace:
    def __init__(self, bounding_box, person):
        self.bounding_box = bounding_box
        self.person = person

    def to_dict(self):
        app.logger.info(f"person {self.person}")
        return {
            "bounding_box": self.bounding_box,
            "match": self.person["match"],
            "person": {
                "name": self.person["name"],
                "person_id": self.person["person_id"],
                "auto_generated_name": self.person["auto_generated_name"]
            }
        }