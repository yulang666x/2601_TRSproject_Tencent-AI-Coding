// 对话消息类型
export interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  senderId: string;
  senderName: string;
  timestamp: number;
  rating?: MessageRating;
}

// 消息评分类型
export interface MessageRating {
  messageId: string;
  consistencyScore: number; // 角色一致性 (1-5)
  accuracyScore: number; // 历史准确性 (1-5)
  naturalnessScore: number; // 自然度 (1-5)
  emotionScore: number; // 情感表达 (1-5)
  overallScore: number; // 总体评分 (1-5)
  comment?: string; // 用户评论
  timestamp: number;
}

// 对话会话类型
export interface Conversation {
  id: string;
  title: string;
  mode: 'chat' | 'roleplay' | 'chatroom';
  userRoleId?: string;
  messages: Message[];
  createdAt: number;
  updatedAt: number;
}

// 角色属性养成类型
export interface CharacterAttributes {
  characterId: string;
  loyalty: number;       // 忠诚度 (0-100)
  wisdom: number;        // 智慧值 (0-100)
  favorability: number;  // 好感度 (0-100)
  intimacy: number;      // 亲密度 (0-100)
  trust: number;         // 信任度 (0-100)
  updatedAt: number;
}

// 角色成就类型
export interface Achievement {
  id: string;
  title: string;
  description: string;
  icon: string;
  unlockedAt: number;
}

// 提示词工程类型
export interface PromptContext {
  systemPrompt: string;
  scenePrompt: string;
  userPrompt: string;
  rulesPrompt: string;
}

// 用户画像类型
export interface UserProfile {
  technicalLevel: 'beginner' | 'intermediate' | 'expert';
  conversationStyle: 'concise' | 'detailed' | 'poetic';
  preferredTopics: string[];
  emotionalTendency: string;
}

// 应用状态类型
export interface AppState {
  selectedCharacter: string;
  selectedUserRole: string;
  mode: 'chat' | 'roleplay' | 'chatroom';
  conversations: Conversation[];
  currentConversation: Conversation | null;
  isServiceConnected: boolean;
  isLoading: boolean;
}
