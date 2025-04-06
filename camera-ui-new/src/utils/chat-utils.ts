import { KnownPersonEvent } from "../event-types/known-person";
import { UnknownPersonEvent } from "../event-types/unknown-person";
import { NamePromptData, PromptData, PromptResponse } from "../types/chat";

export async function promptForName(person: UnknownPersonEvent): Promise<PromptResponse<NamePromptData>> {
    const response = await fetch(`${import.meta.env.VITE_API_URL}/chat/prompt_for_name`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ 
          person_id: person.personId,
          temp_name: person.tempName,
          thread_id: person.threadId,
          user_current_response: person.userCurrentResponse
        }),
      });
    return response.json()
}

export async function promptCompletion(person: KnownPersonEvent): Promise<PromptResponse<PromptData>> {
  const response = await fetch(`${import.meta.env.VITE_API_URL}/chat/prompt_completion`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ 
        person_id: person.personId,
        thread_id: person.threadId,
        user_current_response: person.userCurrentResponse,
        assistant_id: person.assistantId
      }),
    });
  return response.json()
}

export async function getAudioFile(audioId: string): Promise<void> {
    const audio = new Audio(`${import.meta.env.VITE_API_URL}/tts/audio/${audioId}`);
    audio.playbackRate = 1.25;
    audio.play();
}

export async function transcribeAudio(formData: FormData): Promise<any> {
  const res = await fetch(`${import.meta.env.VITE_API_URL}/transcribe`, {
    method: "POST",
    body: formData,
  });

  return await res.json();
}

export async function processConversation(threadId: string): Promise<any> {
  const res = await fetch(`${import.meta.env.VITE_CRON_URL}/process_conversations/${threadId}`, {
    method: "POST",
    body: "",
  });

  return await res.json();
}