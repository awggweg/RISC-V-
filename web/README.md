# RISC-V 模拟器 Web前端使用说明

## 🎯 快速开始

### 方法1：使用批处理文件（Windows）
双击运行 `start.bat` 文件

### 方法2：手动启动（跨平台）
```bash
cd web
python server.py
```

然后在浏览器中访问：http://localhost:8080

---

## 📋 功能说明

### Web界面功能

1. **文件加载**
   - 点击"选择文件"按钮
   - 选择RISC-V二进制文件(.bin)
   - 点击"加载程序"按钮

2. **运行控制**
   - **▶ 运行**：连续执行所有指令
   - **⏭ 单步**：逐条执行指令
   - **⟳ 重置**：重置模拟器状态
   - **速度控制**：调整执行速度（1-200ms）

3. **实时显示**
   - **寄存器状态**：32个寄存器的实时值
   - **内存内容**：内存的前256字节
   - **指令历史**：最近执行的指令
   - **PC和指令**：当前程序计数器和指令

### 特点

- ✅ 无需安装Qt
- ✅ 现代化的Web界面
- ✅ 实时状态更新
- ✅ 变化高亮显示
- ✅ 响应式设计
- ✅ 跨平台支持

---

## 🔧 与C++后端集成

### 方案1：文件通信（推荐）

Web服务器通过JSON文件与C++模拟器通信：

```json
// request.json
{
  "action": "step",
  "speed": 50
}

// response.json
{
  "pc": 4096,
  "instruction": 17301523,
  "registers": [0, 10, 20, ...],
  "memory": [0, 0, 0, ...],
  "running": true
}
```

### 方案2：进程通信

Web服务器通过命令行调用C++程序：

```python
result = subprocess.run(['riscv_sim.exe', '--step'], 
                        capture_output=True, 
                        text=True)
```

---

## 📝 当前状态

⚠️ **注意**：当前Web服务器提供模拟数据用于演示界面。

要完全集成C++模拟器，需要：
1. 修改`server.py`中的`call_simulator()`方法
2. 实现C++程序的API接口
3. 或者使用文件通信方式

---

## 🚀 未来改进

- [ ] 完整的C++后端集成
- [ ] 指令反汇编显示
- [ ] 断点功能
- [ ] 性能统计
- [ ] 代码编辑器集成
- [ ] 多主题支持

---

## 💡 使用提示

1. 先运行C++模拟器生成测试文件：
   ```bash
   python ../generate_test.py
   ```

2. 然后启动Web服务器：
   ```bash
   cd web
   python server.py
   ```

3. 在浏览器中加载test.bin文件

---

## 📚 相关文档

- `README.md` - 项目说明
- `COMPLETE_GUIDE.md` - 完整指南
- `../src/main.cpp` - C++后端

