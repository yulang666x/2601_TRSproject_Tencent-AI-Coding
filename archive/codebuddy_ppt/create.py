from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR

prs = Presentation()
prs.slide_width = 720
prs.slide_height = 405

FIGMA_GREEN = RGBColor(40, 184, 148)
TEXT_WHITE = RGBColor(255, 255, 255)
TEXT_DARK = RGBColor(85, 85, 85)
HIGHLIGHT_COLOR = RGBColor(255, 107, 53)

prs.author = 'Tencent Cloud'
prs.company = '腾讯云'
prs.title = 'CODEBUDDY'

# Slide 1: 封面
slide1 = prs.slides.add_slide(0)
slide1.background.fill.solid()
slide1.background.fill.srgb_color = FIGMA_GREEN
title_box = slide1.shapes.add_textbox(3.6, 1.5, 7, 1.5, width=6.4)
title_box.text_frame.paragraphs[0].font.bold = True
title_box.text_frame.paragraphs[0].font.size = Pt(72)
title_box.text_frame.paragraphs[0].font.color.rgb = TEXT_WHITE
p = title_box.text_frame.add_paragraph()
p.text = 'CODEBUDDY'
p.alignment = MSO_ANCHOR.CENTER
subtitle = title_box.text_frame.add_paragraph()
subtitle.text = '腾讯云 AI 代码编辑助手'
subtitle.font.size = Pt(28)
subtitle.font.color.rgb = TEXT_WHITE
subtitle.alignment = MSO_ANCHOR.CENTER

# Slide 2: 介绍
slide2 = prs.slides.add_slide(0)
slide2.background.fill.solid()
slide2.background.fill.srgb_color = FIGMA_GREEN

title_box = slide2.shapes.add_textbox(1, 0.5, 7, 1.5, width=8)
title_box.text_frame.paragraphs[0].font.bold = True
title_box.text_frame.paragraphs[0].font.size = Pt(36)
title_box.text_frame.paragraphs[0].font.color.rgb = TEXT_WHITE
p = title_box.text_frame.add_paragraph()
p.text = '什么是 CodeBuddy?'
p.alignment = MSO_ANCHOR.CENTER

content_box = slide2.shapes.add_textbox(0.5, 1.5, 8, 2.5, width=8.4)
content_box.fill.solid()
content_box.fill.srgb_color = TEXT_WHITE
content_box.line.color.rgb = RGBColor(200, 200, 200)

p1 = content_box.text_frame.add_paragraph()
p1.text = 'CodeBuddy 是腾讯云推出的 AI 代码编辑助手'
p1.font.size = Pt(18)
p1.font.color.rgb = TEXT_DARK
p2 = content_box.text_frame.add_paragraph()
p2.text = 'AI 代码编辑助手,基于强大的元宝代码大模型'
p2.font.size = Pt(18)
p2.font.color.rgb = TEXT_DARK
p3 = content_box.text_frame.add_paragraph()
p3.font.italic = True
p3.text = '让写代码变得简单、高效、有趣!'
p3.font.size = Pt(18)
p3.font.color.rgb = HIGHLIGHT_COLOR

users = content_box.text_frame.add_paragraph()
users.text = '无论您是开发者、工作者还是爱好者,都能受益'
users.font.size = Pt(16)
users.font.color.rgb = TEXT_DARK

# Slide 3: 主要功能
slide3 = prs.slides.add_slide(0)
slide3.background.fill.solid()
slide3.background.fill.srgb_color = FIGMA_GREEN

title_box = slide3.shapes.add_textbox(1, 0.5, 7, 1.5, width=8)
title_box.text_frame.paragraphs[0].font.bold = True
title_box.text_frame.paragraphs[0].font.size = Pt(36)
title_box.text_frame.paragraphs[0].font.color.rgb = TEXT_WHITE
p = title_box.text_frame.add_paragraph()
p.text = '主要功能'

features = [
    (0.8, 3.2, 'AI 代码补全', '智能提示代码,告别繁琐手动输入'),
    (3.2, 5, '错误诊断', '自动识别错误,给出修复建议'),
    (5.2, 7, '技术问答', '编程问题随时解答'),
    (7.2, 8, '性能优化', '分析代码性能')
]

