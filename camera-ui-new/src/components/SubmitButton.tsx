import React from "react"
import { processConversation } from "../utils/chat-utils"
import { useBrainContext } from "../context/brain-context"

const SubmitButton: React.FC = () => {

    const {currentThread, clearCurrentThread, setLoading} = useBrainContext()
    const summarizeConversation = async () => {
        if(currentThread.current) {
            setLoading(true);
            await processConversation(currentThread.current);
            clearCurrentThread();
            setLoading(false);
        }
    }

    return (
        <button
            onClick={summarizeConversation}
            className="mt-6 bg-blue-500 hover:bg-blue-600 text-white px-5 py-2 rounded-lg mx-auto block"
        >Finish Conversation</button>

    )
}

export default SubmitButton
