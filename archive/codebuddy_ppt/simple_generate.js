const pptxgenjs = require('pptxgenjs');

async function createPresentation() {
  console.log('开始生成 PPT...');

  const pptx = new pptxgenjs();
  pptx.layout = 'LAYOUT_16x9';
  pptx.author = 'Tencent Cloud';
  pptx.company = '腾讯云';
  pptx.title = 'CODEBUDDY';
  pptx.subject = 'AI 代码编辑助手介绍';

  // 幻灯片 1: 封面
  const slide1 = pptx.addSlide();
  slide1.addText('CODEBUDDY', { 
    x: 3.6, y: 1.5, w: 12.8, h: 1.5, fontSize: 72, bold: true, color: 'FFFFFF' 
  });
  slide1.addText('腾讯云 AI 代码编辑助手', { 
    x: 3.6, y: 3.2, w: 12.8, h: 1, fontSize: 28, color: 'FFFFFF' 
  });

  // 幻灯片 2: 什么是 CodeBuddy
  const slide2 = pptx.addSlide();
  slide2.addText('什么是 CodeBuddy?', { 
    x: 2.5, y: 0.7, w: 14.4, h: 0.8, fontSize: 36, bold: true, color: 'FFFFFF' 
  });
  
  const box2 = slide2.addShape(pptx.shapes.ROUNDED_RECTANGLE, { x: 1, y: 1.5, w: 12.8, h: 3.5, fill: { color: 'FFFFFF' }, rectRadius: 0.25 });
  slide2.addText('CodeBuddy 是腾讯云推出的 AI 代码编辑助手,基于强大的"元宝"代码大模型,为您提供智能化的编程支持。', { x: 1.3, y: 1.6, w: 11.8, h: 0.8, fontSize: 16, color: '333333' });
  slide2.addText('无论您是企业开发者、教育工作者,还是个人编程爱好者,CodeBuddy 都能帮助您提升编程效率,降低代码错误率。', { x: 1.3, y: 2.4, w: 11.8, h: 0.8, fontSize: 16, color: '333333' });

  // 幻灯片 3: 主要功能
  const slide3 = pptx.addSlide();
  slide3.addText('主要功能', { 
    x: 2.5, y: 0.7, w: 14.4, h: 0.8, fontSize: 36, bold: true, color: 'FFFFFF' 
  });
  
  slide3.addText('💡 AI 代码补全', { x: 1.5, y: 1.5, fontSize: 20, color: '28B894' });
  slide3.addText('智能提示代码,快速补全,告别繁琐手动输入', { x: 1.5, y: 2.1, fontSize: 14, color: '555555' });
  
  slide3.addText('🔍 错误诊断', { x: 6, y: 1.5, fontSize: 20, color: '28B894' });
  slide3.addText('自动识别代码错误,给出修复建议,提升代码质量', { x: 6, y: 2.1, fontSize: 14, color: '555555' });
  
  slide3.addText('💬 技术问答', { x: 1.5, y: 3.2, fontSize: 20, color: '28B894' });
  slide3.addText('编程问题随时解答,学习编程变得更轻松', { x: 1.5, y: 3.8, fontSize: 14, color: '555555' });
  
  slide3.addText('⚡ 性能优化', { x: 6, y: 3.2, fontSize: 20, color: '28B894' });
  slide3.addText('分析代码性能,提供优化建议,让程序运行更快', { x: 6, y: 3.8, fontSize: 14, color: '555555' });

  // 幻灯片 4: 为什么选择 CodeBuddy
  const slide4 = pptx.addSlide();
  slide4.addText('为什么选择 CodeBuddy?', { 
    x: 2.5, y: 0.7, w: 14.4, h: 0.8, fontSize: 36, bold: true, color: 'FFFFFF' 
  });
  
  const box4 = slide4.addShape(pptx.shapes.ROUNDED_RECTANGLE, { x: 1, y: 1.5, w: 12.8, h: 4.5, fill: { color: 'FFFFFF' }, rectRadius: 0.25 });
  slide4.addText('1. 效率提升 90%', { x: 1.3, y: 1.6, fontSize: 20, color: '28B894' });
  slide4.addText('AI 智能辅助,开发速度大幅提升', { x: 1.3, y: 2.1, fontSize: 16, color: '555555' });
  slide4.addText('2. 错误降低 35%', { x: 1.3, y: 2.7, fontSize: 20, color: '28B894' });
  slide4.addText('自动检测错误,智能提示修复', { x: 1.3, y: 3.2, fontSize: 16, color: '555555' });
  slide4.addText('3. 企业级支持', { x: 7, y: 1.6, fontSize: 20, color: '28B894' });
  slide4.addText('稳定可靠,适用于企业项目', { x: 7, y: 2.1, fontSize: 16, color: '555555' });
  slide4.addText('4. 多语言支持', { x: 1.3, y: 3.8, fontSize: 20, color: '28B894' });
  slide4.addText('兼容多种主流编程语言', { x: 1.3, y: 3.8, fontSize: 16, color: '555555' });

  // 幻灯片 5: 适用场景
  const slide5 = pptx.addSlide();
  slide5.addText('适用场景', { 
    x: 2.5, y: 0.7, w: 14.4, h: 0.8, fontSize: 36, bold: true, color: 'FFFFFF' 
  });
  
  slide5.addText('🏢 企业开发', { x: 2.5, y: 1.5, fontSize: 20, color: 'FFFFFF' });
  slide5.addText('提升团队开发效率,降低代码错误', { x: 2.5, y: 2.1, fontSize: 16, color: 'FFFFFF' });
  
  slide5.addText('🎓 教学实践', { x: 6, y: 1.5, fontSize: 20, color: 'FFFFFF' });
  slide5.addText('编程教学课堂,学生实训平台', { x: 6, y: 2.1, fontSize: 16, color: 'FFFFFF' });
  
  slide5.addText('💻 个人开发', { x: 2.5, y: 3.2, fontSize: 20, color: 'FFFFFF' });
  slide5.addText('日常编程工作,个人项目开发', { x: 2.5, y: 3.8, fontSize: 16, color: 'FFFFFF' });

  // 幻灯片 6: 如何开始
  const slide6 = pptx.addSlide();
  slide6.addText('如何开始?', { 
    x: 2.5, y: 0.7, w: 14.4, h: 0.8, fontSize: 36, bold: true, color: 'FFFFFF' 
  });
  
  const box6 = slide6.addShape(pptx.shapes.ROUNDED_RECTANGLE, { x: 1, y: 1.5, w: 12.8, h: 4.5, fill: { color: 'FFFFFF' }, rectRadius: 0.25 });
  slide6.addText('01 访问官网', { x: 1.3, y: 1.6, fontSize: 22, color: '28B894' });
  slide6.addText('打开 www.codebuddy.ai,登录您的账号', { x: 1.3, y: 2.1, fontSize: 16, color: '555555' });
  slide6.addText('02 创建项目', { x: 1.3, y: 2.7, fontSize: 22, color: '28B894' });
  slide6.addText('新建或导入您的项目,选择对应的编程语言', { x: 1.3, y: 3.2, fontSize: 16, color: '555555' });
  slide6.addText('03 开始编码', { x: 7, y: 1.6, fontSize: 22, color: '28B894' });
  slide6.addText('享受 AI 智能辅助,让编程变得轻松高效', { x: 7, y: 2.1, fontSize: 16, color: '555555' });
  slide6.addText('04 实时反馈', { x: 7, y: 2.7, fontSize: 22, color: '28B894' });
  slide6.addText('AI 实时提示错误和优化建议', { x: 7, y: 3.2, fontSize: 16, color: '555555' });

  // 幻灯片 7: 结束页
  const slide7 = pptx.addSlide();
  slide7.addText('开始您的 AI 编程之旅', { 
    x: 3.6, y: 1.5, w: 12.8, h: 1.5, fontSize: 42, bold: true, color: 'FFFFFF' 
  });
  
  const box7 = slide7.addShape(pptx.shapes.ROUNDED_RECTANGLE, { x: 2.5, y: 2.8, w: 7.2, h: 2.2, fill: { color: 'FFFFFF' }, rectRadius: 0.25 });
  slide7.addText('立即访问 codebuddy.ai,体验智能编程助手', { x: 2.8, y: 3.1, fontSize: 16, color: '555555' });
  slide7.addText('让 AI 帮助您更快地写出更好的代码', { x: 2.8, y: 3.7, fontSize: 16, color: '555555' });
  slide7.addText('www.codebuddy.ai', { 
    x: 3.6, y: 4.7, w: 12.8, fontSize: 22, bold: true, color: '28B894' 
  });

  // 设置主题背景色为 Figma Green
  pptx.defineSlideMaster({
    title: 'Master Slide',
    background: { color: '28B894' }
  });

  // 保存文件
  await pptx.writeFile({ fileName: 'CODEBUDDY.pptx' });
  
  console.log('✅ PPT 生成成功: CODEBUDDY.pptx');
  console.log('📊 幻灯片数量: 7 张');
  console.log('📐 分辨率: 16:9 (1280 x 720)');
  console.log('🎨 背景色: #28B894 (Figma Green)');
}

createPresentation().catch(error => {
  console.error('❌ 生成 PPT 失败:', error);
  process.exit(1);
});
