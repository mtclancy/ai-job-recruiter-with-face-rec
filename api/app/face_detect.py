import cv2
import numpy as np
import uuid
import dlib
from app.db import db
from data.face import Face

LANDMARK_MODEL_PATH = "/models/shape_predictor_68_face_landmarks.dat"
FACE_RECOGNITION_MODEL_PATH = "/models/dlib_face_recognition_resnet_model_v1.dat"

face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
face_recognition_model = dlib.face_recognition_model_v1(FACE_RECOGNITION_MODEL_PATH)
shape_predictor = dlib.shape_predictor(LANDMARK_MODEL_PATH)

def detect_faces(image):
    rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    face_detector = dlib.get_frontal_face_detector()
    faces = face_detector(rgb_image)
    
    results = []
    
    for index, face in enumerate(faces):
        left = face.left()
        top = face.top()
        right = face.right()
        bottom = face.bottom()
        width = right - left
        height = bottom - top

        bounding_box = [int(left), int(top), int(width), int(height)]
        detected_face = DetectedFace(bounding_box, "unknown")
        results.append(detected_face.to_dict())

        landmarks = shape_predictor(rgb_image, face)
        embedding = generate_face_embedding(rgb_image, landmarks)
        new_row = Face(name="unknown", face_embedding=embedding)
        db.session.add(new_row)
        db.session.commit()
        
    return results

def generate_face_embedding(image, landmarks):
    embedding = face_recognition_model.compute_face_descriptor(image, landmarks)
    embedding_array = np.array(embedding)
    return embedding_array


class DetectedFace:
    def __init__(self, bounding_box, name):
        self.bounding_box = bounding_box
        self.name = name

    def to_dict(self):
        return {
            "bounding_box": self.bounding_box,
            "name": self.name
        }