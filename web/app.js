// RISC-V 模拟器 Web前端
let simulator = null;
let registers = new Array(32).fill(0);
let memory = new Array(256).fill(0);
let history = [];
let isRunning = false;
let speed = 50;

// 初始化
document.addEventListener('DOMContentLoaded', function() {
    initializeRegisters();
    initializeMemory();
});

function initializeRegisters() {
    const grid = document.getElementById('registerGrid');
    grid.innerHTML = '';
    
    const registerNames = [
        'zero', 'ra', 'sp', 'gp', 'tp', 't0', 't1', 't2',
        's0', 's1', 'a0', 'a1', 'a2', 'a3', 'a4', 'a5',
        'a6', 'a7', 's2', 's3', 's4', 's5', 's6', 's7',
        's8', 's9', 's10', 's11', 't3', 't4', 't5', 't6'
    ];
    
    for (let i = 0; i < 32; i++) {
        const item = document.createElement('div');
        item.className = 'register-item';
        item.id = `reg-${i}`;
        item.innerHTML = `
            <div class="register-name">x${i.toString().padStart(2, '0')} (${registerNames[i]})</div>
            <div class="register-value">0x00000000</div>
        `;
        grid.appendChild(item);
    }
}

function initializeMemory() {
    const container = document.getElementById('memoryContainer');
    container.innerHTML = '<div class="memory-grid" id="memoryGrid"></div>';
    const grid = document.getElementById('memoryGrid');
    
    for (let i = 0; i < 256; i++) {
        const cell = document.createElement('div');
        cell.className = 'memory-cell';
        cell.id = `mem-${i}`;
        cell.innerHTML = `<div class="memory-address">0x${i.toString(16).padStart(2, '0')}</div><div>00</div>`;
        grid.appendChild(cell);
    }
}

async function loadProgram() {
    const fileInput = document.getElementById('fileInput');
    const file = fileInput.files[0];
    
    if (!file) {
        alert('请选择一个文件');
        return;
    }
    
    const fileInfo = document.getElementById('fileInfo');
    fileInfo.textContent = `加载中: ${file.name} (${file.size} 字节)`;
    
    try {
        const arrayBuffer = await file.arrayBuffer();
        const bytes = new Uint8Array(arrayBuffer);
        
        // 发送到服务器加载
        const response = await fetch('/api/load', {
            method: 'POST',
            headers: { 'Content-Type': 'application/octet-stream' },
            body: bytes
        });
        
        if (response.ok) {
            fileInfo.textContent = `✓ 成功加载: ${file.name}`;
            fileInfo.style.background = '#e8f5e9';
            fileInfo.style.color = '#2e7d32';
            
            // 启用控制按钮
            document.getElementById('runBtn').disabled = false;
            document.getElementById('stepBtn').disabled = false;
            document.getElementById('resetBtn').disabled = false;
            
            // 重置状态
            await resetProgram();
        } else {
            throw new Error('加载失败');
        }
    } catch (error) {
        fileInfo.textContent = `✗ 加载失败: ${error.message}`;
        fileInfo.style.background = '#ffebee';
        fileInfo.style.color = '#c62828';
    }
}

async function runProgram() {
    if (isRunning) return;
    
    isRunning = true;
    document.getElementById('statusValue').textContent = '运行中...';
    
    try {
        const response = await fetch('/api/run', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ speed: speed })
        });
        
        const data = await response.json();
        
        updateDisplay(data);
        document.getElementById('statusValue').textContent = '执行完毕';
    } catch (error) {
        console.error('运行错误:', error);
        document.getElementById('statusValue').textContent = '错误';
    } finally {
        isRunning = false;
    }
}

async function stepProgram() {
    try {
        const response = await fetch('/api/step', { method: 'POST' });
        const data = await response.json();
        
        if (data.running) {
            updateDisplay(data);
            document.getElementById('statusValue').textContent = '单步执行';
        } else {
            document.getElementById('statusValue').textContent = '程序结束';
        }
    } catch (error) {
        console.error('单步错误:', error);
    }
}

async function resetProgram() {
    try {
        const response = await fetch('/api/reset', { method: 'POST' });
        const data = await response.json();
        
        if (data) {
            updateDisplay(data);
        }
        document.getElementById('statusValue').textContent = '已重置';
    } catch (error) {
        console.error('重置错误:', error);
    }
}

