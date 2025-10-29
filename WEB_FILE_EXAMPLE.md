# Web界面文件加载 - 图文说明

## 🎯 一句话答案

**选择文件：`test.bin`**  
**文件路径：`C:\Users\ljz\Desktop\riscv-simulator\test-project\bin\test.bin`**

---

## 📍 详细说明

### 文件位置

```
C:\Users\ljz\Desktop\riscv-simulator\test-project\
└── bin\
    └── test.bin  ← 选择这个文件！
```

### 文件信息

- **文件名**：`test.bin`
- **文件大小**：56字节
- **文件类型**：RISC-V二进制文件
- **包含指令**：14条RISC-V指令

---

## 🖱️ 操作步骤

### 第1步：打开文件选择对话框

在Web界面中点击 **"选择文件"** 按钮

### 第2步：导航到正确目录

在文件选择对话框中：

```
当前目录显示：C:\Users\ljz\Desktop\riscv-simulator\test-project\bin
```

如果没有显示这个目录，需要：
1. 点击地址栏
2. 输入或导航到：`C:\Users\ljz\Desktop\riscv-simulator\test-project\bin`

### 第3步：选择文件

找到并选择：
- 📄 `test.bin` (56字节)

### 第4步：确认加载

1. 点击"打开"按钮
2. 点击"加载程序"按钮
3. 应该显示：`✓ 成功加载: test.bin`

---

## 💡 如果文件不存在？

### 快速生成方法：

```powershell
# 打开命令行
cd C:\Users\ljz\Desktop\riscv-simulator\test-project
python generate_test.py
```

**输出：**
```
=== RISC-V 测试程序生成器 ===

✓ 成功生成测试程序: bin/test.bin
✓ 程序大小: 56 字节
✓ 包含 14 条指令
```

---

## 🎬 完整操作示例

### 场景：首次使用Web界面

**第1步：生成测试文件**
```powershell
C:\Users\ljz\Desktop\riscv-simulator\test-project> python generate_test.py
```

**第2步：启动Web服务器**
```powershell
C:\Users\ljz\Desktop\riscv-simulator\test-project> cd web
C:\Users\ljz\Desktop\riscv-simulator\test-project\web> python server.py
```

**第3步：打开浏览器**
访问：http://localhost:8080

**第4步：在Web界面中加载文件**

1. 点击"选择文件"按钮
2. 文件选择对话框打开
3. 导航到：`C:\Users\ljz\Desktop\riscv-simulator\test-project\bin`
4. 选择：`test.bin`
5. 点击"打开"
6. 点击"加载程序"
7. 看到：`✓ 成功加载: test.bin (56 字节)`

**第5步：运行程序**
- 点击"⏭ 单步"按钮执行指令
- 观察寄存器变化

---

## 📋 文件类型对比

### ✅ 可以选择的文件

| 文件 | 扩展名 | 大小 | 用途 |
|------|--------|------|------|
| test.bin | .bin | 56字节 | ✅ 选择这个 |
| program.bin | .bin | 可变 | ✅ 也可以 |

### ❌ 不能选择的文件

| 文件 | 扩展名 | 为什么不行 |
|------|--------|-----------|
| test.s | .s | 汇编源文件，需要编译 |
| test.o | .o | 目标文件，需要链接 |
| test.elf | .elf | ELF文件，需要转换 |

---

## 🔍 常见错误

### 错误1：找不到文件

**现象：** 文件选择对话框中没有test.bin

**解决：**
```powershell
cd C:\Users\ljz\Desktop\riscv-simulator\test-project
python generate_test.py
```

### 错误2：选择了.s文件

**现象：** 选择了test.s文件，无法加载

**原因：** .s是汇编源文件，不是二进制文件

**解决：** 必须选择.bin文件

### 错误3：文件路径不对

**现象：** 在其他目录中查找文件

**解决：** 导航到正确的目录：
```
C:\Users\ljz\Desktop\riscv-simulator\test-project\bin
```

---

## ✅ 成功标志

加载成功后，Web界面应该显示：

```
加载程序
├── 文件名: test.bin
├── 文件大小: 56 字节
└── 状态: ✓ 成功加载: test.bin
```

并且控制按钮应该启用：
- ▶ 运行 [可用]
- ⏭ 单步 [可用]
- ⟳ 重置 [可用]

---

## 📚 相关文档

- `WEB_FILE_LOAD.md` - 文件加载详细说明
- `QUICK_START.md` - 快速开始
- `README.md` - 项目说明

---

## 🎓 总结

**问题：选择什么文件？**

**答案：选择 `test.bin` 文件**

**路径：**
```
C:\Users\ljz\Desktop\riscv-simulator\test-project\bin\test.bin
```

**如果不存在，运行：**
```powershell
python generate_test.py
```

**然后在Web界面中：**
1. 点击"选择文件"
2. 导航到bin目录
3. 选择test.bin
4. 点击"打开"
5. 点击"加载程序"

完成！🎉

