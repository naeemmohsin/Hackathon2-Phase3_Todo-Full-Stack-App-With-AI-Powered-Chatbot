'use client';

import type { Message } from '@/lib/types';

interface MessageItemProps {
  message: Message;
}

export default function MessageItem({ message }: MessageItemProps) {
  const isUser = message.role === 'user';

  return (
    <div
      className={`flex ${isUser ? 'justify-end' : 'justify-start'} mb-4`}
    >
      <div
        className={`flex items-start gap-3 max-w-[80%] ${
          isUser ? 'flex-row-reverse' : 'flex-row'
        }`}
      >
        {/* Avatar */}
        <div
          className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center text-sm font-medium ${
            isUser
              ? 'bg-primary-600 text-white'
              : 'bg-gray-200 text-gray-600'
          }`}
        >
          {isUser ? 'U' : 'AI'}
        </div>

        {/* Message bubble */}
        <div
          className={`rounded-2xl px-4 py-2 ${
            isUser
              ? 'bg-primary-600 text-white'
              : 'bg-gray-100 text-gray-900'
          } ${message.status === 'sending' ? 'opacity-70' : ''} ${
            message.status === 'error' ? 'border-2 border-red-500' : ''
          }`}
        >
          <p className="whitespace-pre-wrap">{message.content}</p>

          {/* Tool calls display for assistant messages */}
          {!isUser && message.tool_calls && message.tool_calls.length > 0 && (
            <div className="mt-2 pt-2 border-t border-gray-200">
              <details className="text-xs">
                <summary className="cursor-pointer text-gray-500 hover:text-gray-700">
                  {message.tool_calls.length} tool{message.tool_calls.length > 1 ? 's' : ''} used
                </summary>
                <ul className="mt-1 space-y-1">
                  {message.tool_calls.map((tc, idx) => (
                    <li key={idx} className="text-gray-600">
                      <span className="font-mono">{tc.tool}</span>
                      {tc.result?.success ? (
                        <span className="text-green-600 ml-1">OK</span>
                      ) : tc.result ? (
                        <span className="text-red-600 ml-1">FAILED</span>
                      ) : (
                        <span className="text-gray-400 ml-1">--</span>
                      )}
                    </li>
                  ))}
                </ul>
              </details>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
