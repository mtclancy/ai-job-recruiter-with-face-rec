CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE face (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    face_embedding VECTOR(128) NOT NULL 
);

CREATE TABLE person (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    person_id UUID NOT NULL DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    auto_generated_name BOOLEAN NOT NULL DEFAULT TRUE,
    face_embedding VECTOR(128) NOT NULL 
);

CREATE INDEX idx_person_person_id ON person (person_id);

CREATE TABLE hiring_admin (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    person_id UUID NOT NULL DEFAULT gen_random_uuid()
);

CREATE INDEX idx_hiring_person_id ON hiring_admin (person_id);

CREATE TABLE conversations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    person_id UUID NOT NULL,
    thread_id VARCHAR(255) NOT NULL,
    assistant_id VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT now()
);

CREATE TABLE conversation_summary (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    person_id UUID NOT NULL,
    thread_id VARCHAR(255) NOT NULL,
    assistant_id VARCHAR(255) NOT NULL,
    summary_text VARCHAR NOT NULL,
    summary_embedding VECTOR(1536) NOT NULL,
    created_at TIMESTAMP DEFAULT now()
);