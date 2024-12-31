FROM python:3.9-slim-buster

RUN apt-get update && apt-get install -y \
    libgl1 \
    libglib2.0-0 \
    libsm6 \
    libxrender1 \
    build-essential \
    libxext6 \
    libjpeg-dev \
    libpng-dev && \
    apt-get clean

RUN apt-get install -y cmake

WORKDIR /usr/src/app

COPY requirements.txt ./

RUN pip install --no-cache-dir -r requirements.txt

COPY models/dlib_face_recognition_resnet_model_v1.dat /models/
COPY models/shape_predictor_68_face_landmarks.dat /models/
COPY . .

EXPOSE 5000

ENTRYPOINT [ "python", "run.py" ]