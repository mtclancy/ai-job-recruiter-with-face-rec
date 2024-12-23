import { useCallback, useRef, useState } from 'react';
import { captureImage, sendImage } from '../utils/imageUtils';

export const useWebcamStream = (endpoint: string) => {
  const [isStreaming, setIsStreaming] = useState(false);
  const streamRef = useRef<MediaStream | null>(null);
  const isSendingRef = useRef(false);

  const sendNextImage = useCallback(async (video: HTMLVideoElement, canvas: HTMLCanvasElement) => {
    console.log("nextImage")
    if (!isStreaming || isSendingRef.current) return;

    isSendingRef.current = true;
    const imageData = captureImage(video, canvas);

    if (imageData) {
      try {
        const apiData = await sendImage(imageData, endpoint);
        console.log(apiData)
        isSendingRef.current = false;
        sendNextImage(video, canvas);
        // if (isStreaming) { // Check if still streaming after response
        //   timeoutRef.current = window.setTimeout(() => {
        //   }, interval);
        // }
      } catch (error) {
        console.error('Failed to send image:', error);
      }
    }
  }, [endpoint, isStreaming]);

  const startStream = useCallback(async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ 
        video: { facingMode: 'user' }
      });
      streamRef.current = stream;
      setIsStreaming(true);
      return stream;
    } catch (error) {
      console.error('Error accessing webcam:', error);
      return null;
    }
  }, []);

  const stopStream = useCallback(() => {
    if (streamRef.current) {
      streamRef.current.getTracks().forEach(track => track.stop());
      streamRef.current = null;
    }
    
    setIsStreaming(false);
    isSendingRef.current = false;
  }, []);

  return {
    isStreaming,
    startStream,
    stopStream,
    sendNextImage
  };
};