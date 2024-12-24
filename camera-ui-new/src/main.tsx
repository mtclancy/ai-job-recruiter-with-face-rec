import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import App from './App.tsx';
import './index.css';
import { BrainContextProvider } from './context/brain-context.tsx';

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <BrainContextProvider>
      < App />
    </BrainContextProvider>
  </StrictMode>
);
