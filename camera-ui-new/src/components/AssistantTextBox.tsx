import React from 'react';
import { useBrainContext } from '../context/brain-context';

const AssistantTextBox: React.FC<{title: string}> = ({ title }) => {
  const {assistantInput} = useBrainContext();


  return (
    <div className="p-4">
        <p className="mt-2 text-gray-600">{title}</p>
        <textarea
            value={assistantInput}
            disabled={true}
            placeholder="Type something..."
            className="border border-gray-300 rounded px-3 py-2 w-full"
        />
    </div>
  );
}

export default AssistantTextBox;
