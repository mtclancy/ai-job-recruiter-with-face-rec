import React, { createContext, useContext, useState, ReactNode, useRef, useCallback, useEffect } from 'react';
import { cameraReady, checkForFaces } from '../utils/image-utils';
import { FaceBox } from '../types/bounding-box';

interface BrainContextProps {
  isStreaming: boolean;
  canvasRef: React.RefObject<HTMLCanvasElement>;
  videoRef: React.RefObject<HTMLVideoElement>;
  stopWebcam: () => void;
  wakeUpAgent: () => Promise<void>;
}

const BrainContext = createContext<BrainContextProps | undefined>(undefined);

interface BrainContextProviderProps {
  children: ReactNode;
}

export function BrainContextProvider({ children }: BrainContextProviderProps) {
  const [isStreaming, setIsStreaming] = useState(false);
  const [faceHashMap, setFaceHashMap] = useState(new Map())
  const videoRef = useRef<HTMLVideoElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    console.log(faceHashMap)
  }, [faceHashMap])

  const wakeUpAgent = async () => {
    await startWebcam();
    await beginContextLoop();
  }

  const beginContextLoop = async () => {
    while(true) {
      if(videoRef.current && canvasRef.current) {
        const faces = await checkForFaces(videoRef.current, canvasRef.current);
        faces.forEach((f: FaceBox) => {
          if(f.match) {
            setFaceHashMap((prevMap) => {
              const newMap = new Map(prevMap);
              newMap.set(f.person.person_id, f.person); 
              return newMap;
            });
          }
        })
        await new Promise<void>((resolve) => setTimeout(resolve, 500));
      } 
    }
  }

  const startWebcam = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ 
        video: true,
        audio: false
      });
      
      if (videoRef.current) {
        videoRef.current.srcObject = stream;
        
      }

      while (!cameraReady(videoRef.current)) {
        await new Promise<void>((resolve) => setTimeout(resolve, 500));
      }
      console.log("setting")
      setIsStreaming(true);
    } catch (err) {
      console.error("Error accessing webcam:", err);
    }
  };
  
    const stopWebcam = () => {
      if (videoRef.current && videoRef.current.srcObject) {
        const tracks = (videoRef.current.srcObject as MediaStream).getTracks();
        tracks.forEach(track => track.stop());
        videoRef.current.srcObject = null;
        setIsStreaming(false);
      }
    };
  
  const value = {
    isStreaming,
    videoRef,
    canvasRef,
    stopWebcam,
    wakeUpAgent
  };

  return (
    <BrainContext.Provider value={value}>
      {children}
    </BrainContext.Provider>
  );
}

export function useBrainContext() {
  const context = useContext(BrainContext);
  if (context === undefined) {
    throw new Error('useCounter must be used within a CounterProvider');
  }
  return context;
}