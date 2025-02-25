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
