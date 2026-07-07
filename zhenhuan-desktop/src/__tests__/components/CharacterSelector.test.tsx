import { describe, it, expect, vi, beforeEach } from 'vitest'
import { render, screen, fireEvent } from '@testing-library/react'
import CharacterSelector from '../../components/CharacterSelector'

// ============================================================
// CharacterSelector 角色选择器单元测试
// 覆盖场景：角色列表渲染、角色选择、选中状态
// ============================================================

// 构造用于测试的角色数据
const mockCharacters = [
  {
    id: 'zhenhuan',
    name: '甄嬛',
    avatar: '👸',
    description: '深得康熙帝宠爱的妃子,聪慧优雅',
    personality: ['聪慧', '隐忍', '善良'],
    color: '#FFB6C1',
  },
  {
    id: 'huafei',
    name: '华妃',
    avatar: '💄',
    description: '骄横任性,直率强势的宠妃',
    personality: ['骄横', '任性', '强势'],
    color: '#FF4500',
  },
  {
    id: 'niangniang',
    name: '皇后',
    avatar: '👘',
    description: '端庄威严,深藏不露的中宫之主',
    personality: ['端庄', '威严', '深沉'],
    color: '#8B4513',
  },
]

describe('CharacterSelector 角色选择器', () => {
  const mockOnSelectCharacter = vi.fn()

  beforeEach(() => {
    mockOnSelectCharacter.mockClear()
  })

  // -------------------- 角色列表渲染 --------------------

  it('应渲染标题"选择角色"', () => {
    render(
      <CharacterSelector
        characters={mockCharacters}
        selectedCharacter=""
        onSelectCharacter={mockOnSelectCharacter}
      />
    )
    expect(screen.getByText('选择角色')).toBeInTheDocument()
  })

  it('应渲染所有角色卡片', () => {
    render(
      <CharacterSelector
        characters={mockCharacters}
        selectedCharacter=""
        onSelectCharacter={mockOnSelectCharacter}
      />
    )
    // 验证每个角色名都渲染出来
    expect(screen.getByText('甄嬛')).toBeInTheDocument()
    expect(screen.getByText('华妃')).toBeInTheDocument()
    expect(screen.getByText('皇后')).toBeInTheDocument()
  })

  it('应渲染角色的头像、描述与性格标签', () => {
    render(
      <CharacterSelector
        characters={mockCharacters}
        selectedCharacter=""
        onSelectCharacter={mockOnSelectCharacter}
      />
    )
    // 验证头像渲染(通过文本查找 emoji)
    expect(screen.getByText('👸')).toBeInTheDocument()
    // 验证描述渲染
    expect(screen.getByText('深得康熙帝宠爱的妃子,聪慧优雅')).toBeInTheDocument()
    // 验证性格标签渲染
    expect(screen.getByText('聪慧')).toBeInTheDocument()
    expect(screen.getByText('骄横')).toBeInTheDocument()
    expect(screen.getByText('端庄')).toBeInTheDocument()
  })

  it('角色列表为空时不应崩溃', () => {
    // 空列表场景:组件应正常渲染而不抛出错误
    const { container } = render(
      <CharacterSelector
        characters={[]}
        selectedCharacter=""
        onSelectCharacter={mockOnSelectCharacter}
      />
    )
    // 应仍渲染标题
    expect(screen.getByText('选择角色')).toBeInTheDocument()
    // 角色卡片容器存在但内部为空
    expect(container.querySelector('.character-grid')).toBeInTheDocument()
  })

  // -------------------- 角色选择 --------------------

  it('点击角色卡片应调用 onSelectCharacter 并传递角色 ID', () => {
    render(
      <CharacterSelector
        characters={mockCharacters}
        selectedCharacter=""
        onSelectCharacter={mockOnSelectCharacter}
      />
    )
    // 点击华妃卡片
    fireEvent.click(screen.getByText('华妃'))
    // 验证回调被调用,且参数为华妃的 ID
    expect(mockOnSelectCharacter).toHaveBeenCalledTimes(1)
    expect(mockOnSelectCharacter).toHaveBeenCalledWith('huafei')
  })

  it('点击不同角色卡片应传递对应的角色 ID', () => {
    render(
      <CharacterSelector
        characters={mockCharacters}
        selectedCharacter=""
        onSelectCharacter={mockOnSelectCharacter}
      />
    )
    // 依次点击甄嬛、皇后
    fireEvent.click(screen.getByText('甄嬛'))
    fireEvent.click(screen.getByText('皇后'))
    // 验证两次调用的参数
    expect(mockOnSelectCharacter).toHaveBeenNthCalledWith(1, 'zhenhuan')
    expect(mockOnSelectCharacter).toHaveBeenNthCalledWith(2, 'niangniang')
    expect(mockOnSelectCharacter).toHaveBeenCalledTimes(2)
  })

  // -------------------- 选中状态 --------------------

  it('选中的角色卡片应包含 selected 样式类', () => {
    const { container } = render(
      <CharacterSelector
        characters={mockCharacters}
        selectedCharacter="huafei"
        onSelectCharacter={mockOnSelectCharacter}
      />
    )
    // 获取所有角色卡片
    const cards = container.querySelectorAll('.character-card')
    expect(cards.length).toBe(3)
    // 只有华妃卡片应带有 selected 类
    expect(cards[0].classList.contains('selected')).toBe(false)
    expect(cards[1].classList.contains('selected')).toBe(true)
    expect(cards[2].classList.contains('selected')).toBe(false)
  })

  it('无选中角色时所有卡片都不应包含 selected 样式类', () => {
    const { container } = render(
      <CharacterSelector
        characters={mockCharacters}
        selectedCharacter=""
        onSelectCharacter={mockOnSelectCharacter}
      />
    )
    const cards = container.querySelectorAll('.character-card')
    cards.forEach((card) => {
      expect(card.classList.contains('selected')).toBe(false)
    })
  })

  it('已选中角色再次点击应仍触发选择回调', () => {
    // 验证点击已选中角色仍可触发回调(切换角色或保持选中等业务逻辑由父组件处理)
    render(
      <CharacterSelector
        characters={mockCharacters}
        selectedCharacter="zhenhuan"
        onSelectCharacter={mockOnSelectCharacter}
      />
    )
    fireEvent.click(screen.getByText('甄嬛'))
    expect(mockOnSelectCharacter).toHaveBeenCalledWith('zhenhuan')
    expect(mockOnSelectCharacter).toHaveBeenCalledTimes(1)
  })

  it('角色卡片应渲染性格标签列表', () => {
    const { container } = render(
      <CharacterSelector
        characters={mockCharacters}
        selectedCharacter=""
        onSelectCharacter={mockOnSelectCharacter}
      />
    )
    // 验证性格标签数量与数据一致(3 角色 * 3 标签 = 9)
    const personalityTags = container.querySelectorAll('.personality-tag')
    expect(personalityTags.length).toBe(9)
  })
})
