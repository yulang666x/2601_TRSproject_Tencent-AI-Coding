const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('electronAPI', {
  checkWSLService: () => ipcRenderer.invoke('check-wsl-service'),
  sendChatMessage: (message, role, temperature, maxTokens) =>
    ipcRenderer.invoke('send-chat-message', { message, role, temperature, maxTokens }),
  getModels: () => ipcRenderer.invoke('get-models'),

  // 对话历史相关API
  saveConversation: (conversation) => ipcRenderer.invoke('save-conversation', conversation),
  getConversations: () => ipcRenderer.invoke('get-conversations'),
  getConversation: (conversationId) => ipcRenderer.invoke('get-conversation', conversationId),
  deleteConversation: (conversationId) => ipcRenderer.invoke('delete-conversation', conversationId),
  clearConversations: () => ipcRenderer.invoke('clear-conversations'),

  // 设置相关API
  saveSetting: (key, value) => ipcRenderer.invoke('save-setting', { key, value }),
  getSetting: (key, defaultValue) => ipcRenderer.invoke('get-setting', { key, defaultValue }),
  getAllSettings: () => ipcRenderer.invoke('get-all-settings'),

  // 数据备份API
  backupData: (backupPath) => ipcRenderer.invoke('backup-data', backupPath),

  // 存储统计API
  getStorageStats: () => ipcRenderer.invoke('get-storage-stats'),

  // 反馈评分API
  saveFeedback: (feedback) => ipcRenderer.invoke('save-feedback', feedback)
});
