from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR

# 创建演示文稿
prs = Presentation()

# 设置幻灯片大小为 16:9 (10 x 5.625 英寸)
prs.slide_width = Inches(10)
prs.slide_height = Inches(5.625)

# Figma Green 背景色
FIGMA_GREEN = RGBColor(40, 184, 148)
TEXT_WHITE = RGBColor(255, 255, 255)
TEXT_DARK = RGBColor(85, 85, 85)
HIGHLIGHT_COLOR = RGBColor(255, 107, 53)

# 演示文稿元数据
prs.author = 'Tencent Cloud'
prs.company = '腾讯云'
prs.title = 'CODEBUDDY'

print('开始生成 PPT...')

# ============== 幻灯片 1: 封面 ==============
print('生成第 1 张幻灯片: 封面')
slide1 = prs.slides.add_slide(prs.slide_layout)
slide1.background.fill.solid()
slide1.background.fill.srgbColor = FIGMA_GREEN

# 标题
title_box = slide1.shapes.add_textbox(
    'CODEBUDDY', 
    Inches(3.6), Inches(1.5), 
    Inches(7), Inches(1.5), 
    width=Inches(6.4)
)
title_box.text_frame.paragraphs[0].font.bold = True
title_box.text_frame.paragraphs[0].font.size = Pt(72)
title_box.text_frame.paragraphs[0].font.color.rgb = TEXT_WHITE

# 副标题
subtitle = slide1.shapes.add_textbox(
    '腾讯云 AI 代码编辑助手',
    Inches(3.6), Inches(2.5),
    Inches(7), Inches(1.5),
    width=Inches(6.4)
)
subtitle.text_frame.paragraphs[0].font.size = Pt(28)
subtitle.text_frame.paragraphs[0].font.color.rgb = TEXT_WHITE

# ============== 幻灯片 2: 什么是 CodeBuddy? ==============
print('生成第 2 张幻灯片: 什么是 CodeBuddy')
slide2 = prs.slides.add_slide(prs.slide_layout)
slide2.background.fill.solid()
slide2.background.fill.srgbColor = FIGMA_GREEN

# 标题
slide2.shapes.add_textbox(
    '什么是 CodeBuddy?',
    Inches(1), Inches(0.5),
    Inches(10), Inches(0.3),
    width=Inches(8)
).text_frame.paragraphs[0].font.bold = True
slide2.shapes[0].text_frame.paragraphs[0].font.size = Pt(36)
slide2.shapes[0].text_frame.paragraphs[0].font.color.rgb = TEXT_WHITE

# 内容框
content_box = slide2.shapes.add_textbox(
    '',
    Inches(0.8), Inches(1.3),
    Inches(8.4), Inches(2.5),
    width=Inches(8.4)
)
content_box.fill.solid()
content_box.fill.srgbColor = RGBColor(255, 255, 255)
content_box.line.color.rgb = RGBColor(200, 200, 200)

p1 = content_box.text_frame.add_paragraph()
p1.text = 'CodeBuddy 是腾讯云推出的'
p1.font.size = Pt(18)
p1.font.color.rgb = TEXT_DARK

p2 = content_box.text_frame.add_paragraph()
p2.text = 'AI 代码编辑助手,基于强大的"元宝"代码大模型,为您提供智能化的编程支持。'
p2.font.size = Pt(18)
p2.font.color.rgb = TEXT_DARK

p3 = content_box.text_frame.add_paragraph()
highlight1 = p3.add_run('智能编程伙伴', font_color=HIGHLIGHT_COLOR)
p3.add_run('，让写代码变得简单、高效、有趣!')
p3.font.size = Pt(18)

p4 = content_box.text_frame.add_paragraph()
p4.text = '无论您是'
p4.font.size = Pt(18)
p4.font.color.rgb = TEXT_DARK

