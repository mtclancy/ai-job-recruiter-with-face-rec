import React, { createContext, useContext, useState, ReactNode, useRef, useEffect, MutableRefObject } from 'react';
import { cameraReady, checkForFaces } from '../utils/image-utils';
import { FaceBox } from '../types/bounding-box';
import { UnknownPersonEvent } from '../event-types/unknown-person';
import { NamePromptResponse, promptForName } from '../utils/chat-utils';

interface BrainContextProps {
  isStreaming: boolean;
  canvasRef: React.RefObject<HTMLCanvasElement>;
  videoRef: React.RefObject<HTMLVideoElement>;
  stopWebcam: () => void;
  wakeUpAgent: () => Promise<void>;
  assistantInput: string;
  setAssistantInput: (input: string) => void;
  userInput: MutableRefObject<string>;
  setUserInput: (input: string) => void;
  submitButtonClick: () => void;
}

const BrainContext = createContext<BrainContextProps | undefined>(undefined);

interface BrainContextProviderProps {
  children: ReactNode;
}

export function BrainContextProvider({ children }: BrainContextProviderProps) {
  const [isStreaming, setIsStreaming] = useState(false);
  const unknownPeople = useRef<UnknownPersonEvent[]>([]);
  const processingName = useRef<boolean>(false);
  const [newEvent, setNewEvent] = useState<string>();
  const videoRef = useRef<HTMLVideoElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [assistantInput, setAssistantInput] = useState("");
  const userInput = useRef("");
  const setUserInput = (input: string) => {
    userInput.current = input;
  }
  const submitButtonClick = () => {
    if(processingName.current) {
      processingName.current = false;
    }
  }


  
  const wakeUpAgent = async () => {
    await startWebcam();
    beginContextLoop();
    beginEventLoop();
  }

  const beginContextLoop = async () => {
    while(true) {
      if(videoRef.current && canvasRef.current) {
        const faces = await checkForFaces(videoRef.current, canvasRef.current);
        faces.forEach((f: FaceBox) => {
          if(f.match && f.person.auto_generated_name) {
            const isProcessing = unknownPeople.current.find((p) => p.personId === f.person.person_id);
            if(!isProcessing) {
              unknownPeople.current.push(new UnknownPersonEvent(f.person.person_id, f.person.name))
              setNewEvent(f.person.person_id)
            }
          }
        })
        await new Promise<void>((resolve) => setTimeout(resolve, 800));
      } 
    }
  }

  const beginEventLoop = async () => {
    while(true) {
      if(unknownPeople.current.length > 0 && !processingName.current) {
        processingName.current = true;
        unknownPeople.current[0].userCurrentResponse = userInput.current;
        const response: NamePromptResponse = await promptForName(unknownPeople.current[0]);
        unknownPeople.current[0].promptedForName = true;
        unknownPeople.current[0].spellingVerified = response.openai_response.spelling_verified;
        unknownPeople.current[0].threadId = response.thread_id;
        setAssistantInput(response.openai_response.text_response);
        if(unknownPeople.current[0].spellingVerified) {
          unknownPeople.current.shift();
          processingName.current = false;
        }
      }
      await new Promise<void>((resolve) => setTimeout(resolve, 5000));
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
    wakeUpAgent,
    assistantInput,
    setAssistantInput,
    userInput,
    setUserInput,
    submitButtonClick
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