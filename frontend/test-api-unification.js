// API统一测试脚本
// 在浏览器控制台中运行以验证API调用是否正常

console.log('=== API统一测试 ===');

import('./src/utils/api.js').then(module => {
  const api = module.default;
  console.log('✅ API客户端导入成功');

  // 测试1: 检查API客户端对象
  console.log('📦 API客户端对象:', api);
  console.log('🔧 API方法检查:');
  console.log('  - get:', typeof api.get === 'function');
  console.log('  - post:', typeof api.post === 'function');
  console.log('  - put:', typeof api.put === 'function');
  console.log('  - delete:', typeof api.delete === 'function');

  // 测试2: 测试工具函数
  console.log('\n🛠️ 工具函数测试:');
  console.log('  - getCurrentUser:', api.getCurrentUser());
  console.log('  - setAuthToken:', typeof api.setAuthToken === 'function');

  // 测试3: 测试公告列表API（模拟）
  console.log('\n🌐 API请求测试 (模拟):');
  console.log('  注意: 需要后端服务器运行才能测试实际请求');
  console.log('  使用以下命令进行测试:');
  console.log('    // 在浏览器控制台中:');
  console.log('    const testAPI = async () => {');
  console.log('      try {');
  console.log('        const result = await api.get("/announcements/list");');
  console.log('        console.log("✅ 成功:", result);');
  console.log('      } catch (err) {');
  console.log('        console.log("❌ 失败:", err.message);');
  console.log('      }');
  console.log('    };');
  console.log('    // testAPI();');

  console.log('\n✅ API统一测试完成！');

}).catch(err => {
  console.error('❌ API客户端导入失败:', err);
});

// 添加测试函数到window对象
window.testAPIConnection = async () => {
  try {
    console.log('🚀 开始测试API连接...');
    const api = (await import('./src/utils/api.js')).default;

    console.log('📍 测试地址:', '/announcements/list');

    const response = await api.get('/announcements/list');
    console.log('✅ 请求成功:', response);

    return {
      status: 'success',
      data: response
    };

  } catch (err) {
    console.error('❌ 请求失败:', err);
    return {
      status: 'error',
      error: err.message
    };
  }
};

console.log('\n💡 运行 window.testAPIConnection() 来测试API连接');
