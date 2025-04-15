
import AssistantTextBox from './components/AssistantTextBox';
import AudioRecorder from './components/mediaRecorder';
import Spinner from './components/Spinner';
import StopAudio from './components/StopAudio';
import SubmitButton from './components/SubmitButton';
import UserTextBox from './components/UserTextBox';
import WebcamCapture from './components/WebcamCapture';
import { useBrainContext } from './context/brain-context';

function App() {
  const {loading} = useBrainContext();
  return (
    <div className="min-h-screen bg-gray-100">
      <div className="container mx-auto py-8">
        <h1 className="text-4xl font-extrabold text-center text-gray-800 mb-6">Facey McAssistant</h1>

        {/* Flex container for side-by-side layout */}
        <div className="flex flex-col lg:flex-row gap-8 items-start">
          {/* Left side: Webcam */}
          <div className="flex-1">
            <WebcamCapture />
          </div>

          {/* Right side: Textbox */}
          <div className="w-full lg:w-1/3">
            <div className='mb-8'>
              <AssistantTextBox title='Assistant'/>
              <StopAudio />
            </div>
            <div>
              <UserTextBox title='User'/>
              { loading ? 
                <Spinner /> : 
                <>
                  <AudioRecorder />
                  <div className='mt-4 '>
                    <SubmitButton />
                  </div>
                </>}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}


export default App;