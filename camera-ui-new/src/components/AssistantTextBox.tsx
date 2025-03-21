import React, { useState } from 'react';
import { useBrainContext } from '../context/brain-context';

const AssistantTextBox: React.FC<{title: string}> = ({ title }) => {
  const {assistantInput, setAssistantInput} = useBrainContext();

  const handleChange = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    setAssistantInput(e.target.value);
  };

  return (
    <div className="p-4">
        <p className="mt-2 text-gray-600">{title}</p>
        <textarea
            value={assistantInput}
            onChange={handleChange}
            placeholder="Type something..."
            className="border border-gray-300 rounded px-3 py-2 w-full"
        />
    </div>
  );
}

export default AssistantTextBox;
