import React, { useState } from 'react';
import { useBrainContext } from '../context/brain-context';
import Markdown from 'react-markdown';

const UserTextBox: React.FC<{title: string}> = ({ title }) => {
  const {userInputDisplay } = useBrainContext()


  return (
    <div className='mb-2'>
        <p className="mt-2 font-bold text-gray-600">{title}</p>
        <div
          className="w-full p-2 border rounded resize-none bg-white text-gray-800 font-mono whitespace-pre-wrap max-h-64 overflow-auto"
          style={{
            minHeight: '150px',
            fontFamily: 'inherit',
            cursor: 'not-allowed',
          }}
        >
          <Markdown>{userInputDisplay}</Markdown>
      </div>
    </div>
  );
}

export default UserTextBox;
