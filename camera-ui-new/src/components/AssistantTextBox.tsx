import React from 'react';
import Markdown from 'react-markdown'
import { useBrainContext } from '../context/brain-context';


const AssistantTextBox: React.FC<{title: string}> = ({ title }) => {
  const {assistantInput} = useBrainContext();


  return (
    <div className="p-4">
        <p className="mt-2 text-gray-600">{title}</p>
        <div
          className="w-full p-2 border rounded resize-none bg-white text-gray-800 font-mono whitespace-pre-wrap max-h-64 overflow-auto"
          style={{
            minHeight: '150px',
            fontFamily: 'inherit',
            cursor: 'not-allowed',
          }}
        >
          <Markdown>{assistantInput}</Markdown>
      </div>
    </div>
  );
}

export default AssistantTextBox;
