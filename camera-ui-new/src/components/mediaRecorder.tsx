// record-audio.js
import { useState, useRef } from "react";
import { transcribeAudio } from "../utils/chat-utils";
import { useBrainContext } from "../context/brain-context";
import { PlayCircle, StopCircle } from "lucide-react";

export default function AudioRecorder() {
    const [mediaRecorder, setMediaRecorder] = useState<MediaRecorder>();
    const [recording, setRecording] = useState(false);
    const chunks = useRef<Blob[]>([]);
    const { setUserInput, setLoading } = useBrainContext();
    
    const startRecording = async () => {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        const recorder = new MediaRecorder(stream);
        
        recorder.ondataavailable = (e: BlobEvent) => {
            chunks.current.push(e.data);
        };

        recorder.onstop = async () => {
            const blob = new Blob(chunks.current, { type: "audio/webm" });
            chunks.current = [];

            const formData = new FormData();
            formData.append("file", blob, "audio.webm");
            setLoading(true)
            const text = await transcribeAudio(formData)
            setUserInput(text.transcription)
        };

        recorder.start();
        setMediaRecorder(recorder);
        setRecording(true);
  };

  const stopRecording = () => {
    if(mediaRecorder) {
        mediaRecorder.stop();
        setRecording(false);
    }
  };

  return (
    <div>
      {recording ? (
        <button 
            onClick={stopRecording}
            className="flex justify-center items-center gap-2 px-4 py-2 bg-red-500 text-white rounded-lg hover:bg-red-600 transition-colors w-full"
        >
          <StopCircle size={34} />
        </button>
      ) : (
        <button 
            onClick={startRecording}
            className="flex justify-center items-center gap-2 px-4 py-2 bg-green-500 text-white rounded-lg hover:bg-green-600 transition-colors w-full"
        >
          <PlayCircle size={34} />
        </button>
      )}
    </div>
  );
}
