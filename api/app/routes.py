import base64
import cv2
import numpy as np
from flask import Blueprint, request, jsonify
from app.face_detect import detect_faces
from app.db import db
from data.face import Face

main = Blueprint('main', __name__)

@main.route('/health', methods=['GET'])
def health_check():
    return jsonify({"status": "healthy"}), 200

@main.route('/detect-faces', methods=['POST'])
def detect_faces_endpoint():
    
    # Ensure the 'image' field is present
    data = request.get_json()
    if not data or 'image' not in data:
        return jsonify({"error": "No image data provided"}), 400

    try:
        # Extract Base64 string from Data URL
        base64_data = data['image'].split(',')[1]
        # Decode Base64 string to binary image data
        image_data = base64.b64decode(base64_data)

        # Convert binary data to a NumPy array
        np_array = np.frombuffer(image_data, np.uint8)

        # Decode NumPy array into an OpenCV image
        image = cv2.imdecode(np_array, cv2.IMREAD_COLOR)

        # Perform face detection
        results = detect_faces(image)
        return jsonify(results), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@main.route('/test-db', methods=['GET'])
def test_db():
    faces = db.session.query(Face).all()
    return jsonify(faces)


@main.route('/save-image', methods=['POST'])
def save_image():
    # Get the Data URL from the request
    data = request.get_json()
    if not data or 'image' not in data:
        return jsonify({"error": "No image data provided"}), 400

    try:
        # Extract Base64 portion of the Data URL
        base64_data = data['image'].split(',')[1]

        # Decode the Base64 string into binary image data
        image_data = base64.b64decode(base64_data)

        # Convert binary data to a NumPy array
        np_array = np.frombuffer(image_data, np.uint8)

        # Decode NumPy array into an OpenCV image
        image = cv2.imdecode(np_array, cv2.IMREAD_COLOR)

        # Save the image to a file
        output_path = 'captured_image.jpg'
        cv2.imwrite(output_path, image)

        return jsonify({"message": f"Image saved to {output_path}"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500