'use client';

import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import type { Message } from '@/lib/types';
import {
  sendChatMessage,
  getConversationId,
  setConversationId,
  clearConversationId,
  clearToken,
} from '@/lib/api';
import MessageList from './MessageList';
import ChatInput from './ChatInput';
import Button from '@/components/ui/Button';

interface ChatContainerProps {
  userId: string;
}

export default function ChatContainer({ userId }: ChatContainerProps) {
  const router = useRouter();
  const [messages, setMessages] = useState<Message[]>([]);
  const [conversationId, setConversationIdState] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Load conversation_id from localStorage on mount
  useEffect(() => {
    const savedId = getConversationId();
    if (savedId) {
      setConversationIdState(savedId);
    }
  }, []);

  const handleSendMessage = async (content: string) => {
    // Clear any previous error
    setError(null);

    // Create optimistic user message
    const userMessage: Message = {
      id: `temp-${Date.now()}`,
      role: 'user',
      content,
      timestamp: new Date().toISOString(),
      status: 'sending',
    };

    // Add user message to state
    setMessages((prev) => [...prev, userMessage]);
    setIsLoading(true);

    try {
      // Call API
      const response = await sendChatMessage(userId, {
        message: content,
        conversation_id: conversationId || undefined,
      });

      // Update conversation_id if new
      if (response.conversation_id) {
        setConversationIdState(response.conversation_id);
        setConversationId(response.conversation_id);
      }

      // Update user message status to sent
      setMessages((prev) =>
        prev.map((msg) =>
          msg.id === userMessage.id ? { ...msg, status: 'sent' as const } : msg
        )
      );

      // Add assistant message
      const assistantMessage: Message = {
        id: `assistant-${Date.now()}`,
        role: 'assistant',
        content: response.response,
        timestamp: new Date().toISOString(),
        tool_calls: response.tool_calls,
      };

      setMessages((prev) => [...prev, assistantMessage]);
    } catch (err) {
      // Update user message status to error
      setMessages((prev) =>
        prev.map((msg) =>
          msg.id === userMessage.id ? { ...msg, status: 'error' as const } : msg
        )
      );

      // Handle specific error cases
      const errorMessage = err instanceof Error ? err.message : 'Failed to send message';

      if (errorMessage.includes('Session expired') || errorMessage.includes('401')) {
        // 401 handling - redirect to login
        clearToken();
        router.replace('/login');
        return;
      }

      if (errorMessage.includes('not found') || errorMessage.includes('404')) {
        // 404 handling - clear conversation and start fresh
        clearConversationId();
        setConversationIdState(null);
        setError('Conversation not found. Starting a new conversation.');
        return;
      }

      setError(errorMessage);
    } finally {
      setIsLoading(false);
    }
  };

  const handleNewConversation = () => {
    setMessages([]);
    setConversationIdState(null);
    clearConversationId();
    setError(null);
  };

  return (
    <div className="flex flex-col h-full glass-card rounded-2xl overflow-hidden">
      {/* Header */}
      <div className="flex items-center justify-between px-4 py-3 border-b border-surface-200 dark:border-surface-700">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 rounded-lg gradient-bg flex items-center justify-center">
            <svg className="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
            </svg>
          </div>
          <h2 className="text-lg font-semibold text-surface-900 dark:text-surface-100">AI Assistant</h2>
        </div>
        <Button
          variant="ghost"
          size="sm"
          onClick={handleNewConversation}
        >
          <svg className="w-4 h-4 mr-1.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
          </svg>
          New Chat
        </Button>
      </div>

      {/* Error alert */}
      {error && (
        <div className="mx-4 mt-4 p-3 rounded-xl bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 animate-fade-in">
          <div className="flex items-start gap-2">
            <svg className="w-5 h-5 text-red-500 flex-shrink-0 mt-0.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
            <div className="flex-1">
              <p className="text-sm text-red-700 dark:text-red-300">{error}</p>
              <button
                onClick={() => setError(null)}
                className="mt-1 text-xs text-red-600 dark:text-red-400 hover:underline"
              >
                Dismiss
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Messages */}
      <MessageList messages={messages} isLoading={isLoading} />

      {/* Input */}
      <ChatInput
        onSend={handleSendMessage}
        disabled={false}
        isLoading={isLoading}
      />
    </div>
  );
}
