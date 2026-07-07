import { defineConfig } from 'vitest/config'
import react from '@vitejs/plugin-react'

// Vitest 测试配置文件
// - 使用 jsdom 作为测试环境，以模拟浏览器 DOM
// - 集成 React 插件以支持 JSX/TSX
// - 配置测试文件匹配规则与全局 setup
export default defineConfig({
  plugins: [react()],
  test: {
    // 测试环境：jsdom 提供浏览器全局 API 模拟
    environment: 'jsdom',
    // 测试文件匹配规则：匹配 __tests__ 目录下的 .test.ts/.test.tsx 文件
    include: ['src/__tests__/**/*.test.{ts,tsx}'],
    // 全局设置文件：引入 jest-dom 自定义匹配器
    setupFiles: ['./src/__tests__/setup.ts'],
    // 启用全局 API（describe/it/expect 等），无需手动 import
    globals: true,
    // 覆盖率配置
    coverage: {
      provider: 'v8',
      reporter: ['text', 'json', 'html'],
      // 仅统计 src 目录下业务代码覆盖率
      include: ['src/**/*.{ts,tsx}'],
      // 排除测试文件本身与类型定义文件
      exclude: ['src/__tests__/**', 'src/types/**', 'src/main.tsx'],
    },
    // 清理 DOM 与 mock 状态
    clearMocks: true,
    restoreMocks: true,
  },
})
