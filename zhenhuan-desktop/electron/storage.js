const path = require('path');
const fs = require('fs');
const { app } = require('electron');

// 数据存储路径
const userDataPath = app.getPath('userData');
const dataDir = path.join(userDataPath, 'data');
const conversationsFile = path.join(dataDir, 'conversations.json');
const settingsFile = path.join(dataDir, 'settings.json');

// 确保数据目录存在
if (!fs.existsSync(dataDir)) {
  fs.mkdirSync(dataDir, { recursive: true });
}

// 加载数据
function loadData(filePath, defaultValue = {}) {
  try {
    if (fs.existsSync(filePath)) {
      const data = fs.readFileSync(filePath, 'utf8');
      return JSON.parse(data);
    }
  } catch (error) {
    console.error('加载数据失败:', error);
  }
  return defaultValue;
}

// 保存数据
function saveData(filePath, data) {
  try {
    fs.writeFileSync(filePath, JSON.stringify(data, null, 2), 'utf8');
    return { success: true };
  } catch (error) {
    console.error('保存数据失败:', error);
    return { success: false, error: error.message };
  }
}

// 对话历史相关操作
function saveConversation(conversation) {
  const conversations = loadData(conversationsFile, { list: [] });
  
  // 查找是否已存在
  const index = conversations.list.findIndex(c => c.id === conversation.id);
  
  if (index >= 0) {
    // 更新现有对话
    conversations.list[index] = {
      ...conversation,
      updatedAt: Date.now()
    };
  } else {
    // 添加新对话
    conversations.list.push({
      ...conversation,
      createdAt: Date.now(),
      updatedAt: Date.now()
    });
  }
  
  // 按更新时间排序(最新的在前)
  conversations.list.sort((a, b) => b.updatedAt - a.updatedAt);
  
  return saveData(conversationsFile, conversations);
}

function getConversations() {
  const conversations = loadData(conversationsFile, { list: [] });
  return conversations.list;
}

function getConversation(conversationId) {
  const conversations = loadData(conversationsFile, { list: [] });
  return conversations.list.find(c => c.id === conversationId);
}

function deleteConversation(conversationId) {
  const conversations = loadData(conversationsFile, { list: [] });
  conversations.list = conversations.list.filter(c => c.id !== conversationId);
  return saveData(conversationsFile, conversations);
}

function clearAllConversations() {
  return saveData(conversationsFile, { list: [] });
}

// 设置相关操作
function saveSetting(key, value) {
  const settings = loadData(settingsFile, {});
  settings[key] = value;
  return saveData(settingsFile, settings);
}

function getSetting(key, defaultValue = null) {
  const settings = loadData(settingsFile, {});
  return settings[key] !== undefined ? settings[key] : defaultValue;
}

function getAllSettings() {
  return loadData(settingsFile, {});
}

// 数据备份
function backupData(backupPath) {
  try {
    const backupDir = path.dirname(backupPath);
    if (!fs.existsSync(backupDir)) {
      fs.mkdirSync(backupDir, { recursive: true });
    }

    // 复制整个数据目录
    const backupDataDir = path.join(backupDir, 'data_backup');
    if (fs.existsSync(backupDataDir)) {
      fs.rmSync(backupDataDir, { recursive: true });
    }
    fs.mkdirSync(backupDataDir, { recursive: true });

    // 复制对话文件
    if (fs.existsSync(conversationsFile)) {
      fs.copyFileSync(conversationsFile, path.join(backupDataDir, 'conversations.json'));
    }

    // 复制设置文件
    if (fs.existsSync(settingsFile)) {
      fs.copyFileSync(settingsFile, path.join(backupDataDir, 'settings.json'));
    }

    console.log('数据备份成功:', backupPath);
    return { success: true, path: backupPath };
  } catch (error) {
    console.error('数据备份失败:', error);
    return { success: false, error: error.message };
  }
}

// 获取存储统计信息
function getStorageStats() {
  const conversations = loadData(conversationsFile, { list: [] });
  
  return {
    totalConversations: conversations.list.length,
    totalMessages: conversations.list.reduce((sum, conv) => sum + (conv.messages?.length || 0), 0),
    dataPath: dataDir
  };
}

module.exports = {
  saveConversation,
  getConversations,
  getConversation,
  deleteConversation,
  clearAllConversations,
  saveSetting,
  getSetting,
  getAllSettings,
  backupData,
  getStorageStats
};
