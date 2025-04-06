from data.person import Person
from data.conversation import Conversation
from data.conversation_summary import ConversationSummary
from app.db import db
from app.openai import openai_client
from app.assistants import Assistant
from sqlalchemy import desc
import uuid
import time
import json

app = None
audio_store = {}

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

def save_conversation(thread_id, person_id, assistant_id):
    new_row = Conversation(thread_id=thread_id, person_id=person_id, assistant_id=assistant_id)
    db.session.add(new_row)
    db.session.commit()


def get_past_conversations(person_id, assistant_id):
    summary_block = None
    past_conversations = (db.session.query(ConversationSummary)
    .filter(ConversationSummary.person_id == person_id, ConversationSummary.assistant_id == assistant_id)
    .order_by(desc(ConversationSummary.created_at))
    .all())
    
    if len(past_conversations) > 0:
        summary_block = "\n---\n".join(c.summary_text for c in past_conversations)
    return summary_block

def get_available_jobs():
    job_block = None
    job_descriptions = (db.session.query(ConversationSummary)
    .filter(ConversationSummary.assistant_id == Assistant.JOB_POST.value)
    .order_by(desc(ConversationSummary.created_at))
    .all())
    if len(job_descriptions) > 0:
            job_block = "\n---\n".join(c.summary_text for c in job_descriptions)
    return job_block
    
def get_conversation_context(person_id, assistant_id):
    summary_block = None
    if assistant_id == Assistant.RECRUITER.value:
        app.logger.info("getting available jobs")
        available_jobs = get_available_jobs()
        past_conversations = get_past_conversations(person_id, assistant_id)
        summary_block = f"Available jobs in order from most recent: {available_jobs} \n--\n Past conversations: {past_conversations}"
    else:
        past_conversations = get_past_conversations(person_id, assistant_id)
        summary_block = f"Past conversations: {past_conversations}"
    return summary_block

def reset_data():
    db.session.query(Person).delete()
    db.session.query(Conversation).delete()
    db.session.query(ConversationSummary).delete()
    db.session.commit()

def get_messages(past_context, user_current_response):
    messages = [
                    {
                        "role": "user",
                        "content": f"{user_current_response}"
                    }
                ]
    if past_context:
        messages.insert(0, {
            "role": "assistant",
            "content": f"{past_context}"
        })
    return messages

def get_assistant_id(data):
    run = openai_client.beta.threads.create_and_run(
        assistant_id="asst_PQLuQOCFfvwmvmxcmdRxCGPd",
        thread={
            "messages":[
                {
                    "role": "user",
                    "content": f"{data['user_current_response']}"
                }
            ]
        }
    )
    
    response = wait_for_openai_response(run)

    return response["model_id"]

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

def get_audio_id(text):
    voiceResponse = openai_client.audio.speech.create(
        model="gpt-4o-mini-tts",
        voice="alloy",
        input=text
    )
    audio_bytes = voiceResponse.read()
    audio_id = str(uuid.uuid4())
    audio_store[audio_id] = audio_bytes
    return audio_id