import { useCallback, useRef, useState } from 'react';
import { captureImage, sendImage } from '../utils/imageUtils';

export const useWebcamStream = (endpoint: string) => {
  const [isStreaming, setIsStreaming] = useState(false);
  const videoRef = useRef<HTMLVideoElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null)
  const isSendingRef = useRef(false);

  const sendNextImage = useCallback(async () => {
    if (!isStreaming || isSendingRef.current || !videoRef.current || !canvasRef.current) return;

    isSendingRef.current = true;
    const imageData = captureImage(videoRef.current, canvasRef.current);

    if (imageData) {
      try {
        const apiData = await sendImage(imageData, endpoint);
        console.log(apiData)
        isSendingRef.current = false;
        sendNextImage();

      } catch (error) {
        console.error('Failed to send image:', error);
      }
    }
  }, [endpoint, isStreaming]);

  const startStream = useCallback(async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ 
        video: true,
        audio: false
      });
      
      if (videoRef.current) {
        videoRef.current.srcObject = stream;
        setIsStreaming(true);
      }
    } catch (err) {
      console.error("Error accessing webcam:", err);
    }
  }, []);

  const stopStream = useCallback(() => {
    if (videoRef.current && videoRef.current.srcObject) {
      const tracks = (videoRef.current.srcObject as MediaStream).getTracks();
      tracks.forEach(track => track.stop());
      videoRef.current.srcObject = null;
      setIsStreaming(false);
      isSendingRef.current = false
    }
  }, []);

  return {
    canvasRef,
    videoRef,
    isStreaming,
    startStream,
    stopStream,
    sendNextImage
  };
};