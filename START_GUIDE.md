# RISC-V 模拟器 - 完整启动指南

## 📋 目录
1. [环境检查](#环境检查)
2. [后端启动步骤](#后端启动步骤)
3. [前端启动步骤](#前端启动步骤)
4. [完整示例](#完整示例)
5. [常见问题](#常见问题)

---

## 🔍 环境检查

### 检查Python（用于前端）
```powershell
python --version
```
应该显示 Python 3.x

### 检查CMake（用于编译后端）
```powershell
cmake --version
```
如果没有安装，下载：https://cmake.org/download/

### 检查C++编译器
```powershell
# 检查MSVC
cl

# 或检查MinGW
gcc --version
```

---

## 🔧 后端启动步骤（C++模拟器）

### 第1步：生成测试程序

```powershell
# 进入项目目录
cd C:\Users\ljz\Desktop\riscv-simulator\test-project

# 运行生成脚本
python generate_test.py
```

**输出示例：**
```
=== RISC-V 测试程序生成器 ===

✓ 成功生成测试程序: bin/test.bin
✓ 程序大小: 56 字节
✓ 包含 14 条指令
```

### 第2步：编译C++项目

```powershell
# 进入构建目录
cd build

# 配置CMake（选择你的编译器）
cmake .. -G "Visual Studio 17 2022" -A x64
# 或者
cmake .. -G "MinGW Makefiles"

# 编译项目
cmake --build . --config Release
```

**编译成功标志：**
```
[100%] Built target riscv_sim
```

### 第3步：运行后端（命令行模式）

```powershell
# 返回test-project目录
cd ..

# 运行模拟器
.\bin\riscv_sim.exe bin\test.bin
```

**输出示例：**
```
========== RISC-V 模拟器 ==========
已加载程序: bin/test.bin
程序大小: 56 字节
===================================

请选择运行模式:
1. 连续运行（全速执行）
2. 单步执行（逐条指令）
请输入选项 (1/2):
```

---

## 🌐 前端启动步骤（Web界面）

### 第1步：启动Web服务器

**方法A：使用批处理文件（推荐）**
```powershell
cd C:\Users\ljz\Desktop\riscv-simulator\test-project\web
.\start.bat
```

**方法B：手动启动**
```powershell
cd C:\Users\ljz\Desktop\riscv-simulator\test-project\web
python server.py
```

**输出示例：**
```
=== RISC-V 模拟器 Web服务器 ===
服务器启动在: http://localhost:8080
按 Ctrl+C 停止服务器
```

### 第2步：打开浏览器

访问：**http://localhost:8080**

你会看到一个现代化的Web界面！

### 第3步：使用Web界面

1. **加载程序**
   - 点击"选择文件"按钮
   - 选择 `test.bin` 文件
   - 点击"加载程序"

2. **运行程序**
   - 点击"⏭ 单步"逐条执行
   - 或点击"▶ 运行"连续执行
   - 调整速度滑块控制执行速度

3. **观察结果**
   - 查看寄存器变化（红色闪烁）
   - 查看内存内容
   - 查看指令历史

---

## 🎯 完整示例（从头开始）

### 示例1：命令行模式（后端）

```powershell
# 1. 进入项目目录
cd C:\Users\ljz\Desktop\riscv-simulator\test-project

# 2. 生成测试文件
python generate_test.py

# 3. 编译项目（如果还没编译）
cd build
cmake ..
cmake --build . --config Release
cd ..

# 4. 运行模拟器
.\bin\riscv_sim.exe bin\test.bin

# 5. 选择模式（输入1或2）
# 输入 2 进入单步模式
# 按Enter执行下一条指令
# 输入 q 退出
```

### 示例2：Web界面模式（前端）

```powershell
# 1. 进入项目目录
cd C:\Users\ljz\Desktop\riscv-simulator\test-project

# 2. 生成测试文件（如果还没有）
python generate_test.py

# 3. 启动Web服务器
cd web
python server.py

# 4. 浏览器自动打开（或手动访问 http://localhost:8080）

# 5. 在Web界面中：
#    - 点击"选择文件"
#    - 选择 bin\test.bin
#    - 点击"加载程序"
#    - 点击"单步"执行指令
#    - 观察寄存器变化
```

---

## 📊 两种模式对比

### 命令行模式（后端）

**优点：**
- ✅ 简单直接
- ✅ 无需额外依赖
- ✅ 快速执行
- ✅ 适合调试

**使用场景：**
- 快速测试程序
- 学习RISC-V指令
- 调试程序逻辑

**启动命令：**
```powershell
.\bin\riscv_sim.exe bin\test.bin
```

### Web界面模式（前端）

**优点：**
- ✅ 现代化界面
- ✅ 可视化显示
- ✅ 实时更新
- ✅ 易于使用

**使用场景：**
- 演示和教学
- 可视化调试
- 用户体验

**启动命令：**
```powershell
cd web
python server.py
```

---

## 🔄 同时运行后端和前端

### 方案：两个终端窗口

**终端1：运行后端**
```powershell
cd C:\Users\ljz\Desktop\riscv-simulator\test-project
.\bin\riscv_sim.exe bin\test.bin
```

**终端2：运行前端**
```powershell
cd C:\Users\ljz\Desktop\riscv-simulator\test-project\web
python server.py
```

**浏览器：**
访问 http://localhost:8080

---

## ⚠️ 常见问题

### Q1: Python未找到
```powershell
# 尝试使用py命令
py generate_test.py
py server.py
```

### Q2: CMake未找到
- 下载安装：https://cmake.org/download/
- 安装时勾选"Add CMake to system PATH"
- 重启命令行窗口

### Q3: 编译失败
```powershell
# 清理并重新编译
cd build
cmake ..
cmake --build . --config Release --clean-first
```

### Q4: 端口8080被占用
```powershell
# 修改server.py中的端口号
PORT = 8081  # 改为其他端口
```

### Q5: 找不到test.bin
```powershell
# 重新生成
python generate_test.py
```

---

## 📝 快速参考

### 后端（C++）
```powershell
# 生成测试文件
python generate_test.py

# 编译
cd build
cmake ..
cmake --build . --config Release
cd ..

# 运行
.\bin\riscv_sim.exe bin\test.bin
```

### 前端（Web）
```powershell
# 启动服务器
cd web
python server.py

# 访问
http://localhost:8080
```

---

## 🎓 学习路径

### 第1步：理解后端
1. 阅读 `src/cpu.cpp` 了解指令执行
2. 阅读 `src/memory.cpp` 了解内存系统
3. 运行命令行模式观察输出

### 第2步：使用前端
1. 启动Web服务器
2. 加载测试程序
3. 单步执行观察变化

### 第3步：扩展功能
1. 修改测试程序
2. 添加新指令
3. 改进界面

---

## 📚 相关文档

- `README.md` - 项目说明
- `COMPLETE_GUIDE.md` - 完整指南
- `WEB_GUIDE.md` - Web前端指南
- `RUN_GUIDE.md` - 运行指南

---

## ✅ 检查清单

启动前检查：
- [ ] Python已安装
- [ ] CMake已安装
- [ ] C++编译器已安装
- [ ] test.bin文件存在

启动后端：
- [ ] 生成测试文件
- [ ] 编译成功
- [ ] 运行正常

启动前端：
- [ ] Web服务器启动
- [ ] 浏览器能访问
- [ ] 界面显示正常

---

祝您使用愉快！🚀

