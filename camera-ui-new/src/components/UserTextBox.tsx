import React, { useState } from 'react';
import { useBrainContext } from '../context/brain-context';

const UserTextBox: React.FC<{title: string}> = ({ title }) => {
  const {setUserInput} = useBrainContext()
  const [text, setText] = useState("")
  const handleChange = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    setUserInput(e.target.value);
    setText(e.target.value);
  };

  return (
    <div className="p-4">
        <p className="mt-2 text-gray-600">{title}</p>
        <textarea
            value={text}
            onChange={handleChange}
            placeholder="Type something..."
            className="border border-gray-300 rounded px-3 py-2 w-full"
        />
    </div>
  );
}

export default UserTextBox;
