'use client';

import { useState, useEffect, useRef } from 'react';
import { useAppStore } from '@/store';
import { apiService } from '@/services/api';
import { ChatMessage } from '@/types';

interface ChatInterfaceProps {
  sessionId?: string;
  selectedText?: string;
}

const ChatInterface = ({ sessionId, selectedText }: ChatInterfaceProps) => {
  const { chat, addMessage, updateChatLoading, updateSelectedText, clearChat } = useAppStore();
  const [inputValue, setInputValue] = useState('');
  const [isInitialized, setIsInitialized] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Initialize with selected text if provided
  useEffect(() => {
    if (selectedText && !isInitialized) {
      updateSelectedText(selectedText);
      setIsInitialized(true);
    }
  }, [selectedText, isInitialized, updateSelectedText]);

  // Scroll to bottom when messages change
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [chat.messages]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!inputValue.trim()) return;

    // Add user message to the chat
    const userMessage: ChatMessage = {
      id: Date.now().toString(),
      content: inputValue,
      role: 'user',
      timestamp: new Date(),
    };

    addMessage(inputValue, 'user');
    setInputValue('');
    updateChatLoading(true);

    try {
      // Prepare the query data
      const queryData = {
        query: inputValue,
        selectedText: chat.selectedText || undefined,
        context: chat.selectedText ? 'based on selected text' : undefined,
      };

      // Call the RAG API
      const response = await apiService.queryRag(queryData);

      if (response.success && response.data) {
        // Add assistant response to the chat
        addMessage(response.data.answer, 'assistant');
      } else {
        // Add error message to the chat
        addMessage('Sorry, I encountered an error processing your request.', 'assistant');
      }
    } catch (error) {
      console.error('Error querying RAG:', error);
      addMessage('Sorry, I encountered an error processing your request.', 'assistant');
    } finally {
      updateChatLoading(false);
    }
  };

  const handleClearChat = () => {
    clearChat();
  };

  return (
    <div className="flex flex-col h-full bg-white dark:bg-gray-800 rounded-lg shadow">
      {/* Chat header */}
      <div className="p-4 border-b border-gray-200 dark:border-gray-700 flex justify-between items-center">
        <h2 className="text-lg font-semibold text-gray-900 dark:text-white">RAG Chatbot</h2>
        <button
          onClick={handleClearChat}
          className="text-sm text-gray-500 hover:text-gray-700 dark:text-gray-400 dark:hover:text-gray-300"
        >
          Clear Chat
        </button>
      </div>

      {/* Messages container */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4 max-h-[400px]">
        {chat.messages.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-full text-center text-gray-500 dark:text-gray-400">
            <p>Ask me anything about the content!</p>
            {chat.selectedText && (
              <p className="mt-2 text-sm">
                I can answer questions based on: "{chat.selectedText.substring(0, 50)}..."
              </p>
            )}
          </div>
        ) : (
          chat.messages.map((message) => (
            <div
              key={message.id}
              className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}
            >
              <div
                className={`max-w-[80%] rounded-lg px-4 py-2 ${
                  message.role === 'user'
                    ? 'bg-blue-500 text-white'
                    : 'bg-gray-200 dark:bg-gray-700 text-gray-800 dark:text-gray-200'
                }`}
              >
                <div className="whitespace-pre-wrap">{message.content}</div>
                <div className={`text-xs mt-1 ${message.role === 'user' ? 'text-blue-100' : 'text-gray-500 dark:text-gray-400'}`}>
                  {message.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                </div>
              </div>
            </div>
          ))
        )}
        {chat.isLoading && (
          <div className="flex justify-start">
            <div className="bg-gray-200 dark:bg-gray-700 text-gray-800 dark:text-gray-200 rounded-lg px-4 py-2">
              <div className="flex items-center">
                <div className="spinner"></div>
                <span className="ml-2">Thinking...</span>
              </div>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Input area */}
      <form onSubmit={handleSubmit} className="p-4 border-t border-gray-200 dark:border-gray-700">
        <div className="flex">
          <input
            type="text"
            value={inputValue}
            onChange={(e) => setInputValue(e.target.value)}
            placeholder={chat.selectedText ? "Ask about the selected text..." : "Ask a question..."}
            className="flex-1 border border-gray-300 dark:border-gray-600 rounded-l-lg px-4 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent dark:bg-gray-700 dark:text-white"
            disabled={chat.isLoading}
          />
          <button
            type="submit"
            disabled={chat.isLoading || !inputValue.trim()}
            className="bg-blue-500 text-white px-4 py-2 rounded-r-lg hover:bg-blue-600 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 disabled:opacity-50"
          >
            Send
          </button>
        </div>
        {chat.selectedText && (
          <div className="mt-2 text-sm text-gray-600 dark:text-gray-400">
            Context: "{chat.selectedText.substring(0, 60)}..."
          </div>
        )}
      </form>
    </div>
  );
};

export default ChatInterface;