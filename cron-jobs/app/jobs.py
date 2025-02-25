from flask_apscheduler import APScheduler
from app.db import db
from data.face import Face
from sqlalchemy import select
from app.service import process_face

def register_jobs(scheduler, app):
    @scheduler.task('interval', id='do_job_1', seconds=10, misfire_grace_time=900)
    def job1():
        with app.app_context():
            app.logger.info("Job 1 executed")
            face_results = db.session.execute(
                select(
                    Face.id,
                    Face.name,
                    Face.face_embedding
                )
            )
            for fr in face_results:
              process_face(fr)
              delete_face(fr.id)

    @scheduler.task('interval', id='do_job_2', seconds=15, misfire_grace_time=900)
    def job2():
        app.logger.info('Job 2 executed')


def create_job_scheduler(app):
        scheduler = APScheduler()
        register_jobs(scheduler, app)
        scheduler.init_app(app)
        return scheduler

def delete_face(id):
    db.session.query(Face).filter(Face.id == id).delete()
    db.session.commit()