users = [
    p4.add_run('企业开发者', font.color=HIGHLIGHT_COLOR),
    p4.add_run('、'),
    p4.add_run('教育工作者', font.color=HIGHLIGHT_COLOR),
    p4.add_run(',还是'),
    p4.add_run('个人编程爱好者', font.color=HIGHLIGHT_COLOR),
    p4.add_run(',CodeBuddy 都能帮助您提升编程效率,降低代码错误率。')
]
p4.add_run('', font.color=TEXT_DARK)
p4.font.size = Pt(18)

# ============== 幻灯片 3: 主要功能 ==============
print('生成第 3 张幻灯片: 主要功能')
slide3 = prs.slides.add_slide(prs.slide_layout)
slide3.background.fill.solid()
slide3.background.fill.srgbColor = FIGMA_GREEN

slide3.shapes.add_textbox(
    '主要功能',
    Inches(1), Inches(0.5),
    Inches(10), Inches(0.3),
    width=Inches(8)
).text_frame.paragraphs[0].font.bold = True
slide3.shapes[0].text_frame.paragraphs[0].font.size = Pt(36)
slide3.shapes[0].text_frame.paragraphs[0].font.color.rgb = TEXT_WHITE

# 功能网格
features = [
    ('💡', 'AI 代码补全', '智能提示代码,快速补全,告别繁琐手动输入'),
    ('🔍', '错误诊断', '自动识别代码错误,给出修复建议,提升代码质量'),
    ('💬', '技术问答', '编程问题随时解答,学习编程变得更轻松'),
    ('⚡', '性能优化', '分析代码性能,提供优化建议,让程序运行更快')
]

for i, (icon, title, desc) in enumerate(features, 1):
    y_pos = 1.5 + (i-1) * 2.5
    
    # 图标
    icon_box = slide3.shapes.add_textbox(icon, Inches(1.2), y_pos=Inches(y_pos), 
                                       width=Inches(0.8))
    icon_box.text_frame.paragraphs[0].font.size = Pt(42)
    
    # 标题
    title_box = slide3.shapes.add_textbox(title, Inches(2.5), y_pos=Inches(y_pos),
                                         width=Inches(5.5))
    title_box.text_frame.paragraphs[0].font.bold = True
    title_box.text_frame.paragraphs[0].font.size = Pt(20)
    title_box.text_frame.paragraphs[0].font.color.rgb = FIGMA_GREEN
    
    # 描述
    desc_box = slide3.shapes.add_textbox(desc, Inches(2.5), y_pos=Inches(y_pos + 0.8),
                                         width=Inches(5.5))
    desc_box.text_frame.paragraphs[0].font.size = Pt(14)
    desc_box.text_frame.paragraphs[0].font.color.rgb = TEXT_DARK

# ============== 幻灯片 4: 为什么选择 CodeBuddy? ==============
print('生成第 4 张幻灯片: 为什么选择 CodeBuddy?')
slide4 = prs.slides.add_slide(prs.slide_layout)
slide4.background.fill.solid()
slide4.background.fill.srgbColor = FIGMA_GREEN

slide4.shapes.add_textbox(
    '为什么选择 CodeBuddy?',
    Inches(1), Inches(0.5),
    Inches(10), Inches(0.3),
    width=Inches(8)
).text_frame.paragraphs[0].font.bold = True
slide4.shapes[0].text_frame.paragraphs[0].font.size = Pt(36)
slide4.shapes[0].text_frame.paragraphs[0].font.color.rgb = TEXT_WHITE

# 优势列表
benefits = [
    (1, '效率提升', '90%', 'AI 智能辅助,开发速度大幅提升,让您事半功倍'),
    (2, '错误降低', '35%', '自动检测错误,智能提示修复,让代码质量更高'),
    (3, '企业级支持', '', '稳定可靠,适用于企业项目,满足专业需求'),
    (4, '多语言支持', '', '兼容多种主流编程语言,一套工具应对所有需求')
]