for i, (x_pos, title, desc) in enumerate(features, 1):
    icon_box = slide3.shapes.add_textbox(title, x_pos=x_pos, y_pos=1.5, width=0.8)
    icon_box.text_frame.paragraphs[0].font.size = Pt(36)
    
    title_box = slide3.shapes.add_textbox(title, x_pos=x_pos+1.2, y_pos=1.5, width=5)
    title_box.text_frame.paragraphs[0].font.bold = True
    title_box.text_frame.paragraphs[0].font.size = Pt(20)
    title_box.text_frame.paragraphs[0].font.color.rgb = FIGMA_GREEN
    
    desc_box = slide3.shapes.add_textbox(desc, x_pos=x_pos+1.2, y_pos=3.2, width=5)
    desc_box.text_frame.paragraphs[0].font.size = Pt(14)
    desc_box.text_frame.paragraphs[0].font.color.rgb = TEXT_DARK

# Slide 4: 优势
slide4 = prs.slides.add_slide(0)
slide4.background.fill.solid()
slide4.background.fill.srgb_color = FIGMA_GREEN

title_box = slide4.shapes.add_textbox(1, 0.5, 7, 1.5, width=8)
title_box.text_frame.paragraphs[0].font.bold = True
title_box.text_frame.paragraphs[0].font.size = Pt(36)
title_box.text_frame.paragraphs[0].font.color.rgb = TEXT_WHITE
p = title_box.text_frame.add_paragraph()
p.text = '为什么选择 CodeBuddy?'

benefits = [
    (0.8, 2, '1', '效率提升 90%', '开发速度大幅提升'),
    (2.8, 4, '2', '错误降低 35%', '自动检测错误,提升代码质量'),
    (3.8, 5, '3', '企业级支持', '稳定可靠'),
    (4, 8, 6, '4', '多语言支持')
]

for y_pos, (num, title, value, desc) in enumerate(benefits, 1):
    num_box = slide4.shapes.add_textbox(str(num+1), 0.8, 1.5, 6, 1.5, width=0.6, height=0.6)
    num_box.fill.solid()
    num_box.fill.srgb_color = TEXT_WHITE
    num_box.text_frame.paragraphs[0].font.bold = True
    num_box.text_frame.paragraphs[0].font.size = Pt(20)
    
    if '90%' in title or '35%' in title:
        num_box.text_frame.paragraphs[0].font.color.rgb = FIGMA_GREEN
    
    desc_box = slide4.shapes.add_textbox(desc, x_pos=0.8+1.8, y_pos=1.5+0.8, width=4)
    desc_box.text_frame.paragraphs[0].font.size = Pt(14)
    desc_box.text_frame.paragraphs[0].font.color.rgb = TEXT_DARK

# Slide 5: 适用场景
slide5 = prs.slides.add_slide(0)
slide5.background.fill.solid()
slide5.background.fill.srgb_color = FIGMA_GREEN

title_box = slide5.shapes.add_textbox(1, 0.5, 7, 1.5, width=8)
title_box.text_frame.paragraphs[0].font.bold = True
title_box.text_frame.paragraphs[0].font.size = Pt(36)
title_box.text_frame.paragraphs[0].font.color.rgb = TEXT_WHITE
p = title_box.text_frame.add_paragraph()
p.text = '适用场景'

scenarios = [
    (0.8, 3.2, '🏢', '企业开发', '提升团队开发效率'),
    (3.2, 5, '🎓', '教学实践', '编程教学课堂'),
    (5.2, 7, '💻', '个人开发', '日常编程工作')
]

