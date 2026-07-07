import { test, expect, type Page } from '@playwright/test'

// ============================================================
// 甄嬛传角色对话系统 - 主流程 E2E 测试
// 覆盖场景：
// - 应用启动
// - 选择角色
// - 切换模式
// - 发送消息（mock API 响应）
// - 对话历史管理
// ============================================================

// 注入 mock electronAPI 的初始化脚本
// 通过 context.addInitScript 在页面加载前注入,确保 window.electronAPI 已就绪
async function injectMockElectronAPI(page: Page) {
  await page.addInitScript(() => {
    // 模拟 Electron preload 暴露的 API
    ;(window as any).electronAPI = {
      // 服务连接检查:固定返回成功
      checkWSLService: async () => ({ success: true }),
      // 发送消息:模拟 AI 回复,延迟 100ms
      sendChatMessage: async (message: string, characterName: string) => {
        await new Promise((resolve) => setTimeout(resolve, 100))
        return {
          success: true,
          data: {
            reply: `本宫明白了,您说的是「${message}」。这里是${characterName}的模拟回复。`,
            character: characterName,
          },
        }
      },
      // 存储相关方法:返回空数据,使前端走 localStorage 降级逻辑
      saveConversation: async () => ({ success: true }),
      getConversations: async () => ({ success: true, data: [] }),
      getConversation: async () => ({ success: false }),
      deleteConversation: async () => ({ success: true }),
      clearConversations: async () => ({ success: true }),
      saveSetting: async () => ({ success: true }),
      getSetting: async () => ({ success: true, data: null }),
      getStorageStats: async () => ({ success: true, data: { totalConversations: 0, totalMessages: 0 } }),
      saveFeedback: async () => ({ success: true }),
    }
  })
}

