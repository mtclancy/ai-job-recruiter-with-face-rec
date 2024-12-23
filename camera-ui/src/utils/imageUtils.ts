// Utility functions for image handling
export const captureImage = (video: HTMLVideoElement, canvas: HTMLCanvasElement): string | null => {
    const context = canvas.getContext('2d');
    if (!context) return null;
    
    context.drawImage(video, 0, 0, 640, 480);
    return canvas.toDataURL('image/jpeg', 0.8);
  };
  
  export const sendImage = async (imageData: string, endpoint: string): Promise<any> => {
    try {
        return new Promise((resolve) => {
            setTimeout(() => {
                resolve({ data: 'Mock response data' });
            }, 5000); // Delay of 5 seconds
        });
    //   await fetch(endpoint, {
    //     method: 'POST',
    //     headers: {
    //       'Content-Type': 'application/json',
    //     },
    //     body: JSON.stringify({ image: imageData }),
    //   });
    } catch (error) {
      console.error('Error sending image:', error);
    }
  };