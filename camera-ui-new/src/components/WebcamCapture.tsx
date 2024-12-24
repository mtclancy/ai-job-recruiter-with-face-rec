import React from 'react';
import { Camera, CameraOff, Camera as CameraIcon } from 'lucide-react';
import { useBrainContext } from '../context/brain-context';

const WebcamCapture: React.FC = () => {
  const {
    isStreaming,
    videoRef,
    canvasRef,
    stopWebcam,
    wakeUpAgent
  } = useBrainContext();
  
  return (
    <div className="flex flex-col items-center gap-4 p-4">
      <div className="flex gap-4">
        <button
          onClick={isStreaming ? stopWebcam : wakeUpAgent}
          className="flex items-center gap-2 px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-colors"
        >
          {isStreaming ? (
            <>
              <CameraOff className="w-5 h-5" />
              Stop Camera
            </>
          ) : (
            <>
              <Camera className="w-5 h-5" />
              Start Camera
            </>
          )}
        </button>
      </div>

      <div className="relative w-full max-w-2xl">
        <video
          ref={videoRef}
          autoPlay
          playsInline
          className="absolute top-0 left-0 w-full rounded-lg shadow-lg"
          style={{ display: isStreaming ? 'block' : 'none' }}
        />
        
        <canvas
          ref={canvasRef}
          className="absolute top-0 left-0 w-full rounded-lg shadow-lg pointer-events-none"
        />
      </div>
    </div>
  );
};

export default WebcamCapture;