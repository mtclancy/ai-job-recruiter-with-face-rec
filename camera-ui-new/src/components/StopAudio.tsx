// record-audio.js
import { useBrainContext } from "../context/brain-context";
import { StopCircle } from "lucide-react";

export default function StopAudio() {

    const { stopAudio } = useBrainContext();
    

  return (
    <div>
        <button 
            onClick={stopAudio}
            className="flex justify-center items-center gap-2 px-4 py-2 bg-red-500 text-white rounded-lg hover:bg-red-600 transition-colors"
        >
          <StopCircle size={34} />
        </button>
    </div>
  );
}
