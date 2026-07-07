const { app, BrowserWindow, ipcMain } = require('electron');
const path = require('path');
const storage = require('./storage');

let mainWindow;

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1200,
    height: 800,
    backgroundColor: '#ffffff',
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true,
      preload: path.join(__dirname, 'preload.js')
    },
    show: false // 延迟显示,等待内容加载
  });

  // 始终加载Vite开发服务器
  mainWindow.loadURL('http://localhost:5173');
  
  // 页面加载完成后显示窗口
  mainWindow.webContents.on('did-finish-load', () => {
    mainWindow.show();
    // 打开开发者工具方便调试
    if (process.env.NODE_ENV !== 'production') {
      mainWindow.webContents.openDevTools();
    }
  });

  mainWindow.on('closed', () => {
    mainWindow = null;
  });
}

app.whenReady().then(() => {
  createWindow();
  
  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) {
      createWindow();
    }
  });
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') {
    app.quit();
  }
});

ipcMain.handle('check-wsl-service', async () => {
  const axios = require('axios');
  try {
    const response = await axios.get('http://localhost:5000/health');
    return { success: true, data: response.data };
  } catch (error) {
    return { success: false, error: error.message };
  }
});

ipcMain.handle('send-chat-message', async (event, { message, role, temperature, maxTokens }) => {
  const axios = require('axios');
  try {
    const response = await axios.post('http://localhost:5000/chat', {
      message,
      role,
      temperature: temperature || 0.7,
      max_tokens: maxTokens || 500
    });
    return { success: true, data: response.data };
  } catch (error) {
    return { success: false, error: error.message };
  }
});

ipcMain.handle('get-models', async () => {
  const axios = require('axios');
  try {
    const response = await axios.get('http://localhost:5000/models');
    return { success: true, data: response.data };
  } catch (error) {
    return { success: false, error: error.message };
  }
});

// 对话历史相关IPC
ipcMain.handle('save-conversation', async (event, conversation) => {
  return storage.saveConversation(conversation);
});

ipcMain.handle('get-conversations', async () => {
  const conversations = storage.getConversations();
  return { success: true, data: conversations };
});

ipcMain.handle('get-conversation', async (event, conversationId) => {
  const conversation = storage.getConversation(conversationId);
  return { success: true, data: conversation };
});

ipcMain.handle('delete-conversation', async (event, conversationId) => {
  return storage.deleteConversation(conversationId);
});

ipcMain.handle('clear-conversations', async () => {
  return storage.clearAllConversations();
});

// 设置相关IPC
ipcMain.handle('save-setting', async (event, { key, value }) => {
  return storage.saveSetting(key, value);
});

ipcMain.handle('get-setting', async (event, { key, defaultValue }) => {
  const value = storage.getSetting(key, defaultValue);
  return { success: true, data: value };
});

ipcMain.handle('get-all-settings', async () => {
  const settings = storage.getAllSettings();
  return { success: true, data: settings };
});

// 数据备份IPC
ipcMain.handle('backup-data', async (event, backupPath) => {
  return storage.backupData(backupPath);
});

// 存储统计IPC
ipcMain.handle('get-storage-stats', async () => {
  const stats = storage.getStorageStats();
  return { success: true, data: stats };
});

// 反馈评分IPC
ipcMain.handle('save-feedback', async (event, feedback) => {
  const axios = require('axios');
  try {
    const response = await axios.post('http://localhost:5000/feedback', feedback);
    return { success: true, data: response.data };
  } catch (error) {
    return { success: false, error: error.message };
  }
});
