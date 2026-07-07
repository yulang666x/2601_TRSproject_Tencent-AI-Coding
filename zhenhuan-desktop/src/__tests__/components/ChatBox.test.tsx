import { describe, it, expect, vi, beforeEach } from 'vitest'
import { render, screen, fireEvent } from '@testing-library/react'
import ChatBox from '../../components/ChatBox'
import type { Message, MessageRating } from '../../types'

// ============================================================
// ChatBox 组件单元测试
// 覆盖场景：消息渲染、发送消息、加载状态、评分按钮显示
// ============================================================

describe('ChatBox 组件', () => {
  // 模拟 onSendMessage 与 onRateMessage 回调
  const mockOnSendMessage = vi.fn()
  const mockOnRateMessage = vi.fn()

  beforeEach(() => {
    // 每个用例前重置 mock 调用记录
    mockOnSendMessage.mockClear()
    mockOnRateMessage.mockClear()
  })

  // 构造一条用户消息（用于渲染测试）
  const createUserMessage = (id: string, content: string): Message => ({
    id,
    role: 'user',
    content,
    senderId: 'huangshang',
    senderName: '皇上',
    timestamp: 1700000000000,
  })

  // 构造一条 AI 消息（用于渲染与评分测试）
  const createAssistantMessage = (id: string, content: string): Message => ({
    id,
    role: 'assistant',
    content,
    senderId: 'zhenhuan',
    senderName: '甄嬛',
    timestamp: 1700000000001,
  })

  // -------------------- 消息渲染 --------------------

  it('应渲染空状态提示当消息列表为空', () => {
    // 当 messages 为空数组时，应显示空状态文案
    render(
      <ChatBox
        messages={[]}
        isLoading={false}
        onSendMessage={mockOnSendMessage}
      />
    )
    // 验证空状态文案存在
    expect(screen.getByText('✨ 开始对话吧...')).toBeInTheDocument()
  })

  it('应正确渲染消息列表中的每条消息', () => {
    // 渲染用户消息与 AI 消息各一条
    const messages: Message[] = [
      createUserMessage('m1', '今日天气如何?'),
      createAssistantMessage('m2', '本宫近来安好,谢皇上惦记'),
    ]
    render(
      <ChatBox
        messages={messages}
        isLoading={false}
        onSendMessage={mockOnSendMessage}
      />
    )
    // 验证用户消息内容存在
    expect(screen.getByText('今日天气如何?')).toBeInTheDocument()
    // 验证 AI 消息内容存在
    expect(screen.getByText('本宫近来安好,谢皇上惦记')).toBeInTheDocument()
    // 验证发送者名称存在
    expect(screen.getByText('皇上')).toBeInTheDocument()
    expect(screen.getByText('甄嬛')).toBeInTheDocument()
  })

  it('应按消息发送者名称渲染对应字段', () => {
    // 验证 senderName 字段被正确渲染
    const messages: Message[] = [
      createAssistantMessage('m1', '嫔妾参见皇上'),
    ]
    render(
      <ChatBox
        messages={messages}
        isLoading={false}
        onSendMessage={mockOnSendMessage}
      />
    )
    // 应通过 senderName 渲染发送者
    expect(screen.getByText('甄嬛')).toBeInTheDocument()
  })

  // -------------------- 发送消息 --------------------

  it('应在输入文本并提交时调用 onSendMessage', () => {
    render(
      <ChatBox
        messages={[]}
        isLoading={false}
        onSendMessage={mockOnSendMessage}
      />
    )
    // 获取输入框并输入内容
    const input = screen.getByPlaceholderText('输入消息...') as HTMLInputElement
    fireEvent.change(input, { target: { value: '今日可好?' } })
    // 触发表单提交
    const form = screen.getByRole('button', { name: '发送' }).closest('form')!
    fireEvent.submit(form)
    // 验证回调被调用,且消息为去除首尾空白后的内容
    expect(mockOnSendMessage).toHaveBeenCalledTimes(1)
    expect(mockOnSendMessage).toHaveBeenCalledWith('今日可好?')
  })

  it('输入空白内容时不应触发发送', () => {
    render(
      <ChatBox
        messages={[]}
        isLoading={false}
        onSendMessage={mockOnSendMessage}
      />
    )
    // 输入仅空格
    const input = screen.getByPlaceholderText('输入消息...') as HTMLInputElement
    fireEvent.change(input, { target: { value: '   ' } })
    // 提交按钮应处于禁用状态
    const submitButton = screen.getByRole('button', { name: '发送' })
    expect(submitButton).toBeDisabled()
  })

  it('发送消息后应清空输入框', () => {
    render(
      <ChatBox
        messages={[]}
        isLoading={false}
        onSendMessage={mockOnSendMessage}
      />
    )
    const input = screen.getByPlaceholderText('输入消息...') as HTMLInputElement
    fireEvent.change(input, { target: { value: '今日可好?' } })
    const form = screen.getByRole('button', { name: '发送' }).closest('form')!
    fireEvent.submit(form)
    // 验证输入框已清空
    expect(input.value).toBe('')
  })

  // -------------------- 加载状态 --------------------

  it('加载中应显示"正在思考..."状态且禁用发送按钮', () => {
    render(
      <ChatBox
        messages={[]}
        isLoading={true}
        onSendMessage={mockOnSendMessage}
      />
    )
    // 加载提示文本
    expect(screen.getByText('正在思考...')).toBeInTheDocument()
    // 按钮文本变为"发送中..."
    const button = screen.getByRole('button', { name: '发送中...' })
    expect(button).toBeDisabled()
    // 输入框被禁用
    const input = screen.getByPlaceholderText('输入消息...') as HTMLInputElement
    expect(input).toBeDisabled()
  })

  it('加载中时提交表单不应调用 onSendMessage', () => {
    render(
      <ChatBox
        messages={[]}
        isLoading={true}
        onSendMessage={mockOnSendMessage}
      />
    )
    // 直接通过 form submit 事件触发(模拟极端情况)
    const form = screen.getByRole('button', { name: '发送中...' }).closest('form')!
    fireEvent.submit(form)
    // 由于 isLoading 守卫,回调不应被调用
    expect(mockOnSendMessage).not.toHaveBeenCalled()
  })

  // -------------------- 评分按钮显示 --------------------

  it('未评分的 AI 消息应显示"评价"按钮', () => {
    const messages: Message[] = [
      createAssistantMessage('m1', '本宫近来安好,谢皇上惦记。'),
    ]
    render(
      <ChatBox
        messages={messages}
        isLoading={false}
        onSendMessage={mockOnSendMessage}
        onRateMessage={mockOnRateMessage}
      />
    )
    // 验证评价按钮存在
    expect(screen.getByTitle('评价此回复')).toBeInTheDocument()
    expect(screen.getByText('⭐ 评价')).toBeInTheDocument()
  })

  it('用户消息不应显示评价按钮', () => {
    const messages: Message[] = [
      createUserMessage('m1', '今日天气如何?'),
    ]
    render(
      <ChatBox
        messages={messages}
        isLoading={false}
        onSendMessage={mockOnSendMessage}
        onRateMessage={mockOnRateMessage}
      />
    )
    // 用户消息不应显示评价按钮
    expect(screen.queryByTitle('评价此回复')).not.toBeInTheDocument()
  })

  it('已评分的 AI 消息应显示评分徽章而非评价按钮', () => {
    // 构造一条已评分的 AI 消息
    const rating: MessageRating = {
      messageId: 'm1',
      consistencyScore: 5,
      accuracyScore: 4,
      naturalnessScore: 5,
      emotionScore: 4,
      overallScore: 5,
      timestamp: 1700000000002,
    }
    const messages: Message[] = [
      { ...createAssistantMessage('m1', '本宫近来安好,谢皇上惦记。'), rating },
    ]
    render(
      <ChatBox
        messages={messages}
        isLoading={false}
        onSendMessage={mockOnSendMessage}
        onRateMessage={mockOnRateMessage}
      />
    )
    // 已评分消息应显示评分徽章
    expect(screen.getByText('已评分: 5★')).toBeInTheDocument()
    // 不应再显示评价按钮
    expect(screen.queryByTitle('评价此回复')).not.toBeInTheDocument()
  })

  it('点击评价按钮应弹出评分弹窗', () => {
    const messages: Message[] = [
      createAssistantMessage('m1', '本宫近来安好,谢皇上惦记。'),
    ]
    render(
      <ChatBox
        messages={messages}
        isLoading={false}
        onSendMessage={mockOnSendMessage}
        onRateMessage={mockOnRateMessage}
      />
    )
    // 点击评价按钮
    fireEvent.click(screen.getByTitle('评价此回复'))
    // 应显示评分弹窗标题(含角色名称)
    expect(screen.getByText(/评价与甄嬛的对话/)).toBeInTheDocument()
  })

  it('未传入 onRateMessage 时仍可正常渲染', () => {
    // 验证 onRateMessage 为可选属性,缺省时组件不报错
    const messages: Message[] = [
      createAssistantMessage('m1', '本宫近来安好,谢皇上惦记。'),
    ]
    render(
      <ChatBox
        messages={messages}
        isLoading={false}
        onSendMessage={mockOnSendMessage}
      />
    )
    // 评价按钮仍应渲染(不依赖 onRateMessage 是否传入)
    expect(screen.getByTitle('评价此回复')).toBeInTheDocument()
  })
})