for x_pos, (icon, title, desc) in enumerate(scenarios, 1):
    icon_box = slide5.shapes.add_textbox(icon, x_pos=x_pos, y_pos=1.5, width=1)
    icon_box.text_frame.paragraphs[0].font.size = Pt(36)
    
    title_box = slide5.shapes.add_textbox(title, x_pos=x_pos+1.2, y_pos=1.5, width=5)
    title_box.text_frame.paragraphs[0].font.bold = True
    title_box.text_frame.paragraphs[0].font.size = Pt(18)
    title_box.text_frame.paragraphs[0].font.color.rgb = FIGMA_GREEN
    
    desc_box = slide5.shapes.add_textbox(desc, x_pos=x_pos+1.2, y_pos=3.5, width=5)
    desc_box.text_frame.paragraphs[0].font.size = Pt(14)
    desc_box.text_frame.paragraphs[0].font.color.rgb = TEXT_DARK

# Slide 6: 如何开始
slide6 = prs.slides.add_slide(0)
slide6.background.fill.solid()
slide6.background.fill.srgb_color = FIGMA_GREEN

title_box = slide6.shapes.add_textbox(1, 0.5, 7, 1.5, width=8)
title_box.text_frame.paragraphs[0].font.bold = True
title_box.text_frame.paragraphs[0].font.size = Pt(36)
title_box.text_frame.paragraphs[0].font.color.rgb = TEXT_WHITE
p = title_box.text_frame.add_paragraph()
p.text = '如何开始?'

steps = [
    (0.8, 3.2, '01', '访问官网', '打开 www.codebuddy.ai'),
    (3.2, 5, 3.2, '02', '创建项目', '新建或导入项目'),
    (5.2, 7, 3.2, '03', '开始编码', '享受 AI 智能辅助'),
    (3.2, 5, 3.2, '04', '实时反馈', 'AI 实时提示错误')
]

for i, (width, num, title, desc) in enumerate(steps, 1):
    num_box = slide6.shapes.add_textbox(str(num), 0.8, 1.5, height=0.6, width=0.6)
    num_box.fill.solid()
    num_box.fill.srgb_color = TEXT_WHITE
    num_box.text_frame.paragraphs[0].font.bold = True
    num_box.text_frame.paragraphs[0].font.size = Pt(28)
    
    title_box = slide6.shapes.add_textbox(title, 0.8+0.6, 1.5, width=3)
    title_box.text_frame.paragraphs[0].font.bold = True
    title_box.text_frame.paragraphs[0].font.size = Pt(20)
    title_box.text_frame.paragraphs[0].font.color.rgb = FIGMA_GREEN
    
    desc_box = slide6.shapes.add_textbox(desc, 0.8+0.7, 1.5, width=3)
    desc_box.text_frame.paragraphs[0].font.size = Pt(16)
    desc_box.text_frame.paragraphs[0].font.color.rgb = TEXT_DARK

# Slide 7: 结束页
slide7 = prs.slides.add_slide(0)
slide7.background.fill.solid()
slide7.background.fill.srgb_color = FIGMA_GREEN

title_box = slide7.shapes.add_textbox(2, 1.2, 6, 1, width=6)
title_box.text_frame.paragraphs[0].font.bold = True
title_box.text_frame.paragraphs[0].font.size = Pt(48)
title_box.text_frame.paragraphs[0].font.color.rgb = TEXT_WHITE
p = title_box.text_frame.add_paragraph()
p.text = '开始您的 AI 编程之旅'

info_box = slide7.shapes.add_textbox(0.8, 2.8, 4, 2, width=4)
info_box.fill.solid()
info_box.fill.srgb_color = TEXT_WHITE

p1 = info_box.text_frame.add_paragraph()
p1.text = '立即访问 codebuddy.ai'
p1.font.size = Pt(18)
p1.font.color.rgb = TEXT_DARK
p1.alignment = MSO_ANCHOR.CENTER

p2 = info_box.text_frame.add_paragraph()
p2.text = '让 AI 帮助您更快地写出更好的代码'
p2.font.size = Pt(18)
p2.font.color.rgb = TEXT_DARK

website = slide7.shapes.add_textbox(3, 2.8, 4, 4, width=4)
website.text_frame.paragraphs[0].font.bold = True
website.text_frame.paragraphs[0].font.size = Pt(22)
website.text_frame.paragraphs[0].font.color.rgb = FIGMA_GREEN
website.text_frame.paragraphs[0].alignment = MSO_ANCHOR.CENTER

prs.save('CODEBUDDY.pptx')
