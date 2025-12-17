'use client';

import { useEffect, useState } from 'react';
import { useAppStore } from '@/store';

interface TextSelectionHandlerProps {
  children: React.ReactNode;
}

const TextSelectionHandler = ({ children }: TextSelectionHandlerProps) => {
  const { updateSelectedText } = useAppStore();
  const [showChatTrigger, setShowChatTrigger] = useState(false);
  const [chatTriggerPosition, setChatTriggerPosition] = useState({ top: 0, left: 0 });

  useEffect(() => {
    const handleSelection = () => {
      const selection = window.getSelection();
      const selectedText = selection?.toString().trim() || '';

      if (selectedText) {
        // Get the position of the selection
        const range = selection?.getRangeAt(0);
        if (range) {
          const rect = range.getBoundingClientRect();
          setChatTriggerPosition({
            top: rect.top + window.scrollY - 40,
            left: rect.left + window.scrollX + rect.width / 2 - 25
          });
          setShowChatTrigger(true);
        }

        updateSelectedText(selectedText);
      } else {
        setShowChatTrigger(false);
      }
    };

    document.addEventListener('mouseup', handleSelection);
    document.addEventListener('keyup', (e) => {
      if (e.key === 'Escape') {
        setShowChatTrigger(false);
        updateSelectedText(null);
      }
    });

    return () => {
      document.removeEventListener('mouseup', handleSelection);
      document.removeEventListener('keyup', (e) => {
        if (e.key === 'Escape') {
          setShowChatTrigger(false);
          updateSelectedText(null);
        }
      });
    };
  }, [updateSelectedText]);

  const handleAskChatbot = () => {
    // This would typically open the chat interface or focus on it
    // For now, we'll just hide the trigger
    setShowChatTrigger(false);
  };

  return (
    <>
      {children}
      {showChatTrigger && (
        <div
          className="fixed z-50 flex items-center justify-center bg-blue-600 text-white rounded-full w-10 h-10 shadow-lg cursor-pointer hover:bg-blue-700 transition-colors"
          style={{
            top: `${chatTriggerPosition.top}px`,
            left: `${chatTriggerPosition.left}px`,
          }}
          onClick={handleAskChatbot}
          title="Ask Chatbot about selection"
        >
          <svg xmlns="http://www.w3.org/2000/svg" className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z" />
          </svg>
        </div>
      )}
    </>
  );
};

export default TextSelectionHandler;