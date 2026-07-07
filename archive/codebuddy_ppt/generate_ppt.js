const pptxgenjs = require('pptxgenjs');
const html2pptx = require('./f:/my_TRSproject/.codebuddy/skills/document-skills/pptx/scripts/html2pptx.js');

async function createPresentation() {
  console.log('开始生成 PPT...');

  const pptx = new pptxgenjs();

  // 设置幻灯片大小为 16:9 (720pt x 405pt)
  pptx.layout = 'LAYOUT_16x9';

  // 设置演示文稿信息
  pptx.author = 'Tencent Cloud';
  pptx.company = '腾讯云';
  pptx.title = 'CODEBUDDY';
  pptx.subject = 'AI 代码编辑助手介绍';

  try {
    // 生成每一张幻灯片
    console.log('生成第 1 张幻灯片: 封面');
    const slide1 = await html2pptx('slide1.html', pptx);

    console.log('生成第 2 张幻灯片: 什么是 CodeBuddy');
    const slide2 = await html2pptx('slide2.html', pptx);

    console.log('生成第 3 张幻灯片: 主要功能');
    const slide3 = await html2pptx('slide3.html', pptx);

    console.log('生成第 4 张幻灯片: 为什么选择 CodeBuddy');
    const slide4 = await html2pptx('slide4.html', pptx);

    console.log('生成第 5 张幻灯片: 适用场景');
    const slide5 = await html2pptx('slide5.html', pptx);

    console.log('生成第 6 张幻灯片: 如何开始');
    const slide6 = await html2pptx('slide6.html', pptx);

    console.log('生成第 7 张幻灯片: 结束页');
    const slide7 = await html2pptx('slide7.html', pptx);

    // 保存为 PPTX 文件
    const outputPath = 'CODEBUDDY.pptx';
    await pptx.writeFile({ fileName: outputPath });

    console.log(`✅ PPT 生成成功: ${outputPath}`);
    console.log('📊 幻灯片数量: 7 张');
    console.log('📐 分辨率: 16:9 (1280 x 720)');
    console.log('🎨 背景色: #28B894 (Figma Green)');

  } catch (error) {
    console.error('❌ 生成 PPT 失败:', error);
    throw error;
  }
}

createPresentation().catch(error => {
  console.error('程序执行失败:', error);
  process.exit(1);
});
