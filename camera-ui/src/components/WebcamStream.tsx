import React, { useRef, useEffect } from 'react';
import { Camera, CameraOff } from 'lucide-react';
import { useWebcamStream } from '../hooks/useWebcamStream';

interface WebcamStreamProps {
  wsEndpoint: string;
  interval?: number;
}

export function WebcamStream({ wsEndpoint }: WebcamStreamProps) {
  const videoRef = useRef<HTMLVideoElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  
  const {
    isStreaming,
    startStream,
    stopStream,
    sendNextImage
  } = useWebcamStream(wsEndpoint);

  const handleStartClick = async () => {
    const stream = await startStream();
    if (stream && videoRef.current) {
      videoRef.current.srcObject = stream;
    }
  };

  useEffect(() => {
    if (isStreaming && videoRef.current && canvasRef.current) {
      sendNextImage(videoRef.current, canvasRef.current);
    }
  }, [isStreaming, sendNextImage]);

  useEffect(() => {
    return () => {
      stopStream();
    };
  }, [stopStream]);

  return (
    <div className="flex flex-col items-center gap-4 p-4">
      <div className="relative w-[640px] h-[480px] bg-gray-900 rounded-lg overflow-hidden">
        <video
          ref={videoRef}
          autoPlay
          playsInline
          className="w-full h-full object-cover"
        />
        <canvas
          ref={canvasRef}
          width={640}
          height={480}
          className="hidden"
        />
      </div>
      
      <button
        onClick={isStreaming ? stopStream : handleStartClick}
        className={`
          flex items-center gap-2 px-6 py-3 rounded-full font-medium
          ${isStreaming 
            ? 'bg-red-500 hover:bg-red-600 text-white' 
            : 'bg-blue-500 hover:bg-blue-600 text-white'
          }
          transition-colors
        `}
      >
        {isStreaming ? (
          <>
            <CameraOff className="w-5 h-5" />
            Stop Stream
          </>
        ) : (
          <>
            <Camera className="w-5 h-5" />
            Start Stream
          </>
        )}
      </button>
    </div>
  );
}