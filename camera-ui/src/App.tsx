import React from 'react';
import { WebcamStream } from './components/WebcamStream';

function App() {
  // Replace this with your actual WebSocket endpoint
  const WS_ENDPOINT = 'ws://your-api-endpoint/stream';

  return (
    <div className="min-h-screen bg-gray-100 flex items-center justify-center">
      <div className="bg-white p-8 rounded-lg shadow-xl">
        <h1 className="text-2xl font-bold mb-6 text-center">Webcam Stream</h1>
        <WebcamStream wsEndpoint={WS_ENDPOINT} />
      </div>
    </div>
  );
}

export default App;