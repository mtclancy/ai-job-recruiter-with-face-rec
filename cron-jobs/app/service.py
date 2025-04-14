import uuid
from app.db import db
from data.face import Face
from data.person import Person
from data.conversation_summary import ConversationSummary
from app.openai import openai_client
from app.summary import Summary
from sqlalchemy import select
from app.assistants import Assistant
import petname
import time
import json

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

def save_conversation_summary(summary):
    embedding = summary.generateEmbedding()
    new_row = ConversationSummary(
        thread_id=summary.thread_id,
        person_id=summary.person_id,
        assistant_id=summary.assistant_id,
        summary_text=summary.summary_text,
        summary_embedding=embedding
    )
    db.session.add(new_row)
    db.session.commit()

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
                return message.content[0].text.value
    return None

def get_summary_instructions(assistant_id):
    instructions = None
    if assistant_id == Assistant.JOB_POST.value:
        instructions = "Task: This is a conversation about the creation of a new job posting. Please parse the conversation and return a detailed description of the job that could be posted on a job board."
    elif assistant_id == Assistant.RECRUITER.value:
        instructions = "Task: This is a conversation between a job applicant and a recruiter. Please parse the conversation and summarize any information that would be useful for the hiring team, as well as information that will be useful for future conversations with the applicant. Be sure to include the candidates name in the summary."
    elif assistant_id == Assistant.GENERALIST.value:
        instructions = "Task: Please parse the following conversation between an assistant and user. Summarize the conversation so that the user and assistant can pick up the discussion where they left off later. Be sure to include the users name in the summary."
    return instructions