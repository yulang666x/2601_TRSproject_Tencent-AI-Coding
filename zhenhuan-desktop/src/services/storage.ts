import { Message, Conversation } from '../types';

class StorageService {
  // 保存对话
  async saveConversation(conversation: Conversation): Promise<{ success: boolean; error?: string }> {
    if (!window.electronAPI) {
      console.warn('Electron API不可用,使用localStorage');
      try {
        const conversations = this.getLocalConversations();
        const index = conversations.findIndex(c => c.id === conversation.id);
        
        if (index >= 0) {
          conversations[index] = { ...conversation, updatedAt: Date.now() };
        } else {
          conversations.push({
            ...conversation,
            createdAt: Date.now(),
            updatedAt: Date.now()
          });
        }
        
        conversations.sort((a, b) => b.updatedAt - a.updatedAt);
        localStorage.setItem('conversations', JSON.stringify(conversations));
        return { success: true };
      } catch (error) {
        return { success: false, error: error instanceof Error ? error.message : '未知错误' };
      }
    }

    return await window.electronAPI.saveConversation(conversation);
  }

  // 获取所有对话
  async getConversations(): Promise<Conversation[]> {
    if (!window.electronAPI) {
      console.warn('Electron API不可用,使用localStorage');
      return this.getLocalConversations();
    }

    const result = await window.electronAPI.getConversations();
    return result.success ? result.data : [];
  }

  // 获取单个对话
  async getConversation(conversationId: string): Promise<Conversation | null> {
    if (!window.electronAPI) {
      console.warn('Electron API不可用,使用localStorage');
      const conversations = this.getLocalConversations();
      return conversations.find(c => c.id === conversationId) || null;
    }

    const result = await window.electronAPI.getConversation(conversationId);
    return result.success ? result.data : null;
  }

  // 删除对话
  async deleteConversation(conversationId: string): Promise<{ success: boolean; error?: string }> {
    if (!window.electronAPI) {
      console.warn('Electron API不可用,使用localStorage');
      try {
        const conversations = this.getLocalConversations();
        const filtered = conversations.filter(c => c.id !== conversationId);
        localStorage.setItem('conversations', JSON.stringify(filtered));
        return { success: true };
      } catch (error) {
        return { success: false, error: error instanceof Error ? error.message : '未知错误' };
      }
    }

    return await window.electronAPI.deleteConversation(conversationId);
  }

  // 清空所有对话
  async clearConversations(): Promise<{ success: boolean; error?: string }> {
    if (!window.electronAPI) {
      console.warn('Electron API不可用,使用localStorage');
      try {
        localStorage.removeItem('conversations');
        return { success: true };
      } catch (error) {
        return { success: false, error: error instanceof Error ? error.message : '未知错误' };
      }
    }

    return await window.electronAPI.clearConversations();
  }

  // 保存设置
  async saveSetting(key: string, value: any): Promise<{ success: boolean; error?: string }> {
    if (!window.electronAPI) {
      console.warn('Electron API不可用,使用localStorage');
      try {
        const settings = JSON.parse(localStorage.getItem('settings') || '{}');
        settings[key] = value;
        localStorage.setItem('settings', JSON.stringify(settings));
        return { success: true };
      } catch (error) {
        return { success: false, error: error instanceof Error ? error.message : '未知错误' };
      }
    }

    return await window.electronAPI.saveSetting(key, value);
  }

  // 获取设置
  async getSetting(key: string, defaultValue?: any): Promise<any> {
    if (!window.electronAPI) {
      console.warn('Electron API不可用,使用localStorage');
      const settings = JSON.parse(localStorage.getItem('settings') || '{}');
      return settings[key] !== undefined ? settings[key] : defaultValue;
    }

    const result = await window.electronAPI.getSetting(key, defaultValue);
    return result.success ? result.data : defaultValue;
  }

  // 获取存储统计
  async getStorageStats(): Promise<{
    totalConversations: number;
    totalMessages: number;
    dataPath?: string;
  }> {
    if (!window.electronAPI) {
      console.warn('Electron API不可用,使用localStorage');
      const conversations = this.getLocalConversations();
      return {
        totalConversations: conversations.length,
        totalMessages: conversations.reduce((sum, conv) => sum + (conv.messages?.length || 0), 0)
      };
    }

    const result = await window.electronAPI.getStorageStats();
    return result.success ? result.data : { totalConversations: 0, totalMessages: 0 };
  }

  // 数据备份
  async backupData(backupPath: string): Promise<{ success: boolean; path?: string; error?: string }> {
    if (!window.electronAPI) {
      return { success: false, error: 'Electron API不可用' };
    }

    return await window.electronAPI.backupData(backupPath);
  }

  // 从localStorage获取对话(降级方案)
  private getLocalConversations(): Conversation[] {
    try {
      const data = localStorage.getItem('conversations');
      return data ? JSON.parse(data) : [];
    } catch (error) {
      console.error('加载本地对话失败:', error);
      return [];
    }
  }
}

export default new StorageService();
