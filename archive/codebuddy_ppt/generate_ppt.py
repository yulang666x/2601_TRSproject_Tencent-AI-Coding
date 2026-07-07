from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN

prs = Presentation()
prs.slide_width = Inches(10)
prs.slide_height = Inches(5.625)  # 16:9 aspect ratio

FIGMA_GREEN = RGBColor(40, 184, 148)
TEXT_WHITE = RGBColor(255, 255, 255)
TEXT_DARK = RGBColor(85, 85, 85)
HIGHLIGHT_COLOR = RGBColor(255, 107, 53)

prs.author = 'Tencent Cloud'
prs.company = '腾讯云'
prs.title = 'CODEBUDDY'

# Slide 1: 封面
slide1 = prs.slides.add_slide(prs.slide_layouts[0])
slide1.background.fill.solid()
slide1.background.fill.srgb_color = FIGMA_GREEN

title_box = slide1.shapes.add_textbox(Inches(1), Inches(1.5), Inches(8), Inches(1.5))
tf = title_box.text_frame
tf.word_wrap = True
p = tf.paragraphs[0]
p.text = 'CODEBUDDY'
p.font.bold = True
p.font.size = Pt(72)
p.font.color.rgb = TEXT_WHITE
p.alignment = PP_ALIGN.CENTER

subtitle = tf.add_paragraph()
subtitle.text = '腾讯云 AI 代码编辑助手'
subtitle.font.size = Pt(28)
subtitle.font.color.rgb = TEXT_WHITE
subtitle.alignment = PP_ALIGN.CENTER

# Slide 2: 介绍
slide2 = prs.slides.add_slide(prs.slide_layouts[0])
slide2.background.fill.solid()
slide2.background.fill.srgb_color = FIGMA_GREEN

title_box = slide2.shapes.add_textbox(Inches(1), Inches(0.5), Inches(8), Inches(1))
tf = title_box.text_frame
p = tf.paragraphs[0]
p.text = '什么是 CodeBuddy?'
p.font.bold = True
p.font.size = Pt(36)
p.font.color.rgb = TEXT_WHITE
p.alignment = PP_ALIGN.CENTER

content_box = slide2.shapes.add_textbox(Inches(0.5), Inches(1.5), Inches(9), Inches(3))
content_box.fill.solid()
content_box.fill.srgb_color = TEXT_WHITE
tf = content_box.text_frame
tf.word_wrap = True

p1 = tf.paragraphs[0]
p1.text = 'CodeBuddy 是腾讯云推出的 AI 代码编辑助手'
p1.font.size = Pt(18)
p1.font.color.rgb = TEXT_DARK
p1.space_after = Pt(12)

p2 = tf.add_paragraph()
p2.text = 'AI 代码编辑助手,基于强大的元宝代码大模型'
p2.font.size = Pt(18)
p2.font.color.rgb = TEXT_DARK
p2.space_after = Pt(12)

p3 = tf.add_paragraph()
p3.text = '让写代码变得简单、高效、有趣!'
p3.font.italic = True
p3.font.size = Pt(18)
p3.font.color.rgb = HIGHLIGHT_COLOR
p3.space_after = Pt(12)

users = tf.add_paragraph()
users.text = '无论您是开发者、工作者还是爱好者,都能受益'
users.font.size = Pt(16)
users.font.color.rgb = TEXT_DARK

# Slide 3: 主要功能
slide3 = prs.slides.add_slide(prs.slide_layouts[0])
slide3.background.fill.solid()
slide3.background.fill.srgb_color = FIGMA_GREEN

title_box = slide3.shapes.add_textbox(Inches(1), Inches(0.5), Inches(8), Inches(1))
tf = title_box.text_frame
p = tf.paragraphs[0]
p.text = '主要功能'
p.font.bold = True
p.font.size = Pt(36)
p.font.color.rgb = TEXT_WHITE
p.alignment = PP_ALIGN.CENTER

y_pos = Inches(1.5)
features = [
    ('AI 代码补全', '智能提示代码,告别繁琐手动输入'),
    ('错误诊断', '自动识别错误,给出修复建议'),
    ('技术问答', '编程问题随时解答'),
    ('性能优化', '分析代码性能')
]

for title, desc in features:
    feature_box = slide3.shapes.add_textbox(Inches(1), y_pos, Inches(8), Inches(0.7))
    tf = feature_box.text_frame
    tf.word_wrap = True
    
    p1 = tf.paragraphs[0]
    p1.text = f'• {title}'
    p1.font.bold = True
    p1.font.size = Pt(20)
    p1.font.color.rgb = TEXT_WHITE
    
    p2 = tf.add_paragraph()
    p2.text = desc
    p2.font.size = Pt(16)
    p2.font.color.rgb = TEXT_WHITE
    p2.level = 1
    
    y_pos += Inches(0.8)

# Slide 4: 优势
slide4 = prs.slides.add_slide(prs.slide_layouts[0])
slide4.background.fill.solid()
slide4.background.fill.srgb_color = FIGMA_GREEN

title_box = slide4.shapes.add_textbox(Inches(1), Inches(0.5), Inches(8), Inches(1))
tf = title_box.text_frame
p = tf.paragraphs[0]
p.text = '为什么选择 CodeBuddy?'
p.font.bold = True
p.font.size = Pt(36)
p.font.color.rgb = TEXT_WHITE
p.alignment = PP_ALIGN.CENTER

