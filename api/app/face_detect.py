import cv2
import numpy as np

# Load Haar Cascade for face detection
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')


def detect_faces(image):
    # Convert to grayscale for detection
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # Detect faces
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))

    # Format results
    results = []
    for (x, y, w, h) in faces:
        results.append({
            "box": [int(x), int(y), int(w), int(h)]
        })

    return results

def detect_faces_dnn(image):
    model_path = "deploy.prototxt"  # Path to the configuration file (e.g., Caffe or ONNX)
    weights_path = "res10_300x300_ssd_iter_140000.caffemodel"  # Path to the pre-trained weights
    net = cv2.dnn.readNetFromCaffe(model_path, weights_path)
    
    (h, w) = image.shape[:2]
    
    blob = cv2.dnn.blobFromImage(image, scalefactor=1.0, size=(300, 300), mean=(104.0, 177.0, 123.0))

    # Set the blob as input to the network and perform a forward pass
    net.setInput(blob)
    detections = net.forward()

    # Prepare JSON output
    output = []
    for i in range(detections.shape[2]):
        confidence = detections[0, 0, i, 2]
        
        # Filter weak detections (confidence threshold of 0.5)
        if confidence > 0.5:
            box = detections[0, 0, i, 3:7] * [w, h, w, h]
            (startX, startY, endX, endY) = box.astype("int")
            
            # Append bounding box and confidence to the output list
            output.append({
                "bounding_box": {
                    "startX": int(startX),
                    "startY": int(startY),
                    "endX": int(endX),
                    "endY": int(endY)
                },
                "confidence": float(confidence)
            })

    # Convert the output to JSON format
    return output