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
            className="flex items-center gap-2 px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-colors"
        >Finish Conversation</button>

    )
}

export default SubmitButton
