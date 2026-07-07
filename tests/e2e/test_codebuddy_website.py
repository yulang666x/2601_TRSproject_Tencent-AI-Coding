from playwright.sync_api import sync_playwright
import json

def test_codebuddy_website():
    """测试 codebuddy.ai 官网的基本功能和可访问性"""

    with sync_playwright() as p:
        # 启动浏览器
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()

        try:
            print("正在导航到 https://codebuddy.ai ...")
            page.goto('https://codebuddy.ai', wait_until='networkidle')
            print("页面加载完成")

            # 1. 截取页面快照
            screenshot_path = 'f:/my_TRSproject/codebuddy_homepage.png'
            page.screenshot(path=screenshot_path, full_page=True)
            print(f"✓ 已保存首页截图: {screenshot_path}")

            # 2. 检查页面标题
            title = page.title()
            print(f"✓ 页面标题: {title}")

            # 3. 检查页面基本信息
            # 获取页面 URL
            current_url = page.url
            print(f"✓ 当前 URL: {current_url}")

            # 4. 发现页面元素
            print("\n=== 发现页面元素 ===")

            # 查找所有链接
            links = page.locator('a').all()
            print(f"✓ 找到 {len(links)} 个链接")
            print("  前10个链接:")
            for i, link in enumerate(links[:10], 1):
                href = link.get_attribute('href') or 'N/A'
                text = link.inner_text()[:50] or 'N/A'
                print(f"    {i}. {text} -> {href}")

            # 查找所有按钮
            buttons = page.locator('button').all()
            print(f"\n✓ 找到 {len(buttons)} 个按钮")
            print("  按钮文本:")
            for i, button in enumerate(buttons[:10], 1):
                text = button.inner_text()[:50] or 'N/A'
                print(f"    {i}. {text}")

            # 5. 检查可访问性
            print("\n=== 可访问性检查 ===")

            # 检查图片 alt 属性
            images = page.locator('img').all()
            print(f"✓ 找到 {len(images)} 张图片")
            missing_alt = 0
            for img in images:
                alt = img.get_attribute('alt')
                if alt is None or alt == '':
                    missing_alt += 1
            print(f"  - 缺少 alt 属性的图片: {missing_alt}")

            # 检查标题层级
            headings = page.locator('h1, h2, h3, h4, h5, h6').all()
            print(f"✓ 找到 {len(headings)} 个标题")
            h1_count = len(page.locator('h1').all())
            print(f"  - H1 标题数量: {h1_count} (建议: 1个)")

            # 6. 检查页面性能指标
            print("\n=== 性能指标 ===")

            # 页面加载时间
            performance_metrics = page.evaluate('''
                () => {
                    const timing = performance.timing;
                    return {
                        domContentLoaded: timing.domContentLoadedEventEnd - timing.navigationStart,
                        loadComplete: timing.loadEventEnd - timing.navigationStart,
                        firstPaint: performance.getEntriesByType('paint')[0]?.startTime || 'N/A'
                    };
                }
            ''')
            print(f"✓ DOM 内容加载时间: {performance_metrics['domContentLoaded']}ms")
            print(f"✓ 页面完全加载时间: {performance_metrics['loadComplete']}ms")
            print(f"✓ 首次绘制时间: {performance_metrics['firstPaint']}ms")

            # 7. 控制台日志检查
            print("\n=== 控制台日志 ===")
            errors = []
            page.on('console', lambda msg: errors.append(msg.text) if msg.type == 'error' else None)
            # 刷新页面以捕获日志
            page.reload(wait_until='networkidle')
            print(f"✓ 发现 {len(errors)} 个控制台错误")
            if errors:
                for error in errors[:5]:  # 只显示前5个
                    print(f"  - {error}")

            # 8. 检查响应式设计
            print("\n=== 响应式设计检查 ===")

            # 测试不同视口大小
            viewports = [
                {'width': 1920, 'height': 1080, 'name': 'Desktop'},
                {'width': 768, 'height': 1024, 'name': 'Tablet'},
                {'width': 375, 'height': 667, 'name': 'Mobile'}
            ]

            for vp in viewports:
                page.set_viewport_size({'width': vp['width'], 'height': vp['height']})
                screenshot_path_vp = f'f:/my_TRSproject/codebuddy_{vp["name"].lower()}.png'
                page.screenshot(path=screenshot_path_vp, full_page=False)
                print(f"✓ {vp['name']} ({vp['width']}x{vp['height']}) 截图已保存")

            # 9. 生成测试报告
            print("\n=== 生成测试报告 ===")
            report = {
                'url': current_url,
                'title': title,
                'links_count': len(links),
                'buttons_count': len(buttons),
                'images_count': len(images),
                'images_without_alt': missing_alt,
                'headings_count': len(headings),
                'h1_count': h1_count,
                'console_errors': len(errors),
                'performance': performance_metrics
            }

            report_path = 'f:/my_TRSproject/codebuddy_test_report.json'
            with open(report_path, 'w', encoding='utf-8') as f:
                json.dump(report, f, indent=2, ensure_ascii=False)
            print(f"✓ 测试报告已保存: {report_path}")

            print("\n" + "="*50)
            print("测试完成!")
            print("="*50)

        except Exception as e:
            print(f"❌ 测试过程中出现错误: {str(e)}")
            import traceback
            traceback.print_exc()

        finally:
            browser.close()

if __name__ == '__main__':
    test_codebuddy_website()
