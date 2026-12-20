
declare module "react-speech-recognition" {
  import type { ComponentType } from "react";

  export interface SpeechRecognitionOptions {
    continuous?: boolean;
    interimResults?: boolean;
    language?: string;
  }

  export interface SpeechRecognitionHook {
    transcript: string;
    interimTranscript: string;
    finalTranscript: string;
    listening: boolean;
    resetTranscript: () => void;
    browserSupportsSpeechRecognition: boolean;
    isMicrophoneAvailable: boolean;
  }

  export const useSpeechRecognition: () => SpeechRecognitionHook;

  const SpeechRecognition: {
    startListening: (
      options?: SpeechRecognitionOptions
    ) => Promise<void>;
    stopListening: () => void;
    abortListening: () => void;
  };

  export default SpeechRecognition;
}
