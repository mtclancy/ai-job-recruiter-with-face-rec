export class UnknownPersonEvent {
    personId: string;
    tempName: string;
    spellingVerified = false;
    promptedForName = false;
    threadId: string | null = null;
    userCurrentResponse: string | null = null;

    constructor(personId: string, tempName: string) {
        this.personId = personId;
        this.tempName = tempName;
    }

}