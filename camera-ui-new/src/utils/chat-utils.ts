import { UnknownPersonEvent } from "../event-types/unknown-person";

export interface NamePromptResponse {
  openai_response: {
    text_response: string;
    user_name: string;
    spelling_verified: boolean;
  }
  thread_id: string;
};

export async function promptForName(person: UnknownPersonEvent): Promise<NamePromptResponse> {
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