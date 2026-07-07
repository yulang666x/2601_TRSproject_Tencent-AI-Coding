import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest'
import storage from '../../services/storage'
import type { Conversation } from '../../types'

// ============================================================
// StorageService 存储服务单元测试
// 覆盖场景：保存对话、获取对话、删除对话、localStorage 降级
// 注：业务代码通过 window.electronAPI 是否存在判断走 Electron 通道
//     还是降级到 localStorage。本测试覆盖两种路径。
// ============================================================

// 构造测试用对话数据
const createTestConversation = (id: string, title: string = '测试对话'): Conversation => ({
  id,
  title,
  mode: 'roleplay',
  userRoleId: 'huangshang',
  messages: [
    {
      id: 'm1',
      role: 'user',
      content: '你好',
      senderId: 'huangshang',
      senderName: '皇上',
      timestamp: 1700000000000,
    },
    {
      id: 'm2',
      role: 'assistant',
      content: '本宫参见皇上',
      senderId: 'zhenhuan',
      senderName: '甄嬛',
      timestamp: 1700000000001,
    },
  ],
  createdAt: 1700000000000,
  updatedAt: 1700000000001,
})

describe('StorageService 存储服务', () => {
  beforeEach(() => {
    // 每个用例前清空 localStorage
    localStorage.clear()
    // 重置 window.electronAPI 为 undefined(默认走 localStorage 降级)
    Object.defineProperty(window, 'electronAPI', {
      writable: true,
      configurable: true,
      value: undefined,
    })
  })

  afterEach(() => {
    // 用例后清理 localStorage
    localStorage.clear()
  })

  // -------------------- 保存对话 --------------------

  it('Electron API 不可用时应降级到 localStorage 保存对话', async () => {
    // window.electronAPI 为 undefined,应走 localStorage 路径
    const conversation = createTestConversation('conv-1')
    const result = await storage.saveConversation(conversation)
    // 验证返回成功
    expect(result.success).toBe(true)
    // 验证 localStorage 中已写入
    const stored = JSON.parse(localStorage.getItem('conversations') || '[]')
    expect(stored.length).toBe(1)
    expect(stored[0].id).toBe('conv-1')
    expect(stored[0].title).toBe('测试对话')
  })

  it('保存已存在的对话应更新而非新增', async () => {
    // 先保存一次
    const original = createTestConversation('conv-1', '原始标题')
    await storage.saveConversation(original)
    // 再次保存相同 ID 的对话(更新标题与消息)
    const updated = createTestConversation('conv-1', '更新标题')
    await storage.saveConversation(updated)
    // 验证 localStorage 中只有一条
    const stored = JSON.parse(localStorage.getItem('conversations') || '[]')
    expect(stored.length).toBe(1)
    // 验证标题已被更新
    expect(stored[0].title).toBe('更新标题')
  })

  it('保存多条对话应按 updatedAt 降序排列', async () => {
    // 保存第一条
    await storage.saveConversation(createTestConversation('conv-1'))
    // 等待以确保时间戳不同
    const later = createTestConversation('conv-2')
    later.createdAt = 1800000000000
    later.updatedAt = 1800000000001
    await storage.saveConversation(later)
    // 验证 localStorage 中按 updatedAt 降序排列
    const stored = JSON.parse(localStorage.getItem('conversations') || '[]')
    expect(stored.length).toBe(2)
    // 较新的(conv-2)应在前
    expect(stored[0].id).toBe('conv-2')
    expect(stored[1].id).toBe('conv-1')
  })

  it('Electron API 可用时应调用 electronAPI.saveConversation', async () => {
    // mock electronAPI
    const mockSaveConversation = vi.fn().mockResolvedValue({ success: true })
    Object.defineProperty(window, 'electronAPI', {
      writable: true,
      configurable: true,
      value: { saveConversation: mockSaveConversation },
    })
    const conversation = createTestConversation('conv-1')
    await storage.saveConversation(conversation)
    // 验证 electronAPI.saveConversation 被调用
    expect(mockSaveConversation).toHaveBeenCalledTimes(1)
    expect(mockSaveConversation).toHaveBeenCalledWith(conversation)
    // 验证 localStorage 未被写入(Electron 路径下不写 localStorage)
    expect(localStorage.getItem('conversations')).toBeNull()
  })

  // -------------------- 获取对话 --------------------

  it('Electron API 不可用时应从 localStorage 获取所有对话', async () => {
    // 预置两条对话到 localStorage
    const conversations = [
      createTestConversation('conv-1'),
      createTestConversation('conv-2'),
    ]
    localStorage.setItem('conversations', JSON.stringify(conversations))
    // 调用 getConversations
    const result = await storage.getConversations()
    expect(result.length).toBe(2)
    expect(result[0].id).toBe('conv-1')
    expect(result[1].id).toBe('conv-2')
  })

  it('localStorage 中无对话数据时应返回空数组', async () => {
    // 未写入任何数据
    const result = await storage.getConversations()
    expect(result).toEqual([])
  })

  it('localStorage 数据损坏时应返回空数组', async () => {
    // 写入非法 JSON 字符串
    localStorage.setItem('conversations', '{invalid json')
    // 应返回空数组而非抛出异常
    const result = await storage.getConversations()
    expect(result).toEqual([])
  })

  it('应能根据 ID 获取单个对话', async () => {
    // 预置对话数据
    const conversations = [
      createTestConversation('conv-1', '对话一'),
      createTestConversation('conv-2', '对话二'),
    ]
    localStorage.setItem('conversations', JSON.stringify(conversations))
    // 获取指定 ID 的对话
    const result = await storage.getConversation('conv-2')
    expect(result).not.toBeNull()
    expect(result?.id).toBe('conv-2')
    expect(result?.title).toBe('对话二')
  })

  it('获取不存在的对话 ID 应返回 null', async () => {
    const result = await storage.getConversation('not-exist-id')
    expect(result).toBeNull()
  })

  // -------------------- 删除对话 --------------------

  it('应根据 ID 删除对话', async () => {
    // 预置两条对话
    const conversations = [
      createTestConversation('conv-1'),
      createTestConversation('conv-2'),
    ]
    localStorage.setItem('conversations', JSON.stringify(conversations))
    // 删除 conv-1
    const result = await storage.deleteConversation('conv-1')
    expect(result.success).toBe(true)
    // 验证 localStorage 中只剩 conv-2
    const stored = JSON.parse(localStorage.getItem('conversations') || '[]')
    expect(stored.length).toBe(1)
    expect(stored[0].id).toBe('conv-2')
  })

  it('删除不存在的对话 ID 应仍返回成功', async () => {
    // 删除不存在的对话,业务上视为幂等成功
    const result = await storage.deleteConversation('not-exist-id')
    expect(result.success).toBe(true)
  })

  it('清空所有对话应清空 localStorage', async () => {
    // 预置对话数据
    localStorage.setItem('conversations', JSON.stringify([createTestConversation('conv-1')]))
    // 调用 clearConversations
    const result = await storage.clearConversations()
    expect(result.success).toBe(true)
    // 验证 localStorage 中的 conversations 键已被移除
    expect(localStorage.getItem('conversations')).toBeNull()
  })

  // -------------------- 设置读写 --------------------

  it('应能保存与读取设置(降级 localStorage)', async () => {
    await storage.saveSetting('theme', 'dark')
    const value = await storage.getSetting('theme')
    expect(value).toBe('dark')
  })

  it('读取不存在的设置应返回默认值', async () => {
    const value = await storage.getSetting('non-existent-key', 'default-value')
    expect(value).toBe('default-value')
  })

  // -------------------- 存储统计 --------------------

  it('应正确返回存储统计(降级 localStorage)', async () => {
    // 预置两条对话,各包含 2 条消息
    const conversations = [
      createTestConversation('conv-1'),
      createTestConversation('conv-2'),
    ]
    localStorage.setItem('conversations', JSON.stringify(conversations))
    // 调用 getStorageStats
    const stats = await storage.getStorageStats()
    // 验证对话数与消息数
    expect(stats.totalConversations).toBe(2)
    expect(stats.totalMessages).toBe(4) // 2 对话 * 2 消息
  })

  it('空存储应返回零统计', async () => {
    const stats = await storage.getStorageStats()
    expect(stats.totalConversations).toBe(0)
    expect(stats.totalMessages).toBe(0)
  })

  // -------------------- Electron 路径分支 --------------------

  it('Electron API 可用时应通过 electronAPI.getConversations 获取对话', async () => {
    const mockGetConversations = vi.fn().mockResolvedValue({
      success: true,
      data: [createTestConversation('conv-1')],
    })
    Object.defineProperty(window, 'electronAPI', {
      writable: true,
      configurable: true,
      value: { getConversations: mockGetConversations },
    })
    const result = await storage.getConversations()
    expect(mockGetConversations).toHaveBeenCalled()
    expect(result.length).toBe(1)
    expect(result[0].id).toBe('conv-1')
  })

  it('Electron API 返回失败时应返回空数组', async () => {
    const mockGetConversations = vi.fn().mockResolvedValue({
      success: false,
      error: '读取失败',
    })
    Object.defineProperty(window, 'electronAPI', {
      writable: true,
      configurable: true,
      value: { getConversations: mockGetConversations },
    })
    const result = await storage.getConversations()
    expect(result).toEqual([])
  })

  it('Electron API 可用时应通过 electronAPI.deleteConversation 删除对话', async () => {
    const mockDelete = vi.fn().mockResolvedValue({ success: true })
    Object.defineProperty(window, 'electronAPI', {
      writable: true,
      configurable: true,
      value: { deleteConversation: mockDelete },
    })
    await storage.deleteConversation('conv-1')
    expect(mockDelete).toHaveBeenCalledWith('conv-1')
  })
})
