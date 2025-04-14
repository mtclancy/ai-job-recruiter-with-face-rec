import base64
import cv2
import numpy as np
from flask import Blueprint, request, jsonify, send_file
from app.face_detect import detect_faces
from app.db import db
from app.openai import openai_client
from data.face import Face
from app.service import (
    update_name,
    reset_data,
    wait_for_openai_response, 
    get_audio_id, 
    audio_store, 
    get_assistant_id, 
    save_conversation, 
    get_conversation_context, 
    get_messages,
    get_person
)
import io
import tempfile
import os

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
    assistant_id ="asst_jpwJqzOYnsrtjCJQP3OaFyds"
    if data['thread_id']:
        openai_client.beta.threads.messages.create(
            thread_id=data['thread_id'],
            role="user",
            content=f"{data['user_current_response']}",
        )
        run = openai_client.beta.threads.runs.create(
            thread_id=data['thread_id'],
            assistant_id=f"{assistant_id}"
        )
    else:
        run = openai_client.beta.threads.create_and_run(
            assistant_id=f"{assistant_id}",
            thread={
                "messages":[
                    {
                        "role": "user",
                        "content": f"unkown user: {data['temp_name']}"
                    }
                ]
            }
        )
    
    response = wait_for_openai_response(run, None)
    audio_id = get_audio_id(response['text_response'])

    if response['spelling_verified']:
        save_name(response['user_name'], data['person_id'])
    return jsonify({
        "openai_response": response,
        "thread_id": run.thread_id,
        "audio_id": audio_id,
        "assistant_id": assistant_id
    })

@main.route('/chat/prompt_completion', methods=['POST'])
def prompt_completion():
    data = request.get_json()
    assistant_id=None
    run= None
    
    if data['thread_id']:
        assistant_id = data['assistant_id']
        openai_client.beta.threads.messages.create(
            thread_id=data['thread_id'],
            role="user",
            content=f"{data['user_current_response']}",
        )
        run = openai_client.beta.threads.runs.create(
            thread_id=data['thread_id'],
            assistant_id=f"{data['assistant_id']}"
        )
    else:
        assistant_id = get_assistant_id(data)
        person = get_person(data['person_id'])
        past_context = get_conversation_context(data['person_id'], assistant_id)
        messages = get_messages(past_context, data['user_current_response'], person.name)
        run = openai_client.beta.threads.create_and_run(
            assistant_id=f"{assistant_id}",
            thread={
                "messages": messages
            }
        )
        save_conversation(run.thread_id, data['person_id'], assistant_id)
    
    response = wait_for_openai_response(run, data['person_id'])
    audio_id = get_audio_id(response['text_response'])

    return jsonify({
        "openai_response": response,
        "thread_id": run.thread_id,
        "audio_id": audio_id,
        "assistant_id": assistant_id
    })


@main.route('/tts/audio/<audio_id>', methods=['GET'])
def serve_audio(audio_id):
    audio_bytes = audio_store.get(audio_id)
    if not audio_bytes:
        return "Not Found", 404

    return send_file(
        io.BytesIO(audio_bytes),
        mimetype='audio/mpeg',
        as_attachment=False,
        download_name='speech.mp3'
    )

@main.route('/transcribe', methods=['POST'])
def transcribe_audio():
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files["file"]

    with tempfile.NamedTemporaryFile(delete=False, suffix=".webm") as tmp:
        file.save(tmp)
        tmp_path = tmp.name

    try:
        with open(tmp_path, "rb") as audio_file:
            transcript = openai_client.audio.transcriptions.create(
                model="gpt-4o-transcribe", 
                file=audio_file
            )
        return jsonify({"transcription": transcript.text})
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        os.remove(tmp_path)

@main.route('/reset', methods=['GET'])
def resetDBData():
    reset_data()
    return "done"

def save_name(name, id):
    update_name(name, id)