y_pos = Inches(1.5)
benefits = [
    ('效率提升 90%', '开发速度大幅提升'),
    ('错误降低 35%', '自动检测错误,提升代码质量'),
    ('企业级支持', '稳定可靠'),
    ('多语言支持', '支持多种编程语言')
]

for title, desc in benefits:
    benefit_box = slide4.shapes.add_textbox(Inches(1), y_pos, Inches(8), Inches(0.7))
    tf = benefit_box.text_frame
    tf.word_wrap = True
    
    p1 = tf.paragraphs[0]
    p1.text = f'• {title}'
    p1.font.bold = True
    p1.font.size = Pt(20)
    p1.font.color.rgb = TEXT_WHITE
    
    p2 = tf.add_paragraph()
    p2.text = desc
    p2.font.size = Pt(16)
    p2.font.color.rgb = TEXT_WHITE
    p2.level = 1
    
    y_pos += Inches(0.8)

# Slide 5: 适用场景
slide5 = prs.slides.add_slide(prs.slide_layouts[0])
slide5.background.fill.solid()
slide5.background.fill.srgb_color = FIGMA_GREEN

title_box = slide5.shapes.add_textbox(Inches(1), Inches(0.5), Inches(8), Inches(1))
tf = title_box.text_frame
p = tf.paragraphs[0]
p.text = '适用场景'
p.font.bold = True
p.font.size = Pt(36)
p.font.color.rgb = TEXT_WHITE
p.alignment = PP_ALIGN.CENTER

y_pos = Inches(1.5)
scenarios = [
    ('企业开发', '提升团队开发效率'),
    ('教学实践', '编程教学课堂'),
    ('个人开发', '日常编程工作')
]

for title, desc in scenarios:
    scenario_box = slide5.shapes.add_textbox(Inches(1), y_pos, Inches(8), Inches(0.7))
    tf = scenario_box.text_frame
    tf.word_wrap = True
    
    p1 = tf.paragraphs[0]
    p1.text = f'• {title}'
    p1.font.bold = True
    p1.font.size = Pt(20)
    p1.font.color.rgb = TEXT_WHITE
    
    p2 = tf.add_paragraph()
    p2.text = desc
    p2.font.size = Pt(16)
    p2.font.color.rgb = TEXT_WHITE
    p2.level = 1
    
    y_pos += Inches(0.8)

# Slide 6: 如何开始
slide6 = prs.slides.add_slide(prs.slide_layouts[0])
slide6.background.fill.solid()
slide6.background.fill.srgb_color = FIGMA_GREEN

title_box = slide6.shapes.add_textbox(Inches(1), Inches(0.5), Inches(8), Inches(1))
tf = title_box.text_frame
p = tf.paragraphs[0]
p.text = '如何开始?'
p.font.bold = True
p.font.size = Pt(36)
p.font.color.rgb = TEXT_WHITE
p.alignment = PP_ALIGN.CENTER

y_pos = Inches(1.5)
steps = [
    ('访问官网', '打开 www.codebuddy.ai'),
    ('创建项目', '新建或导入项目'),
    ('开始编码', '享受 AI 智能辅助'),
    ('实时反馈', 'AI 实时提示错误')
]

for i, (title, desc) in enumerate(steps, 1):
    step_box = slide6.shapes.add_textbox(Inches(1), y_pos, Inches(8), Inches(0.6))
    tf = step_box.text_frame
    tf.word_wrap = True
    
    p1 = tf.paragraphs[0]
    p1.text = f'{i:02d}. {title}'
    p1.font.bold = True
    p1.font.size = Pt(20)
    p1.font.color.rgb = TEXT_WHITE
    
    p2 = tf.add_paragraph()
    p2.text = desc
    p2.font.size = Pt(16)
    p2.font.color.rgb = TEXT_WHITE
    p2.level = 1
    
    y_pos += Inches(0.7)

# Slide 7: 结束页
slide7 = prs.slides.add_slide(prs.slide_layouts[0])
slide7.background.fill.solid()
slide7.background.fill.srgb_color = FIGMA_GREEN

title_box = slide7.shapes.add_textbox(Inches(2), Inches(1), Inches(6), Inches(1.2))
tf = title_box.text_frame
p = tf.paragraphs[0]
p.text = '开始您的 AI 编程之旅'
p.font.bold = True
p.font.size = Pt(48)
p.font.color.rgb = TEXT_WHITE
p.alignment = PP_ALIGN.CENTER

info_box = slide7.shapes.add_textbox(Inches(1), Inches(2.8), Inches(8), Inches(1.5))
info_box.fill.solid()
info_box.fill.srgb_color = TEXT_WHITE
tf = info_box.text_frame
tf.word_wrap = True

p1 = tf.paragraphs[0]
p1.text = '立即访问 codebuddy.ai'
p1.font.size = Pt(24)
p1.font.color.rgb = FIGMA_GREEN
p1.alignment = PP_ALIGN.CENTER
p1.font.bold = True

p2 = tf.add_paragraph()
p2.text = '让 AI 帮助您更快地写出更好的代码'
p2.font.size = Pt(18)
p2.font.color.rgb = TEXT_DARK
p2.alignment = PP_ALIGN.CENTER

prs.save('CODEBUDDY.pptx')
print('PPT文件已生成: CODEBUDDY.pptx')
