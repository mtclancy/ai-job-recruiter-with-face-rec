from flask import Blueprint, request, jsonify
from app.openai import openai_client
from app.db import db
from app.service import wait_for_openai_response, save_conversation_summary, get_summary_instructions
from app.summary import Summary
from data.conversation import Conversation

main = Blueprint('main', __name__)

@main.route('/health', methods=['GET'])
def health_check():
    return jsonify({"status": "healthy"}), 200

@main.route('/process_conversations/<thread_id>', methods=['POST'])
def process_conversation(thread_id):
    process_data = db.session.query(Conversation).filter(Conversation.thread_id == thread_id).first()
    assistant_id = process_data.assistant_id
    thread_messages = openai_client.beta.threads.messages.list(thread_id)
    response_collection=[]
    for response in thread_messages.data:
        message = {
            "role": response.role,
            "content": response.content[0].text.value,
        }
        response_collection.insert(0,message)
    instructions = get_summary_instructions(assistant_id)    
    formatted_history = "\n".join(
        f"{msg['role'].capitalize()}: {msg['content']}" for msg in response_collection
    )

    run = openai_client.beta.threads.create_and_run(
            assistant_id="asst_WRA2wbGf5YmbrZ2bE9rsS2bC",
            thread={
                "messages":[
                    {
                        "role": "user",
                        "content": f"{instructions} \n--\n Discussion Thread: {formatted_history}"
                    }
                ]
            }
        )
    response = wait_for_openai_response(run)
    summary = Summary(thread_id, process_data.person_id, assistant_id, response)
    save_conversation_summary(summary)
    return jsonify({"response": "conversation saved"}), 200
