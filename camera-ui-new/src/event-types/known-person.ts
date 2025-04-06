export class KnownPersonEvent {
    personId: string;
    name: string;
    threadId: string | null = null;
    userCurrentResponse: string | null = null;
    processConversation = false;
    assistantId: string | null = null;
    
    constructor(personId: string, name: string) {
        this.personId = personId;
        this.name = name;
    }

}