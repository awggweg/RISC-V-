# 🚀 RISC-V 模拟器 - 快速启动指南

## 最简单的方式：一键启动

双击运行 `start.bat` 文件，然后选择运行模式！

---

## 📋 详细步骤

### 方式1：命令行模式（后端）

#### 步骤1：生成测试文件
```powershell
cd C:\Users\ljz\Desktop\riscv-simulator\test-project
python generate_test.py
```

#### 步骤2：编译项目（首次需要）
```powershell
cd build
cmake ..
cmake --build . --config Release
cd ..
```

#### 步骤3：运行模拟器
```powershell
.\bin\riscv_sim.exe bin\test.bin
```

#### 步骤4：选择模式
- 输入 `1` - 连续运行
- 输入 `2` - 单步执行

---

### 方式2：Web界面模式（前端）

#### 步骤1：启动Web服务器
```powershell
cd C:\Users\ljz\Desktop\riscv-simulator\test-project\web
python server.py
```

#### 步骤2：打开浏览器
访问：**http://localhost:8080**

#### 步骤3：使用界面
1. 点击"选择文件"
2. 选择 `test.bin`
3. 点击"加载程序"
4. 点击"单步"执行

---

## 🎯 快速命令参考

### 后端（命令行）
```powershell
# 完整流程
cd C:\Users\ljz\Desktop\riscv-simulator\test-project
python generate_test.py
.\bin\riscv_sim.exe bin\test.bin
```

### 前端（Web界面）
```powershell
cd C:\Users\ljz\Desktop\riscv-simulator\test-project\web
python server.py
```

---

## ⚡ 最快速启动（推荐）

### 方法1：使用批处理文件
```powershell
cd C:\Users\ljz\Desktop\riscv-simulator\test-project
.\start.bat
```

### 方法2：手动命令

**命令行模式：**
```powershell
cd C:\Users\ljz\Desktop\riscv-simulator\test-project
.\bin\riscv_sim.exe bin\test.bin
```

**Web界面模式：**
```powershell
cd C:\Users\ljz\Desktop\riscv-simulator\test-project\web
python server.py
```

---

## 📊 两种模式对比

| 特性 | 命令行模式 | Web界面模式 |
|------|-----------|------------|
| 启动速度 | ⚡ 快 | 🐢 稍慢 |
| 界面 | 📝 文本 | 🎨 图形 |
| 依赖 | ✅ 无 | Python |
| 适合 | 调试、学习 | 演示、教学 |

---

## ✅ 检查清单

启动前：
- [ ] Python已安装
- [ ] test.bin文件存在
- [ ] 编译成功（首次需要）

启动后端：
- [ ] 运行 `.\bin\riscv_sim.exe bin\test.bin`
- [ ] 选择运行模式
- [ ] 观察输出

启动前端：
- [ ] 运行 `python server.py`
- [ ] 浏览器访问 http://localhost:8080
- [ ] 加载文件并运行

---

## 🆘 遇到问题？

### Python未找到
```powershell
# 尝试
py generate_test.py
py server.py
```

### 端口被占用
修改 `web/server.py` 中的端口号

### 找不到文件
重新生成：`python generate_test.py`

---

## 📚 详细文档

- `START_GUIDE.md` - 完整启动指南
- `README.md` - 项目说明
- `WEB_GUIDE.md` - Web界面指南

---

## 🎉 开始使用

现在选择一种方式启动吧！

1. **快速开始**：双击 `start.bat`
2. **命令行**：`.\bin\riscv_sim.exe bin\test.bin`
3. **Web界面**：`cd web && python server.py`

祝你使用愉快！🚀

