import os

class Config:
    DEBUG = True
    TESTING = False
    SCHEDULER_API_ENABLED = True
    SECRET_KEY = 'your-secret-key'
    SQLALCHEMY_DATABASE_URI = "postgresql+psycopg2://{0}:{1}@{2}:{3}/{4}".format(
            os.getenv("DB_USER"), os.getenv("DB_PASSWORD"), os.getenv("DB_HOST"), os.getenv("DB_PORT"), os.getenv("DB_NAME")
        )
    SQLALCHEMY_TRACK_MODIFICATIONS = False