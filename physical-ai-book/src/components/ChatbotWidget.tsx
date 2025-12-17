import React, { useState, useEffect, useRef } from 'react';
interface QueryRequest {
  question: string;
  selected_text?: string;
}

interface QueryResponse {
  answer: string;
  sources: string[];
  used_selected_text: boolean;
  confidence_score: number;
}

interface ChatMessage {
  id: string;
  text: string;
  sender: 'user' | 'bot';
  timestamp: Date;
  feedback?: 'positive' | 'negative';
}

const ChatbotWidget: React.FC = () => {
  const [isOpen, setIsOpen] = useState(false);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [selectedText, setSelectedText] = useState('');
  const [sessionId, setSessionId] = useState<string>(() => {
    // Generate a unique session ID or retrieve from localStorage
    return localStorage.getItem('chatbot_session_id') || Date.now().toString();
  });
  const messagesEndRef = useRef<null | HTMLDivElement>(null);

  // Function to capture selected text
  const captureSelectedText = () => {
    const selection = window.getSelection();
    if (selection && selection.toString().trim().length > 0) {
      const text = selection.toString().trim();
      if (text.length > 200) {
        setSelectedText(text);
        // Add a message to indicate selected text is being used
        setMessages(prev => [...prev, {
          id: Date.now().toString(),
          text: `Using selected text (${text.substring(0, 50)}...) for your question`,
          sender: 'bot',
          timestamp: new Date()
        }])
      } else if (text.length > 0) {
        setMessages(prev => [...prev, {
          id: Date.now().toString(),
          text: `Selected text is too short (${text.length} chars). Please select more text or ask a general question.`,
          sender: 'bot',
          timestamp: new Date()
        }]);
      }
    }
  };

  // Add event listener for text selection
  useEffect(() => {
    const handleMouseUp = () => {
      captureSelectedText();
    };

    document.addEventListener('mouseup', handleMouseUp);
    return () => {
      document.removeEventListener('mouseup', handleMouseUp);
    };
  }, []);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  // Load chat history from localStorage when component mounts
  useEffect(() => {
    const savedMessages = localStorage.getItem(`chatbot_messages_${sessionId}`);
    if (savedMessages) {
      try {
        const parsedMessages = JSON.parse(savedMessages).map((msg: any) => ({
          ...msg,
          timestamp: new Date(msg.timestamp)
        }));
        setMessages(parsedMessages);
      } catch (error) {
        console.error('Error loading chat history:', error);
        setMessages([]);
      }
    }
  }, [sessionId]);

  // Save chat history to localStorage whenever messages change
  useEffect(() => {
    localStorage.setItem(`chatbot_messages_${sessionId}`, JSON.stringify(messages));
  }, [messages, sessionId]);

  const handleSendMessage = async () => {
    if (!inputValue.trim() || isLoading) return;

    const userMessage = inputValue.trim();
    const currentSelectedText = selectedText;
    const messageId = Date.now().toString();

    // Add user message to chat
    setMessages(prev => [
      ...prev,
      {
        id: messageId,
        text: userMessage,
        sender: 'user',
        timestamp: new Date()
      }
    ]);
    setInputValue('');
    setIsLoading(true);

    try {
      // Prepare the request payload
      const requestBody: QueryRequest = {
        question: userMessage,
        selected_text: currentSelectedText || undefined
      };

      // Call the backend API - use environment variable or default to localhost
      const API_BASE_URL = process.env.REACT_APP_API_BASE_URL || 'http://localhost:8000';
      const response = await fetch(`${API_BASE_URL}/api/query`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(requestBody),
      });

      if (!response.ok) {
        throw new Error(`API request failed with status ${response.status}`);
      }

      const data: QueryResponse = await response.json();

      // Add bot response to chat
      setMessages(prev => [
        ...prev,
        {
          id: Date.now().toString(),
          text: data.answer,
          sender: 'bot',
          timestamp: new Date()
        }
      ]);

      // Clear selected text after using it
      if (currentSelectedText) {
        setSelectedText('');
      }
    } catch (error) {
      console.error('Error sending message:', error);
      setMessages(prev => [
        ...prev,
        {
          id: Date.now().toString(),
          text: 'Sorry, I encountered an error processing your request. Please try again.',
          sender: 'bot',
          timestamp: new Date()
        }
      ]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  // Function to handle feedback on a message
  const handleFeedback = (messageId: string, feedback: 'positive' | 'negative') => {
    setMessages(prev =>
      prev.map(msg =>
        msg.id === messageId ? { ...msg, feedback } : msg
      )
    );
  };

  // Function to clear chat history
  const clearChatHistory = () => {
    setMessages([]);
    localStorage.removeItem(`chatbot_messages_${sessionId}`);
  };

  // Function to start a new session
  const startNewSession = () => {
    const newSessionId = Date.now().toString();
    setSessionId(newSessionId);
    localStorage.setItem('chatbot_session_id', newSessionId);
    setMessages([]);
    localStorage.removeItem(`chatbot_messages_${sessionId}`);
  };

  return (
    <div className="fixed bottom-6 right-6 z-50">
      {isOpen ? (
        <div className="w-80 h-96 bg-white dark:bg-gray-800 rounded-lg shadow-xl flex flex-col border border-gray-200 dark:border-gray-700">
          {/* Header */}
          <div className="bg-blue-600 text-white p-3 rounded-t-lg flex justify-between items-center">
            <div className="flex items-center">
              <span className="mr-2">🤖</span>
              <span className="font-semibold">AI Assistant</span>
            </div>
            <div className="flex space-x-2">
              <button
                onClick={startNewSession}
                className="text-white hover:text-gray-200 focus:outline-none text-sm"
                title="Start new chat"
              >
                🔄
              </button>
              <button
                onClick={() => setIsOpen(false)}
                className="text-white hover:text-gray-200 focus:outline-none"
              >
                ✕
              </button>
            </div>
          </div>

          {/* Messages Container */}
          <div className="flex-1 overflow-y-auto p-3 bg-gray-50 dark:bg-gray-900">
            {messages.length === 0 ? (
              <div className="h-full flex flex-col items-center justify-center text-gray-500 dark:text-gray-400">
                <p className="text-center mb-4">Ask me anything about Physical AI & Humanoid Robotics!</p>
                <p className="text-sm text-center">Select text on the page to ask context-specific questions.</p>
              </div>
            ) : (
              <div className="space-y-2">
                {messages.map((msg) => (
                  <div
                    key={msg.id}
                    className={`max-w-[85%] break-words p-2 rounded-lg ${
                      msg.sender === 'user'
                        ? 'bg-blue-100 dark:bg-blue-900 ml-auto text-right'
                        : 'bg-gray-200 dark:bg-gray-700'
                    }`}
                  >
                    {msg.text}
                    {msg.sender === 'bot' && (
                      <div className="flex mt-1 space-x-1">
                        <button
                          onClick={() => handleFeedback(msg.id, 'positive')}
                          className={`text-xs ${msg.feedback === 'positive' ? 'text-green-600' : 'text-gray-500 hover:text-green-600'}`}
                          aria-label="Thumbs up"
                        >
                          👍
                        </button>
                        <button
                          onClick={() => handleFeedback(msg.id, 'negative')}
                          className={`text-xs ${msg.feedback === 'negative' ? 'text-red-600' : 'text-gray-500 hover:text-red-600'}`}
                          aria-label="Thumbs down"
                        >
                          👎
                        </button>
                      </div>
                    )}
                  </div>
                ))}
                {isLoading && (
                  <div className="bg-gray-200 dark:bg-gray-700 p-2 rounded-lg">
                    <div className="flex space-x-2">
                      <div className="w-2 h-2 bg-gray-500 rounded-full animate-bounce"></div>
                      <div className="w-2 h-2 bg-gray-500 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
                      <div className="w-2 h-2 bg-gray-500 rounded-full animate-bounce" style={{ animationDelay: '0.4s' }}></div>
                    </div>
                  </div>
                )}
                <div ref={messagesEndRef} />
              </div>
            )}
          </div>

          {/* Input Area */}
          <div className="p-2 border-t border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800">
            <div className="flex">
              <input
                type="text"
                value={inputValue}
                onChange={(e) => setInputValue(e.target.value)}
                onKeyPress={handleKeyPress}
                placeholder="Ask a question..."
                className="flex-1 p-2 text-sm border border-gray-300 dark:border-gray-600 rounded-l focus:outline-none focus:ring-1 focus:ring-blue-500 dark:bg-gray-700 dark:text-white"
                disabled={isLoading}
              />
              <button
                onClick={handleSendMessage}
                disabled={isLoading || !inputValue.trim()}
                className={`px-3 py-2 text-white text-sm font-medium rounded-r ${
                  isLoading || !inputValue.trim()
                    ? 'bg-gray-400 cursor-not-allowed'
                    : 'bg-blue-600 hover:bg-blue-700'
                }`}
              >
                Send
              </button>
            </div>
            {selectedText && (
              <div className="mt-1 text-xs text-gray-500 dark:text-gray-400 bg-yellow-50 dark:bg-yellow-900/20 p-1 rounded">
                Using selected text ({selectedText.length} chars)
              </div>
            )}
          </div>
        </div>
      ) : (
        <button
          onClick={() => setIsOpen(true)}
          className="w-14 h-14 bg-blue-600 text-white rounded-full shadow-lg flex items-center justify-center hover:bg-blue-700 transition-colors focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-opacity-50"
          aria-label="Open chatbot"
        >
          <span className="text-2xl">🤖</span>
        </button>
      )}
    </div>
  );
};

export default ChatbotWidget;