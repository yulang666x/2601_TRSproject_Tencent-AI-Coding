import { defineConfig, devices } from '@playwright/test'

// Playwright E2E 测试配置文件
// - webServer 启动前端开发服务器（localhost:5173）
// - 测试文件位于 tests/e2e 目录下
// - 默认使用 Chromium 浏览器
export default defineConfig({
  // 测试目录：E2E 测试文件位置
  testDir: './tests/e2e',
  // 测试执行超时时间（毫秒）
  timeout: 30 * 1000,
  // 断言超时时间
  expect: {
    timeout: 5000,
  },
  // 并行执行的工作线程数
  workers: 1,
  // 测试报告输出
  reporter: [['list'], ['html', { open: 'never' }]],
  // 测试用例全局配置
  use: {
    // 基础 URL：前端开发服务器地址
    baseURL: 'http://localhost:5173',
    // 操作超时
    actionTimeout: 10000,
    // 失败时截图
    screenshot: 'only-on-failure',
    // 失败时录制视频
    video: 'retain-on-failure',
    // 失败时追踪
    trace: 'on-first-retry',
  },
  // 浏览器配置
  projects: [
    {
      name: 'chromium',
      use: { ...devices['Desktop Chrome'] },
    },
  ],
  // 自动启动前端开发服务器
  webServer: {
    command: 'cd zhenhuan-desktop && npm run dev',
    url: 'http://localhost:5173',
    // 重用已有服务器实例
    reuseExistingServer: !process.env.CI,
    // 启动超时时间
    timeout: 60 * 1000,
  },
})