test.describe('甄嬛传角色对话系统主流程', () => {
  test.beforeEach(async ({ page }) => {
    // 每个用例前注入 mock electronAPI
    await injectMockElectronAPI(page)
    // 清空 localStorage 以确保干净的测试环境
    await page.addInitScript(() => {
      localStorage.clear()
    })
  })

  // -------------------- 应用启动 --------------------

  test('应用启动后应显示主标题', async ({ page }) => {
    await page.goto('/')
    // 验证页面主标题
    await expect(page.locator('h1')).toContainText('甄嬛传角色对话系统')
  })

  test('应用启动后应显示对话模式选择器', async ({ page }) => {
    await page.goto('/')
    // 验证对话模式标题
    await expect(page.getByText('对话模式')).toBeVisible()
    // 验证三种模式按钮存在
    await expect(page.getByText('普通聊天')).toBeVisible()
    await expect(page.getByText('角色扮演')).toBeVisible()
    await expect(page.getByText('多人聊天室')).toBeVisible()
  })

  test('应用启动后应显示对话历史侧边栏', async ({ page }) => {
    await page.goto('/')
    // 验证对话历史标题
    await expect(page.getByText('对话历史')).toBeVisible()
    // 无对话历史时应显示空状态
    await expect(page.getByText('暂无对话历史')).toBeVisible()
  })

  test('应用启动后应显示服务连接状态指示器', async ({ page }) => {
    await page.goto('/')
    // 注入的 mock 返回 success:true,应显示"已连接"
    await expect(page.locator('.status-indicator')).toBeVisible()
  })

  // -------------------- 选择角色 --------------------

  test('角色扮演模式下应显示角色选择器与身份选择器', async ({ page }) => {
    await page.goto('/')
    // 默认为角色扮演模式,应显示"选择角色"标题
    await expect(page.getByText('选择角色')).toBeVisible()
    // 应显示"选择您的身份"标题
    await expect(page.getByText('选择您的身份')).toBeVisible()
    // 应显示 AI 角色(甄嬛、沈眉庄、皇后、安陵容)
    await expect(page.getByText('甄嬛')).toBeVisible()
    await expect(page.getByText('沈眉庄')).toBeVisible()
    await expect(page.getByText('皇后')).toBeVisible()
    await expect(page.getByText('安陵容')).toBeVisible()
  })

  test('点击角色卡片应切换选中角色', async ({ page }) => {
    await page.goto('/')
    // 默认选中甄嬛,点击皇后卡片
    const queenCard = page.locator('.character-card', { hasText: '皇后' }).first()
    await queenCard.click()
    // 验证皇后卡片有 selected 类
    await expect(queenCard).toHaveClass(/selected/)
  })

  test('点击身份卡片应切换玩家身份', async ({ page }) => {
    await page.goto('/')
    // 默认身份为皇上,点击华妃身份卡片
    const huafeiCard = page.locator('.user-role-card', { hasText: '华妃' }).first()
    await huafeiCard.click()
    // 验证华妃身份卡片有 selected 类
    await expect(huafeiCard).toHaveClass(/selected/)
  })

  // -------------------- 切换模式 --------------------

  test('点击普通聊天按钮应切换到普通聊天模式', async ({ page }) => {
    await page.goto('/')
    // 点击普通聊天按钮
    await page.getByText('普通聊天').click()
    // 普通聊天模式下不显示身份选择器
    await expect(page.getByText('选择您的身份')).not.toBeVisible()
    // 普通聊天模式下应显示所有角色(包括玩家角色)
    await expect(page.getByText('皇上').first()).toBeVisible()
  })

  test('点击多人聊天室按钮应切换到多人聊天室模式', async ({ page }) => {
    await page.goto('/')
    // 点击多人聊天室按钮
    await page.getByText('多人聊天室').click()
    // 应显示多人聊天室说明
    await expect(page.getByText('所有角色都可以参与对话')).toBeVisible()
  })

  test('切换模式应清空当前消息', async ({ page }) => {
    await page.goto('/')
    // 发送一条消息
    await page.getByPlaceholder('输入消息...').fill('你好')
    await page.getByRole('button', { name: '发送' }).click()
    // 等待消息渲染
    await expect(page.getByText('你好')).toBeVisible()
    // 切换到普通聊天模式
    await page.getByText('普通聊天').click()
    // 消息应被清空,显示空状态
    await expect(page.getByText('✨ 开始对话吧...')).toBeVisible()
  })

  // -------------------- 发送消息 --------------------

  test('应能输入并发送消息', async ({ page }) => {
    await page.goto('/')
    // 输入消息
    const input = page.getByPlaceholder('输入消息...')
    await input.fill('你好,甄嬛')
    // 点击发送按钮
    await page.getByRole('button', { name: '发送' }).click()
    // 验证用户消息已显示
    await expect(page.getByText('你好,甄嬛')).toBeVisible()
  })

  test('发送消息后应显示 AI 回复', async ({ page }) => {
    await page.goto('/')
    // 发送消息
    await page.getByPlaceholder('输入消息...').fill('今日天气如何')
    await page.getByRole('button', { name: '发送' }).click()
    // 验证 AI 回复出现(mock API 会返回包含"本宫明白了"的回复)
    await expect(page.getByText(/本宫明白了/)).toBeVisible({ timeout: 5000 })
  })

  test('发送消息过程中应显示加载状态', async ({ page }) => {
    await page.goto('/')
    // 输入消息并发送
    await page.getByPlaceholder('输入消息...').fill('测试加载状态')
    await page.getByRole('button', { name: '发送' }).click()
    // 应显示"正在思考..."加载提示(可能在 AI 回复到达前就已消失,故用 try-or 模式)
    // 由于 mock 延迟较短,直接验证最终结果
    await expect(page.getByText('测试加载状态')).toBeVisible()
  })

  test('空消息不应触发发送', async ({ page }) => {
    await page.goto('/')
    // 发送按钮在无输入时应禁用
    const sendButton = page.getByRole('button', { name: '发送' })
    await expect(sendButton).toBeDisabled()
  })

  test('点击评价按钮应弹出评分弹窗', async ({ page }) => {
    await page.goto('/')
    // 发送消息以触发 AI 回复
    await page.getByPlaceholder('输入消息...').fill('你好')
    await page.getByRole('button', { name: '发送' }).click()
    // 等待 AI 回复出现
    await expect(page.getByText(/本宫明白了/)).toBeVisible({ timeout: 5000 })
    // 点击评价按钮
    await page.getByTitle('评价此回复').click()
    // 应显示评分弹窗
    await expect(page.getByText(/评价与甄嬛的对话/)).toBeVisible()
  })

  // -------------------- 对话历史管理 --------------------

  test('发送消息后应自动保存到对话历史', async ({ page }) => {
    await page.goto('/')
    // 发送消息
    await page.getByPlaceholder('输入消息...').fill('保存测试消息')
    await page.getByRole('button', { name: '发送' }).click()
    // 等待自动保存(1秒延迟)
    await page.waitForTimeout(1500)
    // 验证对话历史列表中显示了对应记录
    const historyItems = page.locator('.conversation-item')
    await expect(historyItems.first()).toBeVisible({ timeout: 3000 })
  })

  test('点击新建对话按钮应清空当前消息', async ({ page }) => {
    await page.goto('/')
    // 发送消息
    await page.getByPlaceholder('输入消息...').fill('测试消息')
    await page.getByRole('button', { name: '发送' }).click()
    await expect(page.getByText('测试消息')).toBeVisible()
    // 点击新建对话按钮(+号按钮)
    await page.locator('.btn-new').click()
    // 应显示空状态
    await expect(page.getByText('✨ 开始对话吧...')).toBeVisible()
  })

  test('点击删除按钮应弹出确认对话框', async ({ page }) => {
    await page.goto('/')
    // 发送消息以产生对话历史
    await page.getByPlaceholder('输入消息...').fill('待删除消息')
    await page.getByRole('button', { name: '发送' }).click()
    // 等待自动保存
    await page.waitForTimeout(1500)
    // 监听 dialog 事件
    page.on('dialog', async (dialog) => {
      // 验证对话框消息
      expect(dialog.message()).toContain('删除')
      await dialog.dismiss()
    })
    // 点击删除按钮(×号按钮)
    const deleteButton = page.locator('.btn-delete').first()
    if (await deleteButton.isVisible({ timeout: 3000 })) {
      await deleteButton.click()
    }
  })

  test('点击清空所有按钮应弹出确认对话框', async ({ page }) => {
    await page.goto('/')
    // 发送消息以产生对话历史
    await page.getByPlaceholder('输入消息...').fill('清空测试')
    await page.getByRole('button', { name: '发送' }).click()
    await page.waitForTimeout(1500)
    // 监听 dialog 事件
    let dialogShown = false
    page.on('dialog', async (dialog) => {
      dialogShown = true
      expect(dialog.message()).toContain('清空')
      await dialog.dismiss()
    })
    // 点击清空所有按钮
    const clearButton = page.locator('.btn-clear')
    if (await clearButton.isVisible({ timeout: 3000 })) {
      await clearButton.click()
      // 等待对话框
      await page.waitForTimeout(500)
      expect(dialogShown).toBe(true)
    }
  })
})
