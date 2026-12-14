# MiniCC 开发手册

## 01  项目目标与验收标准

用 Python 编写一个能处理 C 语言子集的编译器。第一阶段让一段 C 源码在 Windows x64 上运行，随后逐步增加表达式、局部变量和控制流。每一步都保留一个可以运行的版本。

### 第一个可交付版本 M0 · 已实现

```c
int main(void) {
    return 42;
}
```

输入是一个 UTF-8 编码的 .c 文件，仅允许上面的函数结构。可以改变空白和返回值。返回值范围为 0 到 2147483647，除 0 本身外不能有前导零。暂不接受负数、注释和表达式。

Python 识别源码并输出 GNU 格式的 x86-64 汇编。MinGW GCC 调用汇编器和链接器生成 .exe。把 .s 文件交给 GCC，才能验证自己写的编译器。直接传 .c 会绕过 MiniCC。

### 第一版 v0.1 · 计划范围

- 必须支持一个 main 函数、32 位 int、四则运算、括号、一元正负号、局部变量声明与赋值、比较、语句块、if/else、while 和 return。
- 诊断应包含文件、行、列和原因。编译成功返回 0，失败返回非零并写入标准错误。失败后停止构建，避免执行上次生成的程序。
- 暂缓实现预处理、指针、数组、浮点数、结构体、函数调用及优化。只验证结果在有符号 32 位范围内且行为有定义的用例。

### 完成条件

每项功能至少有一个成功样例和一个错误样例。全部自动化测试通过。按第 3 节在干净环境重建示例，用第 4 节的方法比较退出码。最后在 GitHub 上检查提交及文档。

阅读顺序　02 环境与调试 / 03 首次构建 / 04 编译器开发 / 05 首次推送 / 06 日常协作

## 02  在 Windows 配置 VS Code

### 1　确认工具

打开 PowerShell。以下命令都从项目根目录执行。本机已检测到 Python 3.12.4、Git 2.54、VS Code 的 Python 和 Python Debugger 扩展，以及 64 位 MinGW GCC。

```powershell
Set-Location D:\works\MiniCC
python --version
git --version
gcc -dumpmachine
code .
```

最后一条命令打开项目。目标平台应显示 x86_64-w64-mingw32。若命令找不到，用 Get-Command gcc 等命令定位程序，检查对应工具的 bin 目录是否已加入 PATH，再重新打开终端。

### 2　选择独立解释器

本机已经创建 .venv。以后从 GitHub 克隆项目时，在新目录执行下面第一行创建环境。其余命令可以直接运行。MiniCC 只依赖 Python 标准库。

```powershell
python -m venv .venv
$python = ".\.venv\Scripts\python.exe"
& $python -c "import sys; print(sys.executable)"
```

按 Ctrl+Shift+P，运行 Python: Select Interpreter，选中项目中的 .venv。若列表中没有它，手动输入上面打印的路径。每次新开 PowerShell 都要重新设置 $python。直接指定解释器无需运行激活脚本。

### 3　认识文件并打断点

- examples/answer.c 是输入。minicc/__main__.py 负责读取参数、编译并写出文件。__init__.py 标记 Python 包。
- tests/test_compiler.py 检查合法常量与错误输入。build/ 存放生成物，.gitignore 排除了生成物和虚拟环境。
- 打开 __main__.py，在 value = int(match[1]) 左侧单击。按 F5 运行 .vscode/launch.json 中的 MiniCC 配置。按 F10 查看 value 变成 42，再按 F5 继续。

## 03  从 C 文件到 Windows 程序

### 1　先验证编译器

在 VS Code 的“终端”菜单中新建 PowerShell，逐行执行。只有上一条成功才继续。测试报告应为两组测试通过，编译器成功时没有额外输出。

```powershell
Set-Location D:\works\MiniCC
$python = ".\.venv\Scripts\python.exe"
& $python -m unittest discover -s tests -v
& $python -m minicc examples/answer.c -o build/answer.s
Get-Content build/answer.s
```

### 2　读懂生成的汇编

```asm
.text
.globl main
main:
    movl $42, %eax
    ret
```

.text 选择代码段，.globl 让链接器能找到 main。movl 把立即数 42 写入整数返回寄存器 EAX，ret 把控制权交还调用方。这个例子没有调用其他函数，也没有局部变量。

### 3　链接并运行

```powershell
gcc build/answer.s -o build/answer.exe
.\build\answer.exe
$LASTEXITCODE
```

屏幕上应看到 42。程序没有调用 printf，PowerShell 的最后一行读取的是进程退出码。务必在运行其他外部程序之前读取它。

### 4　自己改两次

把 42 换成 7 并保存，重新编译、链接、运行，应得到 7。再删掉分号并保存，只运行编译命令，应看到 expected 提示，退出码为 2。旧的 .s 和 .exe 可能还在，不能用来判断本次结果。最后恢复原文件并重新构建。

## 04  从常量走向表达式和控制流

### M1　把源码拆成词法单元

先写 tests/test_lexer.py，再建 minicc/lexer.py。定义 Token(kind, text, line, column)，位置从 1 开始。逐字符读取，跳过空白，连续数字组成一个整数，先读完整标识符再判断关键字。最后追加 EOF。遇到非法字符立即报告位置。

