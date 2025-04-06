export interface NamePromptData {
    text_response: string;
    user_name: string;
    spelling_verified: boolean;
}

export interface PromptData {
    text_response: string;
    user_name: string;
}

export interface PromptResponse<T> {
    openai_response: T
    thread_id: string;
    audio_id: string;
    assistant_id: string;
};