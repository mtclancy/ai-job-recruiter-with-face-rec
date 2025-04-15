import React, { createContext, useContext, useState, ReactNode, useRef, useEffect, MutableRefObject } from 'react';
import { cameraReady, checkForFaces } from '../utils/image-utils';
import { FaceBox } from '../types/bounding-box';
import { UnknownPersonEvent } from '../event-types/unknown-person';
import { getAudioFile, promptCompletion, promptForName } from '../utils/chat-utils';
import { NamePromptData, PromptData, PromptResponse } from '../types/chat';
import { KnownPersonEvent } from '../event-types/known-person';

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
  currentThread: MutableRefObject<string|null>;
  clearCurrentThread: () => void;
  userInputDisplay: string;
  loading: boolean,
  setLoading: (input: boolean) => void;
  stopAudio: () => void;
}

const BrainContext = createContext<BrainContextProps | undefined>(undefined);

interface BrainContextProviderProps {
  children: ReactNode;
}

export function BrainContextProvider({ children }: BrainContextProviderProps) {
  const [isStreaming, setIsStreaming] = useState(false);
  const unknownPeople = useRef<UnknownPersonEvent>();
  const knownPeopleEvents = useRef<KnownPersonEvent>();
  const processingName = useRef<boolean>(false);
  const [newEvent, setNewEvent] = useState<string>();
  const currentThread = useRef<string | null>(null);
  const videoRef = useRef<HTMLVideoElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [loading, setLoading] = useState(false);
  const [assistantInput, setAssistantInput] = useState("");
  const [userInputDisplay, setUserInputDisplay] = useState("");
  const audioFile = useRef<HTMLAudioElement>();
  const userInput = useRef("");

  const setUserInput = (input: string) => {
    userInput.current = input;
    setUserInputDisplay(input);
    if(processingName.current) {
      processingName.current = false;
    }
    if(!unknownPeople.current && knownPeopleEvents.current) {
      knownPeopleEvents.current.processConversation = true;
    }
    setLoading(false)
  }
  
  const clearCurrentThread = () => {
    currentThread.current = null;
    setAssistantInput("");
    setUserInputDisplay("");
    userInput.current = "";
    knownPeopleEvents.current = undefined;
  }

  const stopAudio = () => {
    if(audioFile.current) {
      audioFile.current.pause();
    }
  }

  const wakeUpAgent = async () => {
    await startWebcam();
    beginContextLoop();
    beginEventLoop();
  }

  const beginContextLoop = async () => {
    while(true) {
      await updateFaceContext();
      if (!unknownPeople.current && !knownPeopleEvents.current) {
        await new Promise<void>((resolve) => setTimeout(resolve, 500));
      } else {
        await new Promise<void>((resolve) => setTimeout(resolve, 3000));
      }
    }
  }

  const beginEventLoop = async () => {
    while(true) {
      if(unknownPeople.current && !processingName.current) {
        await processUnkownPerson();
      }
      if(knownPeopleEvents.current && knownPeopleEvents.current.processConversation && !processingName.current) {
        await processConversation();
      }
      await new Promise<void>((resolve) => setTimeout(resolve, 3000));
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
    currentThread,
    clearCurrentThread,
    userInputDisplay,
    loading,
    setLoading,
    stopAudio
  };

  return (
    <BrainContext.Provider value={value}>
      {children}
    </BrainContext.Provider>
  );

  async function updateFaceContext() {
    if(videoRef.current && canvasRef.current) {
      const faces = await checkForFaces(videoRef.current, canvasRef.current);
      faces.forEach((f: FaceBox) => {
        if (f.match && f.person.auto_generated_name) {
          if (!unknownPeople.current) {
            unknownPeople.current = new UnknownPersonEvent(f.person.person_id, f.person.name);
            setNewEvent(f.person.person_id);
          }
        }
        if (f.match && !f.person.auto_generated_name) {
          if (!knownPeopleEvents.current) {
            knownPeopleEvents.current = new KnownPersonEvent(f.person.person_id, f.person.name);
          }
        }
      });
    }
  }

  async function processUnkownPerson() {
    if(unknownPeople.current) {
      processingName.current = true;
      unknownPeople.current.userCurrentResponse = userInput.current;
      setLoading(true);
      const response: PromptResponse<NamePromptData> = await promptForName(unknownPeople.current);
      unknownPeople.current.promptedForName = true;
      unknownPeople.current.spellingVerified = response.openai_response.spelling_verified;
      unknownPeople.current.threadId = response.thread_id;
      setAssistantInput(response.openai_response.text_response);
      await playAudio(response);
      if (unknownPeople.current.spellingVerified) {
        unknownPeople.current = undefined;
        processingName.current = false;
      }
      setLoading(false);
    }
  }

  async function processConversation() {
    if(knownPeopleEvents.current) {
      knownPeopleEvents.current.userCurrentResponse = userInput.current
      setLoading(true);
      const response: PromptResponse<PromptData> = await promptCompletion(knownPeopleEvents.current);
      knownPeopleEvents.current.threadId = response.thread_id;
      knownPeopleEvents.current.assistantId = response.assistant_id;
      currentThread.current = response.thread_id;
      setAssistantInput(response.openai_response.text_response);
      await playAudio(response);
      knownPeopleEvents.current.processConversation = false
      setLoading(false);
    }
  }

  async function playAudio(response: PromptResponse<PromptData>) {
    const audio = await getAudioFile(response.audio_id);
    audioFile.current = audio;
    audioFile.current.playbackRate = 1.25;
    audioFile.current.play();
  }
}

export function useBrainContext() {
  const context = useContext(BrainContext);
  if (context === undefined) {
    throw new Error('useCounter must be used within a CounterProvider');
  }
  return context;
}