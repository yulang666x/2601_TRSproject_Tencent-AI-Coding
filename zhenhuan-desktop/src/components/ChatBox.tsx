import { useState, useRef, useEffect } from 'react';
import RatingModal from './RatingModal';
import { Message, MessageRating } from '../types';
import './ChatBox.css';

interface ChatBoxProps {
  messages: Message[];
  isLoading: boolean;
  onSendMessage: (message: string) => void;
  onRateMessage?: (rating: MessageRating) => void;
}

export default function ChatBox({ messages, isLoading, onSendMessage, onRateMessage }: ChatBoxProps) {
  const [inputValue, setInputValue] = useState('');
  const [ratingMessageId, setRatingMessageId] = useState<string | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // 自动滚动到底部
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (inputValue.trim() && !isLoading) {
      onSendMessage(inputValue.trim());
      setInputValue('');
    }
  };

  const handleRateClick = (messageId: string) => {
    setRatingMessageId(messageId);
  };

  const handleRatingSubmit = (rating: MessageRating) => {
    if (onRateMessage) {
      onRateMessage(rating);
    }
    setRatingMessageId(null);
  };

  const getCharacterName = (message: Message): string => {
    return message.senderName;
  };

  return (
    <div className="chat-box">
      <div className="messages-container">
        {messages.length === 0 ? (
          <div className="empty-state">
            <p>✨ 开始对话吧...</p>
          </div>
        ) : (
          messages.map((message) => (
            <div key={message.id} className={`message ${message.role}`}>
              <div className="message-content">
                <div className="message-sender">
                  {message.senderName}
                </div>
                <div className="message-text">{message.content}</div>
                {message.role === 'assistant' && !message.rating && (
                  <button
                    className="rate-button"
                    onClick={() => handleRateClick(message.id)}
                    title="评价此回复"
                  >
                    ⭐ 评价
                  </button>
                )}
                {message.rating && (
                  <div className="rating-badge">
                    已评分: {message.rating.overallScore}★
                  </div>
                )}
              </div>
            </div>
          ))
        )}
        {isLoading && (
          <div className="message assistant">
            <div className="message-content">
              <div className="message-text typing">
                <span>正在思考...</span>
              </div>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      <form className="input-form" onSubmit={handleSubmit}>
        <input
          type="text"
          value={inputValue}
          onChange={(e) => setInputValue(e.target.value)}
          placeholder="输入消息..."
          disabled={isLoading}
        />
        <button type="submit" disabled={isLoading || !inputValue.trim()}>
          {isLoading ? '发送中...' : '发送'}
        </button>
      </form>

      {ratingMessageId && (
        <RatingModal
          messageId={ratingMessageId}
          characterName={messages.find(m => m.id === ratingMessageId)?.senderName || '角色'}
          onClose={() => setRatingMessageId(null)}
          onSubmit={handleRatingSubmit}
        />
      )}
    </div>
  );
}
