import base64
import cv2
import numpy as np
from flask import Blueprint, request, jsonify
from app.face_detect import detect_faces
from app.db import db
from app.openai import openai_client
from data.face import Face
from app.service import update_name
import json
import time

app=None
main = Blueprint('main', __name__)

def register_logger(flask_app):
    global app
    app = flask_app  # Store app in the global variable
    app.logger.info("Logger is registered!")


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

@main.route('/chat/prompt_for_name', methods=['POST'])
def prompt_for_name():
    data = request.get_json()
    run = None
    if data['thread_id']:
        openai_client.beta.threads.messages.create(
            thread_id=data['thread_id'],
            role="user",
            content=f"{data['user_current_response']}",
        )
        run = openai_client.beta.threads.runs.create(
            thread_id=data['thread_id'],
            assistant_id="asst_jpwJqzOYnsrtjCJQP3OaFyds"
        )
    else:
        run = openai_client.beta.threads.create_and_run(
            assistant_id="asst_jpwJqzOYnsrtjCJQP3OaFyds",
            thread={
                "messages":[
                    {
                        "role": "user",
                        "content": f"unkown user: {data['temp_name']}"
                    }
                ]
            }
        )
    
    response = wait_for_openai_response(run)
    if response['spelling_verified']:
        save_name(response['user_name'], data['person_id'])
    return jsonify({"openai_response": response, "thread_id": run.thread_id})

def save_name(name, id):
    update_name(name, id)
    
def wait_for_openai_response(run):
    attempts = 0
    status = run.status
    while status != 'completed':
        attempts = attempts + 1
        run = openai_client.beta.threads.runs.retrieve(thread_id=run.thread_id, run_id=run.id)
        status = run.status
        app.logger.info(f"attempts: {attempts}, status: {status}")
        time.sleep(1)
        if attempts > 10:
            status = 'failed'
            break
    
    if(status == 'completed'):
        messages = openai_client.beta.threads.messages.list(thread_id=run.thread_id)
        for message in messages.data:
            app.logger.info(message)
            if message.content[0].type == 'text':
                return json.loads(message.content[0].text.value)
    return None
