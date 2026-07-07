// Vitest 测试全局 setup 文件
// 引入 jest-dom 自定义匹配器，扩展 expect（如 toBeInTheDocument、toHaveTextContent 等）
import '@testing-library/jest-dom/vitest'

// jsdom 环境下补全 matchMedia（部分组件可能依赖）
if (!window.matchMedia) {
  Object.defineProperty(window, 'matchMedia', {
    writable: true,
    value: (query: string) => ({
      matches: false,
      media: query,
      onchange: null,
      addListener: () => {},
      removeListener: () => {},
      addEventListener: () => {},
      removeEventListener: () => {},
      dispatchEvent: () => false,
    }),
  })
}

// jsdom 不实现 scrollIntoView，需要 mock 以避免测试报错
if (!Element.prototype.scrollIntoView) {
  Element.prototype.scrollIntoView = () => {}
}

// mock window.electronAPI 默认为 undefined（业务代码会自动降级到 localStorage）
// 各测试用例可按需通过 Object.defineProperty 重新赋值
if (!(window as unknown as { electronAPI?: unknown }).electronAPI) {
  Object.defineProperty(window, 'electronAPI', {
    writable: true,
    configurable: true,
    value: undefined,
  })
}
