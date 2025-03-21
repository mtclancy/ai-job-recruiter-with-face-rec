import React from "react"
import { useBrainContext } from "../context/brain-context"

const SubmitButton: React.FC = () => {
    const { submitButtonClick } = useBrainContext()

    return (
        <button
            onClick={submitButtonClick}
            className="flex items-center gap-2 px-4 py-2 bg-green-500 text-white rounded-lg hover:bg-green-600 transition-colors"
        >Submit</button>

    )
}

export default SubmitButton
