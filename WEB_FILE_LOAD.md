# Web界面文件加载指南

## 📁 应该选择什么文件？

在Web界面的"加载程序"一栏，你应该选择 **`.bin` 文件**（RISC-V二进制文件）。

---

## 📍 具体文件路径示例

### 示例1：使用项目自带的测试文件

**文件路径：**
```
C:\Users\ljz\Desktop\riscv-simulator\test-project\bin\test.bin
```

**操作步骤：**
1. 点击"选择文件"按钮
2. 导航到：`C:\Users\ljz\Desktop\riscv-simulator\test-project\bin\`
3. 选择 `test.bin`
4. 点击"打开"
5. 点击"加载程序"按钮

### 示例2：自己生成的测试文件

如果你使用 `generate_test.py` 生成文件，路径也是：
```
C:\Users\ljz\Desktop\riscv-simulator\test-project\bin\test.bin
```

---

## 🔧 如何生成.bin文件

### 方法1：使用Python脚本（推荐）

```powershell
cd C:\Users\ljz\Desktop\riscv-simulator\test-project
python generate_test.py
```

这会生成 `bin/test.bin` 文件（56字节，14条指令）

### 方法2：编译汇编文件

如果你有RISC-V工具链：

```bash
# 编译汇编文件
riscv64-unknown-elf-as -march=rv32i -mabi=ilp32 -o test.o bin/test.s
riscv64-unknown-elf-ld -m elf32lriscv -Ttext=0x0 -o test.elf test.o
riscv64-unknown-elf-objcopy -O binary test.elf test.bin
```

---

## 📋 完整操作流程

### 第1步：确保有.bin文件

```powershell
# 检查文件是否存在
cd C:\Users\ljz\Desktop\riscv-simulator\test-project\bin
dir test.bin
```

如果不存在，运行：
```powershell
cd C:\Users\ljz\Desktop\riscv-simulator\test-project
python generate_test.py
```

### 第2步：启动Web服务器

```powershell
cd C:\Users\ljz\Desktop\riscv-simulator\test-project\web
python server.py
```

### 第3步：打开浏览器

访问：http://localhost:8080

### 第4步：加载文件

1. **点击"选择文件"按钮**
   - 会弹出文件选择对话框

2. **导航到bin目录**
   - 路径：`C:\Users\ljz\Desktop\riscv-simulator\test-project\bin\`

3. **选择test.bin文件**
   - 文件名：`test.bin`
   - 文件大小：56字节

4. **点击"打开"**

5. **点击"加载程序"按钮**
   - 会显示：`✓ 成功加载: test.bin`

### 第5步：运行程序

- 点击"⏭ 单步"逐条执行
- 或点击"▶ 运行"连续执行

---

## 🎯 文件类型说明

### ✅ 正确的文件类型

| 文件类型 | 扩展名 | 说明 | 示例 |
|---------|--------|------|------|
| 二进制文件 | `.bin` | RISC-V机器码 | `test.bin` |
| ELF文件 | `.elf` | 可执行文件 | `test.elf` |

### ❌ 错误的文件类型

| 文件类型 | 扩展名 | 为什么不能用 |
|---------|--------|-------------|
| 汇编文件 | `.s` | 需要先编译 |
| 目标文件 | `.o` | 需要链接 |
| 文本文件 | `.txt` | 不是二进制格式 |

---

## 📸 操作截图说明

### 文件选择对话框

```
文件选择对话框
├── 地址栏: C:\Users\ljz\Desktop\riscv-simulator\test-project\bin
├── 文件名: test.bin
├── 文件类型: 二进制文件 (*.bin)
└── 按钮: [打开] [取消]
```

### Web界面显示

```
加载程序
├── [选择文件] test.bin
├── [加载程序] 按钮
└── 状态: ✓ 成功加载: test.bin (56 字节)
```

---

## 🔍 常见问题

### Q1: 找不到test.bin文件？

**解决方法：**
```powershell
cd C:\Users\ljz\Desktop\riscv-simulator\test-project
python generate_test.py
```

### Q2: 文件选择对话框显示什么？

应该显示：
- 文件名：`test.bin`
- 文件大小：56字节
- 文件类型：BIN文件

### Q3: 可以选择.s文件吗？

**不可以！** `.s` 是汇编源文件，需要先编译成 `.bin` 文件。

### Q4: 文件路径太长怎么办？

**快捷方式：**
1. 打开文件资源管理器
2. 导航到 `test-project\bin` 目录
3. 拖拽 `test.bin` 到浏览器窗口

### Q5: 加载后没有反应？

检查：
- [ ] 文件是否正确选择
- [ ] 是否点击了"加载程序"按钮
- [ ] 查看状态信息是否显示成功

---

## 📝 完整示例

### 示例：加载test.bin文件

```powershell
# 1. 生成测试文件
cd C:\Users\ljz\Desktop\riscv-simulator\test-project
python generate_test.py

# 输出：
# ✓ 成功生成测试程序: bin/test.bin
# ✓ 程序大小: 56 字节

# 2. 启动Web服务器
cd web
python server.py

# 3. 浏览器访问 http://localhost:8080

# 4. 在Web界面中：
#    - 点击"选择文件"
#    - 选择: C:\Users\ljz\Desktop\riscv-simulator\test-project\bin\test.bin
#    - 点击"打开"
#    - 点击"加载程序"
#    - 显示: ✓ 成功加载: test.bin

# 5. 运行程序
#    - 点击"单步"执行指令
#    - 观察寄存器变化
```

---

## ✅ 检查清单

加载文件前：
- [ ] test.bin文件存在
- [ ] Web服务器已启动
- [ ] 浏览器已打开

加载文件时：
- [ ] 选择的是.bin文件
- [ ] 文件路径正确
- [ ] 点击了"加载程序"按钮

加载文件后：
- [ ] 显示成功消息
- [ ] 控制按钮已启用
- [ ] 可以运行程序

---

## 🎓 总结

**应该选择的文件：**
- ✅ `test.bin` - RISC-V二进制文件
- ✅ 路径：`C:\Users\ljz\Desktop\riscv-simulator\test-project\bin\test.bin`
- ✅ 大小：56字节

**操作步骤：**
1. 点击"选择文件"
2. 导航到bin目录
3. 选择test.bin
4. 点击"打开"
5. 点击"加载程序"

**生成文件：**
```powershell
python generate_test.py
```

祝你使用愉快！🚀

