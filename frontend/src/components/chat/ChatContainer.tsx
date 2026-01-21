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
    <div className="flex flex-col h-full bg-white rounded-lg shadow">
      {/* Header */}
      <div className="flex items-center justify-between px-4 py-3 border-b border-gray-200">
        <h2 className="text-lg font-semibold text-gray-900">AI Assistant</h2>
        <Button
          variant="secondary"
          onClick={handleNewConversation}
          className="text-sm"
        >
          New Conversation
        </Button>
      </div>

      {/* Error alert */}
      {error && (
        <div className="mx-4 mt-4 p-3 bg-red-50 border border-red-200 rounded-lg">
          <p className="text-sm text-red-700">{error}</p>
          <button
            onClick={() => setError(null)}
            className="mt-1 text-xs text-red-600 underline hover:no-underline"
          >
            Dismiss
          </button>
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
