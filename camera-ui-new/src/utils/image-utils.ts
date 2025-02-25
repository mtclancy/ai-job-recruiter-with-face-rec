import { FaceBox } from "../types/bounding-box";

export const checkForFaces = async (video: HTMLVideoElement, canvas: HTMLCanvasElement): Promise<FaceBox[]> => {
  const image = captureImage(video, canvas);
  const faces: FaceBox[] = await sendImage(image, "http://localhost:5001");
  drawBoundingBoxes(faces, canvas);
  return faces;
}

export const cameraReady = (video: HTMLVideoElement | null) => {
  console.log(video?.readyState)
  return video?.readyState === 4
}

export const captureImage = (video: HTMLVideoElement, canvas: HTMLCanvasElement): string => {
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    const context = canvas.getContext('2d');
    if(!context) throw new Error("no context")
    
    context.drawImage(video, 0, 0, canvas.width, canvas.height);
    const data = canvas.toDataURL('image/jpeg', 0.8);
    context.clearRect(0, 0, canvas.width, canvas.height)
    return data
  };
  
  export const sendImage = async (imageData: string, endpoint: string): Promise<FaceBox[]> => {
    const faces = await fetch(`${endpoint}/detect-faces`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ image: imageData }),
    });

    return faces.json() as Promise<FaceBox[]>
  };

function drawBoundingBoxes(faces: FaceBox[], canvasRef: HTMLCanvasElement) {
  const context = canvasRef.getContext("2d");
      if(context) {
        context.lineWidth = 5;
        faces.forEach((box: FaceBox) => {
          const color =  box.match ? "green" : "red";

          context.strokeStyle = color;
          const x = box.bounding_box[0]
          const y = box.bounding_box[1]
          const width = box.bounding_box[2]
          const height = box.bounding_box[3]
          context.strokeRect(x, y, width, height);

          const textHeight = 24;
          const padding = 5;

          context.fillStyle = "black";
          context.fillRect(x - padding, y - textHeight - (8 + padding), width, textHeight + 2 * padding);
          
          context.font = "bold 16px Arial";
          context.fillStyle = "white";
          context.fillText(box.person.name, x, y - 10);
        });
      }
}