```text
return 12 + 3;
RETURN("return") INT("12") PLUS("+") INT("3") SEMI(";") EOF
```

先测 12 能否保持为一个整数、returnx 是否是标识符、第二行的 @ 能否定位。通过后用词法单元替换 M0 的整段正则匹配，保留原有测试。

### M2　构建抽象语法树并输出汇编

在 parser.py 中用递归下降实现下列规则。每层循环向左合并节点。ast_nodes.py 定义 Number、Unary、Binary、Return 等节点，codegen.py 递归生成汇编。

```text
expr    = term { ("+" | "-") term }
term    = unary { ("*" | "/") unary }
unary   = ("+" | "-") unary | primary
primary = INTEGER | "(" expr ")"
```

先算左边，保存中间值，再算右边，保持减法和除法的操作数顺序。验收 2+3*4 得 14，(2+3)*4 得 20，8-3-2 得 3。缺右括号时指出位置。禁止使用 Python eval 执行输入。

### M3 至 M5　逐项扩展

- M3 在 sema.py 维护作用域栈，为局部变量分配栈槽。验证 int x=3; x=x+4; return x; 得 7。同层重复声明、未声明使用应报错。
- M4 为比较和分支分配唯一标签。先测 if 的两个分支，再用 while 累加 1 到 5，应得 15。循环测试设置超时。
- M5 为每个合法样例另用 gcc examples/answer.c -o build/ref.exe 等命令生成参考程序。分别运行并记录退出码，自动比较。排除除零、溢出等未定义行为。每个里程碑独立提交。

## 05  首次把本地仓库推送到 GitHub

### 1　设置提交身份

当前目录已执行 git init -b main。全新空目录才需要初始化。把下方两个中文占位值替换为自己的信息。可在 GitHub 的 Settings → Emails 复制隐私邮箱。这里的身份只记录在本仓库的配置里，用于署名，登录另行完成。

```powershell
git config --local user.name "你的署名"
git config --local user.email "你的提交邮箱"
git status -sb
```

### 2　检查并创建首次提交

```powershell
git add .gitignore .vscode/launch.json minicc examples tests
git add README.md output/pdf/MiniCC.pdf
git diff --cached --stat
git commit -m "feat: compile a constant return on Windows x64"
git log -1 --oneline
```

提交前确认清单里没有 .venv、build、密码或令牌。git add 选择本次要保存的改动，git commit 把快照写入本地历史。此时 GitHub 上还没有这些文件。

### 3　创建空仓库并推送

登录 https://github.com/new，选择自己的账号，仓库名填 MiniCC。学习阶段建议选 Private。保持 README、.gitignore 和许可证选项为空，点击 Create repository。复制页面给出的 HTTPS 地址，替换下方示例地址。

```powershell
git remote add origin https://github.com/OWNER/MiniCC.git
git remote -v
git push -u origin main
git fetch origin
git status -sb
git rev-parse HEAD origin/main
```

按弹窗提示在浏览器授权 Git Credential Manager。首次推送的 -u 让 main 跟踪 origin/main。最后两行哈希应相同。刷新 GitHub 页面，核对 README 和 PDF。不要把令牌写入远程地址。

## 06  日常同步和问题排查

### 1　用一个分支完成一个任务

工作区干净时更新主分支，再切出词法分析分支。git pull 获取并整合远端提交，--ff-only 在历史分叉时会停下来，方便检查。

```powershell
git switch main
git pull --ff-only
git switch -c feature/lexer
```

按第 4 节完成 lexer.py 和测试后再执行下一组命令。后续在同一分支继续开发，提交后只需 git push。

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
git status -sb
git add minicc/lexer.py tests/test_lexer.py
git diff --cached
git commit -m "feat: tokenize integers and keywords"
git push -u origin feature/lexer
```

在 GitHub 选择 Compare & pull request，目标选 main，写明功能与测试结果。检查 Files changed 后创建并合并请求。回到本地执行 git switch main 和 git pull --ff-only。换电脑时用 git clone 加仓库 HTTPS 地址，然后按第 2 节重建环境。

### 2　常见问题

- No module named minicc 时，检查 Get-Location 和 Get-ChildItem，当前目录应包含 minicc 文件夹。
- origin already exists 时，先用 git remote -v 核对。地址正确就跳过添加，错误时用 git remote set-url origin 加正确地址。
- 403 或 Repository not found 时，检查账号、仓库大小写、组织权限和登录状态。不要把 GitHub 账户密码当作 Git 的 HTTPS 凭据。
- 推送被拒绝时，先执行 git fetch origin 和 git log --oneline --graph --all。若远端已有独立提交，保留本地目录，在另一目录克隆远端并复制项目文件，跳过 .git 和生成物，再提交。不要强推。

### 参考资料

[GitHub 官方推送指南](https://docs.github.com/en/migrations/importing-source-code/using-the-command-line-to-import-source-code/adding-locally-hosted-code-to-github)  /  [VS Code Python 环境](https://code.visualstudio.com/docs/python/environments)

