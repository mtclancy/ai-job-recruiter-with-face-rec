CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE face (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),  -- Unique identifier for each record
    name VARCHAR(255) NOT NULL,                    -- Name of the person associated with the face
    face_embedding VECTOR(128) NOT NULL 
)