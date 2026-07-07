import { describe, it, expect } from 'vitest'
import {
  characters,
  getPlayableCharacters,
  getAICharacters,
  getCharacterById,
  getCharacterIdByName,
} from '../../config/characters'

// ============================================================
// 角色配置模块单元测试
// 覆盖场景：角色列表完整性、获取角色方法、角色属性完整性
// ============================================================

describe('角色配置模块 characters', () => {
  // -------------------- 角色列表完整性 --------------------

  it('应返回非空的角色列表', () => {
    // 角色列表应存在且非空
    expect(Array.isArray(characters)).toBe(true)
    expect(characters.length).toBeGreaterThan(0)
  })

  it('应包含所有预期的角色 ID', () => {
    // 期望的玩家角色 ID
    const expectedPlayableIds = ['huangshang', 'huafei', 'suqin']
    // 期望的 AI 角色 ID
    const expectedAIIds = ['zhenhuan', 'meizhuang', 'niangniang', 'anling']
    const allExpectedIds = [...expectedPlayableIds, ...expectedAIIds]

    const actualIds = characters.map((c) => c.id)
    allExpectedIds.forEach((id) => {
      expect(actualIds).toContain(id)
    })
  })

  it('角色 ID 应唯一,不应有重复', () => {
    const ids = characters.map((c) => c.id)
    const uniqueIds = new Set(ids)
    expect(uniqueIds.size).toBe(ids.length)
  })

  // -------------------- 获取角色方法 --------------------

  it('getPlayableCharacters 应返回所有 isPlayable 为 true 的角色', () => {
    const playable = getPlayableCharacters()
    // 验证返回的角色均为可玩
    playable.forEach((c) => {
      expect(c.isPlayable).toBe(true)
    })
    // 验证数量符合预期(皇上、华妃、苏培盛)
    expect(playable.length).toBe(3)
  })

  it('getAICharacters 应返回所有 isPlayable 为 false 的角色', () => {
    const aiChars = getAICharacters()
    // 验证返回的角色均为不可玩(AI 角色)
    aiChars.forEach((c) => {
      expect(c.isPlayable).toBe(false)
    })
    // 验证数量符合预期(甄嬛、沈眉庄、皇后、安陵容)
    expect(aiChars.length).toBe(4)
  })

  it('getCharacterById 应根据 ID 返回对应角色', () => {
    // 验证每个角色的查找
    const zhenhuan = getCharacterById('zhenhuan')
    expect(zhenhuan).toBeDefined()
    expect(zhenhuan?.name).toBe('甄嬛')
    expect(zhenhuan?.avatar).toBe('👸')

    const huangshang = getCharacterById('huangshang')
    expect(huangshang).toBeDefined()
    expect(huangshang?.name).toBe('皇上')
  })

  it('getCharacterById 查找不存在的 ID 应返回 undefined', () => {
    const result = getCharacterById('non-existent-id')
    expect(result).toBeUndefined()
  })

  it('getCharacterIdByName 应根据名称返回对应角色 ID', () => {
    // 验证名称到 ID 的映射
    expect(getCharacterIdByName('甄嬛')).toBe('zhenhuan')
    expect(getCharacterIdByName('华妃')).toBe('huafei')
    expect(getCharacterIdByName('皇上')).toBe('huangshang')
    expect(getCharacterIdByName('皇后')).toBe('niangniang')
  })

  it('getCharacterIdByName 查找不存在的名称应返回默认值 zhenhuan', () => {
    // 业务约定:未匹配时返回 zhenhuan
    expect(getCharacterIdByName('不存在的名称')).toBe('zhenhuan')
  })

  it('玩家角色与 AI 角色列表的合集应等于完整角色列表', () => {
    const playable = getPlayableCharacters()
    const aiChars = getAICharacters()
    // 两者合集长度应等于总角色数
    expect(playable.length + aiChars.length).toBe(characters.length)
  })

  // -------------------- 角色属性完整性 --------------------

  it('每个角色应包含完整的必填字段:id、name、avatar、description、personality、color', () => {
    characters.forEach((c) => {
      // 验证必填字段都存在
      expect(c.id).toBeTruthy()
      expect(typeof c.id).toBe('string')

      expect(c.name).toBeTruthy()
      expect(typeof c.name).toBe('string')

      expect(c.avatar).toBeTruthy()
      expect(typeof c.avatar).toBe('string')

      expect(c.description).toBeTruthy()
      expect(typeof c.description).toBe('string')

      expect(c.color).toBeTruthy()
      expect(typeof c.color).toBe('string')
      // color 应是合法的 CSS 颜色格式(以 # 开头的十六进制)
      expect(c.color.startsWith('#')).toBe(true)
    })
  })

  it('每个角色的 personality 应是非空字符串数组', () => {
    characters.forEach((c) => {
      expect(Array.isArray(c.personality)).toBe(true)
      expect(c.personality.length).toBeGreaterThan(0)
      // 每个性格标签应为非空字符串
      c.personality.forEach((trait) => {
        expect(typeof trait).toBe('string')
        expect(trait.length).toBeGreaterThan(0)
      })
    })
  })

  it('每个角色的 isPlayable 字段应为布尔值', () => {
    characters.forEach((c) => {
      expect(typeof c.isPlayable).toBe('boolean')
    })
  })

  it('甄嬛角色应符合预期设定', () => {
    const zhenhuan = getCharacterById('zhenhuan')
    expect(zhenhuan).toBeDefined()
    expect(zhenhuan?.name).toBe('甄嬛')
    expect(zhenhuan?.avatar).toBe('👸')
    expect(zhenhuan?.personality).toContain('聪慧')
    expect(zhenhuan?.personality).toContain('隐忍')
    expect(zhenhuan?.personality).toContain('善良')
    expect(zhenhuan?.isPlayable).toBe(false) // 甄嬛为 AI 角色
  })

  it('皇上角色应符合预期设定', () => {
    const huangshang = getCharacterById('huangshang')
    expect(huangshang).toBeDefined()
    expect(huangshang?.name).toBe('皇上')
    expect(huangshang?.avatar).toBe('👑')
    expect(huangshang?.personality).toContain('威严')
    expect(huangshang?.isPlayable).toBe(true) // 皇上为玩家角色
  })

  it('华妃角色应符合预期设定', () => {
    const huafei = getCharacterById('huafei')
    expect(huafei).toBeDefined()
    expect(huafei?.name).toBe('华妃')
    expect(huafei?.avatar).toBe('💄')
    expect(huafei?.personality).toContain('骄横')
    expect(huafei?.isPlayable).toBe(true) // 华妃为玩家角色
  })
})