for i, (num, title, value, desc) in enumerate(benefits, 1):
    y_pos = 1.3 + (i-1) * 2.3
    
    # 编号
    num_box = slide4.shapes.add_textbox(f'{num:02}', Inches(0.8), y_pos=Inches(y_pos),
                                       width=Inches(0.6), height=Inches(0.6))
    num_box.fill.solid()
    num_box.fill.srgbColor = TEXT_WHITE
    num_box.text_frame.paragraphs[0].font.bold = True
    num_box.text_frame.paragraphs[0].font.size = Pt(20)
    
    # 标题
    title_box = slide4.shapes.add_textbox(title, Inches(1.8), y_pos=Inches(y_pos),
                                         width=Inches(2.5))
    title_box.text_frame.paragraphs[0].font.bold = True
    title_box.text_frame.paragraphs[0].font.size = Pt(18)
    if value:
        title_box.text_frame.paragraphs[0].font.color.rgb = FIGMA_GREEN
    
    # 描述
    desc_box = slide4.shapes.add_textbox(desc, Inches(1.8), y_pos=Inches(y_pos + 0.7),
                                         width=Inches(5.5))
    desc_box.text_frame.paragraphs[0].font.size = Pt(14)
    desc_box.text_frame.paragraphs[0].font.color.rgb = TEXT_DARK

# ============== 幻灯片 5: 适用场景 ==============
print('生成第 5 张幻灯片: 适用场景')
slide5 = prs.slides.add_slide(prs.slide_layout)
slide5.background.fill.solid()
slide5.background.fill.srgbColor = FIGMA_GREEN

slide5.shapes.add_textbox(
    '适用场景',
    Inches(1), Inches(0.5),
    Inches(10), Inches(0.3),
    width=Inches(8)
).text_frame.paragraphs[0].font.bold = True
slide5.shapes[0].text_frame.paragraphs[0].font.size = Pt(36)
slide5.shapes[0].text_frame.paragraphs[0].font.color.rgb = TEXT_WHITE

# 场景网格
scenarios = [
    ('🏢', '企业开发', '提升团队开发效率,降低代码错误,适合企业级项目'),
    ('🎓', '教学实践', '编程教学课堂,学生实训平台,让学习更高效'),
    ('💻', '个人开发', '日常编程工作,个人项目,快速提升编码能力')
]

for i, (icon, title, desc) in enumerate(scenarios, 1):
    x_pos = 2 if i == 1 else 5
    y_pos = 1.3 if i == 1 else (1 if i == 2 else 3)
    
    # 图标
    icon_box = slide5.shapes.add_textbox(icon, x_pos=Inches(x_pos), y_pos=Inches(y_pos),
                                       width=Inches(1))
    icon_box.text_frame.paragraphs[0].font.size = Pt(40)
    
    # 标题
    title_box = slide5.shapes.add_textbox(title, x_pos=Inches(x_pos + 1.2), y_pos=Inches(y_pos),
                                         width=Inches(3))
    title_box.text_frame.paragraphs[0].font.bold = True
    title_box.text_frame.paragraphs[0].font.size = Pt(18)
    title_box.text_frame.paragraphs[0].font.color.rgb = TEXT_WHITE
    
    # 描述
    desc_box = slide5.shapes.add_textbox(desc, x_pos=Inches(x_pos + 1.2), y_pos=Inches(y_pos + 1),
                                         width=Inches(3))
    desc_box.text_frame.paragraphs[0].font.size = Pt(14)
    desc_box.text_frame.paragraphs[0].font.color.rgb = TEXT_DARK

# ============== 幻灯片 6: 如何开始? ==============
print('生成第 6 张幻灯片: 如何开始?')
slide6 = prs.slides.add_slide(prs.slide_layout)
slide6.background.fill.solid()
slide6.background.fill.srgbColor = FIGMA_GREEN

