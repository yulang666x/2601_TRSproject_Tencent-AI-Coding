import { useState, useEffect } from 'react';
import CharacterSelector from './components/CharacterSelector';
import UserRoleSelector from './components/UserRoleSelector';
import ModeSelector from './components/ModeSelector';
import ChatBox from './components/ChatBox';
import ConversationList from './components/ConversationList';
import AttributesPanel from './components/AttributesPanel';
import { characters, getCharacterById } from './config/characters';
import type { Message, MessageRating, Conversation, CharacterAttributes, Achievement } from './types';
import storage from './services/storage';
import attributesService from './services/attributes';
import './App.css';

interface Character {
  id: string;
  name: string;
  avatar: string;
  description: string;
  personality: string[];
  color: string;
  isPlayable: boolean;
}

function App() {
  const [selectedCharacter, setSelectedCharacter] = useState('zhenhuan');
  const [selectedUserRole, setSelectedUserRole] = useState('huangshang');
  const [mode, setMode] = useState<'chat' | 'roleplay' | 'chatroom'>('roleplay');
  const [messages, setMessages] = useState<Message[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [isServiceConnected, setIsServiceConnected] = useState(false);
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [currentConversationId, setCurrentConversationId] = useState<string | null>(null);
  const [attributes, setAttributes] = useState<CharacterAttributes | null>(null);
  const [achievements, setAchievements] = useState<Achievement[]>([]);

  // 检查服务连接状态
  useEffect(() => {
    const checkService = async () => {
      if (!window.electronAPI) {
        setIsServiceConnected(false);
        return;
      }

      try {
        const result = await window.electronAPI.checkWSLService();
        setIsServiceConnected(result.success);
      } catch (error) {
        console.error('检查服务失败:', error);
        setIsServiceConnected(false);
      }
    };

    checkService();
    const interval = setInterval(checkService, 30000);
    return () => clearInterval(interval);
  }, []);

  // 加载角色属性和成就
  useEffect(() => {
    const loadAttributes = async () => {
      try {
        const charAttrs = await attributesService.getAttributes(selectedCharacter);
        setAttributes(charAttrs);
        const charAchievements = await attributesService.getAchievements(selectedCharacter);
        setAchievements(charAchievements);
      } catch (error) {
        console.error('加载属性失败:', error);
      }
    };

    loadAttributes();
  }, [selectedCharacter]);

  // 加载对话历史
  useEffect(() => {
    const loadConversations = async () => {
      try {
        const loadedConversations = await storage.getConversations();
        setConversations(loadedConversations);
        console.log('已加载对话历史:', loadedConversations.length, '个对话');
      } catch (error) {
        console.error('加载对话历史失败:', error);
      }
    };

    loadConversations();
  }, []);

  // 自动保存当前对话
  useEffect(() => {
    if (messages.length === 0) return;

    const autoSaveConversation = async () => {
      try {
        const conversation: Conversation = {
          id: currentConversationId || Date.now().toString(),
          title: messages[0]?.content.substring(0, 30) || '新对话',
          mode,
          userRoleId: selectedUserRole,
          messages,
          createdAt: Date.now(),
          updatedAt: Date.now()
        };

        if (!currentConversationId) {
          setCurrentConversationId(conversation.id);
        }

        await storage.saveConversation(conversation);
        console.log('对话已自动保存');

        // 刷新对话列表
        const updatedConversations = await storage.getConversations();
        setConversations(updatedConversations);
      } catch (error) {
        console.error('自动保存对话失败:', error);
      }
    };

    // 延迟保存,避免频繁写入
    const timeoutId = setTimeout(autoSaveConversation, 1000);
    return () => clearTimeout(timeoutId);
  }, [messages, mode, selectedUserRole, currentConversationId]);

  const handleSendMessage = async (message: string) => {
    if (!window.electronAPI) {
      alert('请使用Electron桌面应用访问完整功能');
      return;
    }

    const userRole = getCharacterById(selectedUserRole);
    const aiRole = getCharacterById(selectedCharacter);

    if (!aiRole) {
      alert('请选择AI角色');
      return;
    }

    const userMessage: Message = {
      id: Date.now().toString(),
      role: 'user',
      content: message,
      senderId: selectedUserRole,
      senderName: userRole?.name || '我',
      timestamp: Date.now()
    };

    setMessages((prev) => [...prev, userMessage]);
    setIsLoading(true);

    try {
      const result = await window.electronAPI.sendChatMessage(
        message,
        aiRole.name,
        0.7,
        200
      );

      if (result.success && result.data) {
        const assistantMessage: Message = {
          id: (Date.now() + 1).toString(),
          role: 'assistant',
          content: result.data.reply,
          senderId: selectedCharacter,
          senderName: aiRole.name,
          timestamp: Date.now()
        };
        setMessages((prev) => [...prev, assistantMessage]);
      } else {
        throw new Error(result.error || '发送消息失败');
      }
    } catch (error) {
      console.error('发送消息失败:', error);
      alert(`发送消息失败: ${error instanceof Error ? error.message : '未知错误'}`);
    } finally {
      setIsLoading(false);
    }
  };

  const handleCharacterChange = (characterId: string) => {
    setSelectedCharacter(characterId);
    setMessages([]);
  };

  const handleUserRoleChange = (roleId: string) => {
    setSelectedUserRole(roleId);
    setMessages([]);
  };

  const handleModeChange = (newMode: 'chat' | 'roleplay' | 'chatroom') => {
    setMode(newMode);
    setMessages([]);
    setCurrentConversationId(null);
  };

  // 新建对话
  const handleNewConversation = () => {
    setMessages([]);
    setCurrentConversationId(null);
  };

  // 加载对话
  const handleLoadConversation = async (conversationId: string) => {
    try {
      const conversation = await storage.getConversation(conversationId);
      if (conversation) {
        setMessages(conversation.messages);
        setMode(conversation.mode);
        if (conversation.userRoleId) {
          setSelectedUserRole(conversation.userRoleId);
        }
        setCurrentConversationId(conversation.id);
        console.log('已加载对话:', conversation.title);
      }
    } catch (error) {
      console.error('加载对话失败:', error);
    }
  };

  // 删除对话
  const handleDeleteConversation = async (conversationId: string) => {
    if (!window.confirm('确定要删除这个对话吗?')) return;

    try {
      await storage.deleteConversation(conversationId);
      const updatedConversations = await storage.getConversations();
      setConversations(updatedConversations);

      if (currentConversationId === conversationId) {
        setMessages([]);
        setCurrentConversationId(null);
      }

      console.log('对话已删除');
    } catch (error) {
      console.error('删除对话失败:', error);
    }
  };

  // 清空所有对话
  const handleClearAllConversations = async () => {
    if (!window.confirm('确定要清空所有对话历史吗?此操作不可恢复!')) return;

    try {
      await storage.clearConversations();
      setConversations([]);
      setMessages([]);
      setCurrentConversationId(null);
      console.log('所有对话已清空');
    } catch (error) {
      console.error('清空对话失败:', error);
    }
  };

  // 刷新属性
  const handleRefreshAttributes = async () => {
    try {
      const charAttrs = await attributesService.getAttributes(selectedCharacter);
      setAttributes(charAttrs);
      const charAchievements = await attributesService.getAchievements(selectedCharacter);
      setAchievements(charAchievements);
    } catch (error) {
      console.error('刷新属性失败:', error);
    }
  };

  // 处理消息评分
  const handleRateMessage = async (rating: MessageRating) => {
    try {
      // 更新本地消息状态
      setMessages((prevMessages) =>
        prevMessages.map((msg) =>
          msg.id === rating.messageId
            ? { ...msg, rating }
            : msg
        )
      );

      // 保存评分到本地存储
      const ratings = JSON.parse(localStorage.getItem('messageRatings') || '[]');
      ratings.push({
        ...rating,
        character: messages.find(m => m.id === rating.messageId)?.senderId,
        timestamp: Date.now()
      });
      localStorage.setItem('messageRatings', JSON.stringify(ratings));

      // 更新角色属性
      await attributesService.updateAttributes(selectedCharacter, rating);
      await handleRefreshAttributes();

      // 如果有后端API,发送评分数据
      if (window.electronAPI && window.electronAPI.saveFeedback) {
        await window.electronAPI.saveFeedback({
          character: messages.find(m => m.id === rating.messageId)?.senderId || '',
          messageId: rating.messageId,
          consistencyScore: rating.consistencyScore,
          accuracyScore: rating.accuracyScore,
          naturalnessScore: rating.naturalnessScore,
          emotionScore: rating.emotionScore,
          overallScore: rating.overallScore,
          comment: rating.comment
        });
      }

      console.log('评分已保存:', rating);
    } catch (error) {
      console.error('保存评分失败:', error);
    }
  };

  const aiCharacters = characters.filter((c: Character) => !c.isPlayable);

  return (
    <div className="app">
      <header className="app-header">
        <div className="header-title">
          <h1>🏮 甄嬛传角色对话系统</h1>
        </div>
        <div className="header-status">
          <span className={`status-indicator ${isServiceConnected ? 'connected' : 'disconnected'}`}>
            {isServiceConnected ? '● 已连接' : '○ 未连接'}
          </span>
        </div>
      </header>

      <div className="app-content">
        <aside className="sidebar-left">
          <ConversationList
            conversations={conversations}
            currentConversationId={currentConversationId}
            onSelectConversation={handleLoadConversation}
            onDeleteConversation={handleDeleteConversation}
            onNewConversation={handleNewConversation}
            onClearAll={handleClearAllConversations}
          />
        </aside>

        <aside className="sidebar">
          <ModeSelector currentMode={mode} onSelectMode={handleModeChange} />

          {mode === 'chatroom' ? (
            <div className="chatroom-info">
              <h3>多人聊天室</h3>
              <p>所有角色都可以参与对话</p>
              <div className="all-characters">
                {characters.map((char: Character) => (
                  <div key={char.id} className="mini-character">
                    <span>{char.avatar}</span>
                    <span>{char.name}</span>
                  </div>
                ))}
              </div>
            </div>
          ) : mode === 'roleplay' ? (
            <>
              <UserRoleSelector
                selectedUserRole={selectedUserRole}
                onSelectUserRole={handleUserRoleChange}
              />
              <CharacterSelector
                characters={aiCharacters}
                selectedCharacter={selectedCharacter}
                onSelectCharacter={handleCharacterChange}
              />
            </>
          ) : (
            <CharacterSelector
              characters={characters}
              selectedCharacter={selectedCharacter}
              onSelectCharacter={handleCharacterChange}
            />
          )}

          <AttributesPanel
            characterId={selectedCharacter}
            attributes={attributes}
            achievements={achievements}
            onRefresh={handleRefreshAttributes}
          />
        </aside>

        <main className="chat-area">
          <ChatBox
            messages={messages}
            isLoading={isLoading}
            onSendMessage={handleSendMessage}
            onRateMessage={handleRateMessage}
          />
        </main>
      </div>
    </div>
  );
}

export default App;