function updateDisplay(data) {
    // 更新PC和指令
    document.getElementById('pcValue').textContent = `0x${data.pc.toString(16).padStart(8, '0')}`;
    document.getElementById('instructionValue').textContent = `0x${data.instruction.toString(16).padStart(8, '0')}`;
    
    // 更新当前指令显示
    if (data.disassembly) {
        document.getElementById('instructionValue').title = data.disassembly;
        document.getElementById('instructionValue').textContent = data.disassembly;
    }
    
    // 更新寄存器
    if (data.registers) {
        const oldRegisters = [...registers];
        registers = data.registers;
        
        for (let i = 0; i < 32; i++) {
            const item = document.getElementById(`reg-${i}`);
            const valueElement = item.querySelector('.register-value');
            valueElement.textContent = `0x${registers[i].toString(16).padStart(8, '0')}`;
            
            // 高亮变化 - 保持高亮直到下次更新
            if (oldRegisters[i] !== registers[i]) {
                item.classList.add('changed');
                // 移除之前的定时器
                if (item.highlightTimer) {
                    clearTimeout(item.highlightTimer);
                }
                // 设置新的定时器，在下次更新时清除
                item.highlightTimer = setTimeout(() => {
                    item.classList.remove('changed');
                    item.highlightTimer = null;
                }, 2000); // 延长到2秒
            }
        }
    }
    
    // 更新内存
    if (data.memory) {
        const oldMemory = [...memory];
        memory = data.memory;
        
        // 清除所有内存高亮
        for (let i = 0; i < 256; i++) {
            const cell = document.getElementById(`mem-${i}`);
            if (cell) {
                cell.classList.remove('pc-highlight', 'changed');
            }
        }
        
        // 高亮PC指向的内存位置
        const pc = data.pc;
        if (pc < 256) {
            const pcCell = document.getElementById(`mem-${pc}`);
            if (pcCell) {
                pcCell.classList.add('pc-highlight');
            }
        }
        
        for (let i = 0; i < Math.min(memory.length, 256); i++) {
            const cell = document.getElementById(`mem-${i}`);
            const valueElement = cell.querySelector('div:last-child');
            valueElement.textContent = memory[i].toString(16).padStart(2, '0');
            
            // 高亮变化
            if (oldMemory[i] !== memory[i]) {
                cell.classList.add('changed');
                setTimeout(() => cell.classList.remove('changed'), 1000);
            }
        }
    }
    
    // 更新历史
    if (data.history) {
        history = data.history;
        const container = document.getElementById('historyContainer');
        container.innerHTML = '';
        
        history.slice(-20).forEach(item => {
            const historyItem = document.createElement('div');
            historyItem.className = 'history-item';
            const disasm = item.disassembly || `指令 ${item.instruction ? '0x' + item.instruction.toString(16).padStart(8, '0') : 'unknown'}`;
            historyItem.textContent = `PC: 0x${item.pc.toString(16).padStart(8, '0')} - ${disasm}`;
            container.appendChild(historyItem);
        });
        
        container.scrollTop = container.scrollHeight;
    }
}

function updateSpeed() {
    const slider = document.getElementById('speedSlider');
    speed = parseInt(slider.value);
    document.getElementById('speedValue').textContent = speed;
}

// 汇编器功能
function showAssembler() {
    document.getElementById('assemblerModal').style.display = 'block';
}

function hideAssembler() {
    document.getElementById('assemblerModal').style.display = 'none';
}

function loadExample() {
    const exampleCode = `.section .text
.globl _start
_start:
    # 基本算术指令测试
    li x1, 10        # x1 = 10
    li x2, 20        # x2 = 20
    
    # 加法
    add x3, x1, x2   # x3 = 30
    
    # 减法
    sub x4, x2, x1   # x4 = 10
    
    # 逻辑运算
    and x5, x1, x2   # x5 = 0
    or  x6, x1, x2   # x6 = 30
    xor x7, x1, x2   # x7 = 30
    
    # 移位运算
    sll x8, x1, x1   # x8 = 10 << 10
    srl x9, x2, x1   # x9 = 20 >> 10
    
    # 比较
    slt x10, x1, x2  # x10 = 1 (10 < 20)
    
    # 立即数运算测试
    addi x11, x1, 5   # x11 = 15
    andi x12, x1, 3   # x12 = 2
    ori  x13, x1, 3   # x13 = 11
    xori x14, x1, 3   # x14 = 9
    
    # 内存访问测试
    lui x15, 0x1000   # x15 = 0x1000000
    sw x3, 0(x15)    # 存储 x3 (30) 到内存
    lw x16, 0(x15)   # x16 = 30
    
    # 分支指令测试
    beq x1, x2, end  # 不跳转 (10 != 20)
    bne x1, x2, label1  # 跳转到 label1
    
label1:
    blt x1, x2, label2  # 跳转到 label2
    
label2:
    # 跳转指令测试
    jal x17, label3   # 跳转到 label3，保存返回地址到 x17
    
label3:
    # 结束程序
    ecall             # 系统调用，终止程序

end:
    ecall             # 程序结束`;
    
    document.getElementById('assemblyCode').value = exampleCode;
}

function clearCode() {
    document.getElementById('assemblyCode').value = '';
    document.getElementById('assemblyResult').innerHTML = '';
    document.getElementById('assemblyResult').className = 'assembly-result';
}

async function assembleCode() {
    const code = document.getElementById('assemblyCode').value;
    const resultDiv = document.getElementById('assemblyResult');
    
    if (!code.trim()) {
        resultDiv.innerHTML = '请输入汇编代码';
        resultDiv.className = 'assembly-result error';
        return;
    }
    
    try {
        resultDiv.innerHTML = '正在汇编...';
        resultDiv.className = 'assembly-result';
        
        const response = await fetch('/api/assemble', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ code: code })
        });
        
        if (response.ok) {
            const result = await response.json();
            resultDiv.innerHTML = `✅ 汇编成功！\n\n生成 ${result.message}\n\n程序已加载到模拟器中，可以开始执行。`;
            resultDiv.className = 'assembly-result success';
            
            // 更新主界面状态
            updateDisplay(result);
            
            // 启用控制按钮
            document.getElementById('runBtn').disabled = false;
            document.getElementById('stepBtn').disabled = false;
            document.getElementById('resetBtn').disabled = false;
            
        } else {
            const error = await response.text();
            resultDiv.innerHTML = `❌ 汇编失败：\n${error}`;
            resultDiv.className = 'assembly-result error';
        }
        
    } catch (error) {
        resultDiv.innerHTML = `❌ 汇编错误：\n${error.message}`;
        resultDiv.className = 'assembly-result error';
    }
}

// 点击模态框外部关闭
window.onclick = function(event) {
    const modal = document.getElementById('assemblerModal');
    if (event.target === modal) {
        hideAssembler();
    }
}

