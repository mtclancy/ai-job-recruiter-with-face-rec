from app.openai import openai_client

class Summary:
    def __init__(self, thread_id, person_id, assistant_id, summary_text):
        self.thread_id=thread_id,
        self.person_id=person_id,
        self.assistant_id=assistant_id,
        self.summary_text=summary_text

    def generateEmbedding(self):
        response = openai_client.embeddings.create(
                        model="text-embedding-3-small",
                        input=self.summary_text,
                        encoding_format="float"
                    )
        return response.data[0].embedding

    def to_dict(self):
        return {
            "thread_id": self.assistant_id,
            "person_id": self.person_id,
            "assistant_id": self.assistant_id,
            "summary_text": self.summary_text
        }