slide6.shapes.add_textbox(
    '如何开始?',
    Inches(1), Inches(0.5),
    Inches(10), Inches(0.3),
    width=Inches(8)
).text_frame.paragraphs[0].font.bold = True
slide6.shapes[0].text_frame.paragraphs[0].font.size = Pt(36)
slide6.shapes[0].text_frame.paragraphs[0].font.color.rgb = TEXT_WHITE

# 步骤框
steps_box = slide6.shapes.add_textbox('', Inches(0.8), Inches(1.3),
                                      Inches(8.4), Inches(2.7),
                                      width=Inches(8.4))
steps_box.fill.solid()
steps_box.fill.srgbColor = RGBColor(255, 255, 255)

steps = [
    ('01', '访问官网', '打开 www.codebuddy.ai,登录您的账号'),
    ('02', '创建项目', '新建或导入您的项目,选择对应的编程语言'),
    ('03', '开始编码', '享受 AI 智能辅助,让编程变得轻松高效'),
    ('04', '实时反馈', 'AI 实时提示错误和优化建议,让代码质量持续提升')
]

for i, (num, title, desc) in enumerate(steps, 1):
    y_pos = 0.5 + (i-1) * 1.8
    
    # 步骤编号
    num_box = steps_box.text_frame.add_paragraph()
    num_run = num_box.add_run(f'{num:02}', font=Pt(28), font.bold=True, font_color=HIGHLIGHT_COLOR)
    num_run.add_run(' ', font=Pt(28))
    num_box.add_run(title, font=Pt(22), font_bold=True)
    
    # 描述
    desc_run = num_box.add_run(f'{desc}。', font=Pt(16), font_color=TEXT_DARK)
    
    if i < len(steps):
        num_box.add_run('', font=Pt(16))

# ============== 幻灯片 7: 结束页 ==============
print('生成第 7 张幻灯片: 结束页')
slide7 = prs.slides.add_slide(prs.slide_layout)
slide7.background.fill.solid()
slide7.background.fill.srgbColor = FIGMA_GREEN

# 主标题
slide7.shapes.add_textbox(
    '开始您的 AI 编程之旅',
    Inches(2), Inches(1.2),
    Inches(6), Inches(0.3),
    width=Inches(6)
)
slide7.shapes[0].text_frame.paragraphs[0].font.bold = True
slide7.shapes[0].text_frame.paragraphs[0].font.size = Pt(42)
slide7.shapes[0].text_frame.paragraphs[0].font.color.rgb = TEXT_WHITE

# 信息框
info_box = slide7.shapes.add_textbox('', Inches(0.8), Inches(2.8),
                                     Inches(8.4), Inches(1.2),
                                     width=Inches(6.4))
info_box.fill.solid()
info_box.fill.srgbColor = RGBColor(255, 255, 255)

info_box.text_frame.paragraphs[0].font.size = Pt(18)
info_box.text_frame.paragraphs[0].font.color.rgb = TEXT_DARK

p1 = info_box.text_frame.add_paragraph()
p1.text = '立即访问 codebuddy.ai,体验智能编程助手'
p1.font.size = Pt(18)
p1.font.color.rgb = TEXT_DARK

p2 = info_box.text_frame.add_paragraph()
p2.text = '让 AI 帮助您更快地写出更好的代码'
p2.font.size = Pt(18)
p2.font.color.rgb = TEXT_DARK

# 网站地址
website_box = slide7.shapes.add_textbox(
    'www.codebuddy.ai',
    Inches(2), Inches(4),
    Inches(6), Inches(0.4),
    width=Inches(4))
website_box.text_frame.paragraphs[0].font.bold = True
website_box.text_frame.paragraphs[0].font.size = Pt(22)
website_box.text_frame.paragraphs[0].font.color.rgb = FIGMA_GREEN

# 保存 PPTX
output_path = 'CODEBUDDY.pptx'
prs.save(output_path)

print(f'✅ PPT 生成成功: {output_path}')
print('📊 幻灯片数量: 7 张')
print('📐 分辨率: 16:9 (1280 x 720)')
print('🎨 背景色: #28B894 (Figma Green)')
