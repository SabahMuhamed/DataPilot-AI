
import { useEffect, useRef, useState } from "react";
import {
  ArrowUp,
  Paperclip,
  Sparkles,
  Mic,
  MicOff,
} from "lucide-react";

import SpeechRecognition, {
  useSpeechRecognition,
} from "react-speech-recognition";

type ChatInputProps = {
  onSend: (message: string) => void;
  sending: boolean;
  disabled?: boolean;
};

export default function ChatInput({
  onSend,
  sending,
  disabled = false,
}: ChatInputProps) {
  const [message, setMessage] = useState("");
  const [language, setLanguage] = useState("en-IN");
  const [voiceError, setVoiceError] = useState("");

  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const baseMessageRef = useRef("");

  const {
    transcript,
    listening,
    resetTranscript,
    browserSupportsSpeechRecognition,
  } = useSpeechRecognition();

  // Keep recognized speech inside the message textarea.
  useEffect(() => {
    if (!listening && !transcript) return;

    const combinedMessage = [
      baseMessageRef.current.trim(),
      transcript.trim(),
    ]
      .filter(Boolean)
      .join(" ");

    setMessage(combinedMessage);
  }, [transcript, listening]);

  // Automatically resize the textarea.
  useEffect(() => {
    const textarea = textareaRef.current;

    if (!textarea) return;

    textarea.style.height = "auto";
    textarea.style.height = `${Math.min(
      textarea.scrollHeight,
      144,
    )}px`;
  }, [message]);

  const handleVoiceToggle = async () => {
    setVoiceError("");

    if (!browserSupportsSpeechRecognition) {
      setVoiceError(
        "Speech recognition is not supported in this browser. Try Chrome."
      );
      return;
    }

    if (disabled || sending) return;

    if (listening) {
      SpeechRecognition.stopListening();
      return;
    }

    try {
      baseMessageRef.current = message;
      resetTranscript();

      await SpeechRecognition.startListening({
        continuous: true,
        language,
      });
    } catch {
      setVoiceError(
        "Could not start the microphone. Please check microphone permissions."
      );
    }
  };

  const handleSend = () => {
    const value = message.trim();

    if (!value || sending || disabled) return;

    if (listening) {
      SpeechRecognition.stopListening();
    }

    onSend(value);

    setMessage("");
    baseMessageRef.current = "";
    resetTranscript();
    setVoiceError("");

    if (textareaRef.current) {
      textareaRef.current.style.height = "auto";
    }
  };

  const handleKeyDown = (
    event: React.KeyboardEvent<HTMLTextAreaElement>,
  ) => {
    if (
      event.key === "Enter" &&
      !event.shiftKey &&
      !event.nativeEvent.isComposing
    ) {
      event.preventDefault();
      handleSend();
    }
  };

  const handleChange = (
    event: React.ChangeEvent<HTMLTextAreaElement>,
  ) => {
    const value = event.target.value;

    setMessage(value);

    // Treat manually edited text as the new starting text.
    if (!listening) {
      baseMessageRef.current = value;
    }

    event.target.style.height = "auto";
    event.target.style.height = `${Math.min(
      event.target.scrollHeight,
      144,
    )}px`;
  };

  return (
    <div className="shrink-0 border-t border-slate-100 bg-white px-3 pt-3 pb-2 sm:px-6 sm:pt-4 sm:pb-3">
      <div className="mx-auto w-full max-w-4xl">
        <div className="rounded-2xl border border-slate-200 bg-white shadow-sm transition-colors focus-within:border-slate-400">

          {/* Message input */}
          <textarea
            ref={textareaRef}
            value={message}
            onChange={handleChange}
            onKeyDown={handleKeyDown}
            disabled={disabled || sending}
            placeholder="Ask anything about your business..."
            rows={1}
            enterKeyHint="send"
            className="block max-h-36 min-h-11 w-full resize-none rounded-t-2xl bg-transparent px-3.5 pt-3.5 pb-2 text-[16px] leading-6 text-slate-800 outline-none placeholder:text-slate-400 disabled:opacity-50 sm:px-4 sm:text-sm"
          />

          <div className="flex items-center justify-between gap-2 px-2.5 pb-2.5 sm:px-3 sm:pb-3">

            {/* Branding */}
            <div className="flex min-w-0 items-center gap-1.5 text-[10px] text-slate-400 sm:gap-2 sm:text-xs">
              <Sparkles size={14} className="shrink-0 text-indigo-500" />
              <span className="truncate">DataPilot AI</span>
            </div>

            {/* Actions */}
            <div className="flex shrink-0 items-center gap-2">

              {/* Language selection */}
              <select
                value={language}
                onChange={(event) => {
                  setLanguage(event.target.value);
                  setVoiceError("");
                }}
                disabled={listening || sending || disabled}
                aria-label="Speech recognition language"
                className="h-9 max-w-24 rounded-lg border border-slate-200 bg-white px-1.5 text-xs text-slate-600 outline-none focus:border-slate-400 disabled:opacity-50 sm:max-w-32 sm:px-2"
              >
                <option value="en-IN">English</option>
                <option value="ml-IN">Malayalam</option>
                <option value="hi-IN">Hindi</option>
                <option value="ta-IN">Tamil</option>
                <option value="ar-SA">Arabic</option>
              </select>

              {/* File attachment */}
              <button
                type="button"
                disabled
                title="File uploads coming soon"
                aria-label="File uploads coming soon"
                className="flex h-10 w-10 items-center justify-center rounded-full text-slate-400 transition hover:bg-slate-100 disabled:cursor-not-allowed disabled:opacity-40"
              >
                <Paperclip size={18} />
              </button>

              {/* Microphone */}
              <button
                type="button"
                onClick={handleVoiceToggle}
                disabled={disabled || sending}
                title={
                  listening
                    ? "Stop voice recognition"
                    : "Start voice recognition"
                }
                aria-label={
                  listening
                    ? "Stop voice recognition"
                    : "Start voice recognition"
                }
                className={`flex h-10 w-10 items-center justify-center rounded-full transition active:scale-95 disabled:cursor-not-allowed disabled:opacity-40 ${
                  listening
                    ? "animate-pulse bg-red-500 text-white hover:bg-red-600"
                    : "bg-slate-100 text-slate-700 hover:bg-slate-200"
                }`}
              >
                {listening ? (
                  <MicOff size={19} />
                ) : (
                  <Mic size={19} />
                )}
              </button>

              {/* Send */}
              <button
                type="button"
                onClick={handleSend}
                disabled={!message.trim() || sending || disabled}
                aria-label="Send message"
                className="flex h-10 w-10 items-center justify-center rounded-full bg-slate-900 text-white transition hover:bg-slate-700 active:scale-95 disabled:cursor-not-allowed disabled:bg-slate-300"
              >
                <ArrowUp size={19} />
              </button>
            </div>
          </div>
        </div>

        {/* Voice status */}
        {listening && (
          <div className="mt-2 flex items-center justify-center gap-2 text-xs text-red-500">
            <span className="h-2 w-2 animate-pulse rounded-full bg-red-500" />
            Listening... Speak now
          </div>
        )}

        {voiceError && (
          <p className="mt-2 text-center text-xs text-red-500">
            {voiceError}
          </p>
        )}

        {/* Footer */}
        <p className="mt-2 hidden text-center text-[10px] text-slate-400 sm:block">
          AI-generated insights may need verification. Enter to send,
          Shift + Enter for a new line.
        </p>
      </div>
    </div>
  );
}
