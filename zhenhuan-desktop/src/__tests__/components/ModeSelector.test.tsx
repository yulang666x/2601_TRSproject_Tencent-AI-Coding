import { describe, it, expect, vi, beforeEach } from 'vitest'
import { render, screen, fireEvent } from '@testing-library/react'
import ModeSelector from '../../components/ModeSelector'

// ============================================================
// ModeSelector 模式选择器单元测试
// 覆盖场景：三种模式渲染、模式切换
// ============================================================

describe('ModeSelector 模式选择器', () => {
  const mockOnSelectMode = vi.fn()

  beforeEach(() => {
    mockOnSelectMode.mockClear()
  })

  // -------------------- 三种模式渲染 --------------------

  it('应渲染标题"对话模式"', () => {
    render(
      <ModeSelector currentMode="chat" onSelectMode={mockOnSelectMode} />
    )
    expect(screen.getByText('对话模式')).toBeInTheDocument()
  })

  it('应渲染三种对话模式按钮:普通聊天、角色扮演、多人聊天室', () => {
    render(
      <ModeSelector currentMode="chat" onSelectMode={mockOnSelectMode} />
    )
    // 验证三种模式按钮都存在
    expect(screen.getByText('普通聊天')).toBeInTheDocument()
    expect(screen.getByText('角色扮演')).toBeInTheDocument()
    expect(screen.getByText('多人聊天室')).toBeInTheDocument()
  })

  it('应渲染三种模式对应的图标', () => {
    render(
      <ModeSelector currentMode="chat" onSelectMode={mockOnSelectMode} />
    )
    // 验证三个图标元素存在(通过 mode-icon 类查找)
    const icons = document.querySelectorAll('.mode-icon')
    expect(icons.length).toBe(3)
    // 验证每个图标内容(普通聊天💬、角色扮演🎭、多人聊天室🏛)
    expect(icons[0].textContent).toBe('💬')
    expect(icons[1].textContent).toBe('🎭')
    expect(icons[2].textContent).toBe('🏛')
  })

  // -------------------- 模式切换 --------------------

  it('应正确高亮当前选中的模式按钮', () => {
    const { container } = render(
      <ModeSelector currentMode="roleplay" onSelectMode={mockOnSelectMode} />
    )
    // 获取所有模式按钮
    const buttons = container.querySelectorAll('.mode-button')
    expect(buttons.length).toBe(3)
    // 只有角色扮演(第二个)按钮应有 active 类
    expect(buttons[0].classList.contains('active')).toBe(false)
    expect(buttons[1].classList.contains('active')).toBe(true)
    expect(buttons[2].classList.contains('active')).toBe(false)
  })

  it('点击模式按钮应调用 onSelectMode 并传递正确的模式 ID', () => {
    render(
      <ModeSelector currentMode="chat" onSelectMode={mockOnSelectMode} />
    )
    // 点击角色扮演
    fireEvent.click(screen.getByText('角色扮演'))
    expect(mockOnSelectMode).toHaveBeenCalledWith('roleplay')
    // 点击多人聊天室
    fireEvent.click(screen.getByText('多人聊天室'))
    expect(mockOnSelectMode).toHaveBeenCalledWith('chatroom')
    // 点击普通聊天
    fireEvent.click(screen.getByText('普通聊天'))
    expect(mockOnSelectMode).toHaveBeenCalledWith('chat')
    // 共调用三次
    expect(mockOnSelectMode).toHaveBeenCalledTimes(3)
  })

  it('普通聊天为当前模式时应高亮普通聊天按钮', () => {
    const { container } = render(
      <ModeSelector currentMode="chat" onSelectMode={mockOnSelectMode} />
    )
    const buttons = container.querySelectorAll('.mode-button')
    // 只有普通聊天(第一个)按钮应有 active 类
    expect(buttons[0].classList.contains('active')).toBe(true)
    expect(buttons[1].classList.contains('active')).toBe(false)
    expect(buttons[2].classList.contains('active')).toBe(false)
  })

  it('多人聊天室为当前模式时应高亮多人聊天室按钮', () => {
    const { container } = render(
      <ModeSelector currentMode="chatroom" onSelectMode={mockOnSelectMode} />
    )
    const buttons = container.querySelectorAll('.mode-button')
    // 只有多人聊天室(第三个)按钮应有 active 类
    expect(buttons[0].classList.contains('active')).toBe(false)
    expect(buttons[1].classList.contains('active')).toBe(false)
    expect(buttons[2].classList.contains('active')).toBe(true)
  })

  it('点击已选中的模式按钮仍应触发回调', () => {
    // 验证重复点击当前模式仍会调用回调(具体业务由父组件决定是否处理)
    render(
      <ModeSelector currentMode="chat" onSelectMode={mockOnSelectMode} />
    )
    fireEvent.click(screen.getByText('普通聊天'))
    expect(mockOnSelectMode).toHaveBeenCalledWith('chat')
    expect(mockOnSelectMode).toHaveBeenCalledTimes(1)
  })

  it('应渲染所有模式按钮,且每个按钮包含图标与名称', () => {
    const { container } = render(
      <ModeSelector currentMode="chat" onSelectMode={mockOnSelectMode} />
    )
    const buttons = container.querySelectorAll('.mode-button')
    expect(buttons.length).toBe(3)
    // 验证每个按钮内都包含图标与名称 span
    buttons.forEach((btn) => {
      expect(btn.querySelector('.mode-icon')).toBeInTheDocument()
      expect(btn.querySelector('.mode-name')).toBeInTheDocument()
    })
  })
})
