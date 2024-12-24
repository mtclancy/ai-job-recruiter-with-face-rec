// Utility functions for image handling
export const captureImage = (video: HTMLVideoElement, canvas: HTMLCanvasElement): string | null => {
    const context = canvas.getContext('2d');
    if (!context) return null;
    console.log(video.videoWidth, video.videoHeight)
    // Ensure the video is ready
    if (!video.videoWidth || !video.videoHeight) {
      console.error('Video stream not ready');
      return null;
    }
  
    // The canvas size is already set in HTML, so we can draw directly
    context.drawImage(video, 0, 0, canvas.width, canvas.height);
  
    // Capture the current canvas content as a Base64 Data URL
    return canvas.toDataURL('image/jpeg', 0.8);
  };
  
  export const sendImage = async (imageData: string, endpoint: string): Promise<any> => {
    try {
      await fetch(`${endpoint}/detect-faces`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ image: imageData }),
      });
    } catch (error) {
      console.error('Error sending image:', error);
    }
  };