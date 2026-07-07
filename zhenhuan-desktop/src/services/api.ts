// API服务接口类型定义
export interface ChatRequest {
  message: string;
  role: string;
  temperature?: number;
  maxTokens?: number;
}

export interface ChatResponse {
  reply: string;
  role: string;
}

export interface HealthResponse {
  service: string;
  llama_server: string;
}

export interface Model {
  name: string;
  size: number;
  size_mb: number;
}

export interface ModelsResponse {
  models: Model[];
}

// Electron API类型
export interface ElectronAPI {
  checkWSLService: () => Promise<{ success: boolean; data?: HealthResponse; error?: string }>;
  sendChatMessage: (
    message: string,
    role: string,
    temperature?: number,
    maxTokens?: number
  ) => Promise<{ success: boolean; data?: ChatResponse; error?: string }>;
  getModels: () => Promise<{ success: boolean; data?: ModelsResponse; error?: string }>;
  saveFeedback: (
    feedback: {
      character: string;
      messageId: string;
      consistencyScore: number;
      accuracyScore: number;
      naturalnessScore: number;
      emotionScore: number;
      overallScore: number;
      comment?: string;
    }
  ) => Promise<{ success: boolean; data?: any; error?: string }>;
}

declare global {
  interface Window {
    electronAPI: ElectronAPI;
  }
}
