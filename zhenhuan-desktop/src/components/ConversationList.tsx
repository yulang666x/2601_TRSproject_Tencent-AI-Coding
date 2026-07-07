import React from 'react';
import { Conversation } from '../types';
import './ConversationList.css';

interface ConversationListProps {
  conversations: Conversation[];
  currentConversationId: string | null;
  onSelectConversation: (conversationId: string) => void;
  onDeleteConversation: (conversationId: string) => void;
  onNewConversation: () => void;
  onClearAll: () => void;
}

const ConversationList: React.FC<ConversationListProps> = ({
  conversations,
  currentConversationId,
  onSelectConversation,
  onDeleteConversation,
  onNewConversation,
  onClearAll
}) => {
  const formatDate = (timestamp: number) => {
    const date = new Date(timestamp);
    const now = new Date();
    const diff = now.getTime() - date.getTime();
    const days = Math.floor(diff / (1000 * 60 * 60 * 24));

    if (days === 0) {
      return '今天 ' + date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' });
    } else if (days === 1) {
      return '昨天 ' + date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' });
    } else if (days < 7) {
      return `${days}天前`;
    } else {
      return date.toLocaleDateString('zh-CN');
    }
  };

  return (
    <div className="conversation-list">
      <div className="conversation-header">
        <h3>对话历史</h3>
        <button className="btn-new" onClick={onNewConversation} title="新建对话">
          +
        </button>
      </div>

      <div className="conversations">
        {conversations.length === 0 ? (
          <div className="empty-state">
            <p>暂无对话历史</p>
          </div>
        ) : (
          conversations.map((conv) => (
            <div
              key={conv.id}
              className={`conversation-item ${currentConversationId === conv.id ? 'active' : ''}`}
            >
              <div
                className="conversation-info"
                onClick={() => onSelectConversation(conv.id)}
              >
                <div className="conversation-title">{conv.title}</div>
                <div className="conversation-meta">
                  <span className="conversation-date">{formatDate(conv.updatedAt)}</span>
                  <span className="conversation-count">{conv.messages.length}条消息</span>
                </div>
              </div>
              <button
                className="btn-delete"
                onClick={(e) => {
                  e.stopPropagation();
                  onDeleteConversation(conv.id);
                }}
                title="删除对话"
              >
                ×
              </button>
            </div>
          ))
        )}
      </div>

      {conversations.length > 0 && (
        <div className="conversation-footer">
          <button className="btn-clear" onClick={onClearAll}>
            清空所有
          </button>
        </div>
      )}
    </div>
  );
};

export default ConversationList;
