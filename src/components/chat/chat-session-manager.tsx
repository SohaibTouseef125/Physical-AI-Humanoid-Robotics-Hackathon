import { useEffect } from 'react';
import { useAppStore } from '@/store';
import { apiService } from '@/services/api';

interface ChatSessionManagerProps {
  children: React.ReactNode;
}

const ChatSessionManager = ({ children }: ChatSessionManagerProps) => {
  const { chat, clearChat, updateChatLoading } = useAppStore();

  useEffect(() => {
    // Initialize a new chat session if one doesn't exist
    const initializeSession = async () => {
      if (!chat.sessionId) {
        try {
          updateChatLoading(true);
          const response = await apiService.createChatSession();
          if (response.success && response.data) {
            // Update session ID in store if needed
            console.log('New chat session created:', response.data.id);
          }
        } catch (error) {
          console.error('Error creating chat session:', error);
        } finally {
          updateChatLoading(false);
        }
      }
    };

    initializeSession();
  }, [chat.sessionId, updateChatLoading]);

  // Clear chat when component unmounts (optional)
  useEffect(() => {
    return () => {
      // Optionally save chat history before clearing
      // clearChat();
    };
  }, [clearChat]);

  return <>{children}</>;
};

export default ChatSessionManager;