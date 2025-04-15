from data.person import Person
from data.conversation import Conversation
from data.conversation_summary import ConversationSummary
from data.hiring_admin import HiringAdmin
from app.db import db
from app.openai import openai_client
from app.assistants import Assistant
from sqlalchemy import desc, select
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
        summary_block = ""
        for p in past_conversations:
            person = get_person(person_id)
            summary_block += f"\n---\n Past discussion with {person.name}: {p.summary_text}"
    return summary_block

def get_available_jobs():
    job_block = None
    job_descriptions = (db.session.query(ConversationSummary)
    .filter(ConversationSummary.assistant_id == Assistant.JOB_POST.value)
    .order_by(desc(ConversationSummary.created_at))
    .all())
    app.logger.info(f"Jobs ----> {len(job_descriptions)}")
    if len(job_descriptions) > 0:
            job_block = "\n---\n".join(c.summary_text for c in job_descriptions)
    return job_block

def get_candidates():
    candidate_block = None
    candidate_descriptions = (db.session.query(ConversationSummary)
    .filter(ConversationSummary.assistant_id == Assistant.RECRUITER.value)
    .order_by(desc(ConversationSummary.created_at))
    .all())
    if len(candidate_descriptions) > 0:
        candidate_block = ""
        for c in candidate_descriptions:
            person = get_person(c.person_id)
            candidate_block += f"\n--\n Discussion with {person.name}: {c.summary_text}"
    return candidate_block

def get_conversation_context(person_id, assistant_id):
    summary_block = None
    if assistant_id == Assistant.RECRUITER.value:
        available_jobs = get_available_jobs()
        past_conversations = get_past_conversations(person_id, assistant_id)
        summary_block = f"Available jobs in order from most recent: {available_jobs} \n--\n Past conversations: {past_conversations}"
    elif assistant_id == Assistant.HIRING_TEAM.value:
        isAuthorized = isHiringTeam(person_id)
        if(isAuthorized):
            available_jobs = get_available_jobs()
            candidates = get_candidates()
            summary_block = f"Here is a list of available jobs: {available_jobs}  \n--\n Here is a summary of the conversations had with different candidates: {candidates}"
        else:
            summary_block = "This user is not authorized to review conversations with applicants.  Please inform them that you will not be able to process their request."
    else:
        past_conversations = get_past_conversations(person_id, assistant_id)
        summary_block = f"Past conversations: {past_conversations}"
    return summary_block

def isHiringTeam(person_id):
    admin = db.session.query(HiringAdmin).filter(HiringAdmin.person_id == person_id).first()
    return admin

def get_person(person_id):
    person = db.session.query(Person).filter(Person.person_id == person_id).first()
    return person

def reset_data():
    db.session.query(Person).delete()
    db.session.query(Conversation).delete()
    db.session.query(ConversationSummary).delete()
    db.session.commit()

def get_messages(past_context, user_current_response, person):
    messages = [
                    {
                        "role": "user",
                        "content": f"{user_current_response}"
                    }
                ]
    if past_context:
        messages.insert(0, {
            "role": "assistant",
            "content": f"You are speaking with {person}, {past_context}"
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
    
    response = wait_for_openai_response(run, None)

    return response["model_id"]

def wait_for_openai_response(run, person_id):
    attempts = 0
    status = run.status
    while status != 'completed':
        attempts = attempts + 1
        run = openai_client.beta.threads.runs.retrieve(thread_id=run.thread_id, run_id=run.id)
        status = run.status
        app.logger.info(f"attempts: {attempts}, status: {status}")
        if status == 'requires_action':
            handle_function_call(run, person_id)
            attempts = 0
        time.sleep(2)
        if attempts > 10:
            status = 'failed'
            break
    if status == 'completed':
        messages = openai_client.beta.threads.messages.list(thread_id=run.thread_id)
        for message in messages.data:
            if message.content[0].type == 'text':
                return json.loads(message.content[0].text.value)
    return None

def handle_function_call(run, person_id):
    tool_output=[]
    for tool in run.required_action.submit_tool_outputs.tool_calls:
        output = process_function_call(tool, person_id)
        if output:
            tool_output.append(output)
    openai_client.beta.threads.runs.submit_tool_outputs(
                thread_id=run.thread_id,
                run_id=run.id,
                tool_outputs=tool_output
            )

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

def process_function_call(tool, person_id):
    func_name = tool.function.name
    args = json.loads(tool.function.arguments)
    app.logger.info(args)
    if func_name == 'find_similar_users':
        related_user = lookup_related_users(person_id=person_id, topic=args.get('topic'))
        return {
            "tool_call_id": tool.id,
            "output": f"{related_user}"
        }

def lookup_related_users(person_id, topic):
    embedding = generate_embedding(topic)
    query_results = db.session.execute(
        select(
            ConversationSummary.id,
            ConversationSummary.person_id,
            ConversationSummary.summary_text,
            ConversationSummary.summary_embedding.cosine_distance(embedding).label("distance"))
        .order_by(ConversationSummary.summary_embedding.cosine_distance(embedding)).limit(1))

    results = query_results.fetchall()
    related_user_text = "Assistant has not spoken to anyone with a similar interest."
    if len(results) > 0:
        app.logger.info(f"distance ----> {results[0].distance}")
        if results[0].distance < 0.6 and results[0].person_id != person_id:
            person = get_person(results[0].person_id)
            related_user_text = f"Conversation with related user named {person.name}: {results[0].summary_text}"
    return related_user_text

def generate_embedding(text):
    response = openai_client.embeddings.create(
                    model="text-embedding-3-small",
                    input=text,
                    encoding_format="float"
                )
    return response.data[0].embedding