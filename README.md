# CPS3740 餐厅食材库存与采购管理系统

这是我们组的 CPS3740 数据库课程项目，使用 Python、Tkinter 和 MySQL。目前打开程序会看到 Dashboard，Categories 可以连接 MySQL，完成查询、新增、查看、编辑和删除。侧栏其余页面是后续开发入口。

第一次使用，从第 1 步开始，按顺序做到第 6 步。每一步只执行自己操作系统对应的命令。代码框里的命令可以复制到终端，一行一行执行。每输入一行按一次回车，等输出结束再执行下一行。

## 1. 打开终端，安装所需软件

**Windows** 在开始菜单搜索 `PowerShell` 并打开。**macOS** 按 `Command + 空格`，搜索 `Terminal` 或 `终端` 并打开。已经装好某项软件的组员，可以直接检查版本。

### Windows

1. 安装 **Git for Windows**，安装向导用默认选项即可。安装完成后关闭并重新打开 PowerShell。敲 `git --version`，看到版本号表示 Git 可用。[Git for Windows 下载](https://git-scm.com/download/win)
2. 安装 **Python 3.13**。在下载页找到 Python 3.13 的 Windows 安装程序，常见的 Intel 或 AMD 电脑选 64-bit 安装程序。运行安装程序，勾选 **Add python.exe to PATH**，保留默认的 pip 和 Tcl/Tk 组件。安装完成后重开 PowerShell。 [Python 下载](https://www.python.org/downloads/windows/) · [Windows 安装说明](https://docs.python.org/3.13/using/windows.html)
3. 安装 **MySQL Community Server 8.4 LTS**。下载 Windows 的 **MSI Installer**，安装后打开 **MySQL Configurator**。本地开发用默认 TCP/IP 端口 `3306`，设置并记下自己的 MySQL `root` 密码，保留 Windows 服务选项，最后执行配置。已经有可用的 MySQL 8.0.31 或更新的 8.0 版本，可以继续用它。 [MySQL Server 下载](https://dev.mysql.com/downloads/mysql/8.4.html) · [Windows 安装说明](https://dev.mysql.com/doc/refman/8.4/en/windows-installation.html)
4. 安装 **MySQL Workbench**。这是后面检查连接、查看表和运行 SQL 用的图形界面。MySQL Server 是实际存储数据的服务，所以两项都需要。 [Workbench 下载](https://dev.mysql.com/downloads/workbench/8.0.html)

在 PowerShell 检查 Python 和 Tkinter。

```powershell
python --version
python -m tkinter
```

第一条应显示 `Python 3.13.x`，第二条应打开一个 Tk 测试小窗口。看到窗口后关掉，再回终端继续。如果 `python` 找不到或显示的是其他版本，试一下 `py -3.13 --version`。如果它显示 `Python 3.13.x`，就把 Windows 命令里单独出现的 `python` 换成 `py -3.13`。如果两种写法都不能运行 Python 3.13，请检查安装选项并重开 PowerShell。

### macOS

以下安装步骤建议使用 macOS 14 或更新版本。点屏幕左上角 ** → 关于本机**，可以看到版本号和芯片型号。如果系统更旧，先在 MySQL 下载页确认有与你的系统版本匹配的 Server 和 Workbench 安装包。 [Workbench 安装包](https://dev.mysql.com/downloads/workbench/8.0.html) · [项目使用的 Connector 安装包](https://pypi.org/project/mysql-connector-python/9.7.0/#files)

1. 在终端敲 `git --version`。如果 macOS 弹出安装 Command Line Tools 的窗口，点 **安装**，装完后再敲一次 `git --version`。如果提示尚未安装且没有弹窗，可运行 `xcode-select --install`。 [Apple 安装说明](https://developer.apple.com/documentation/xcode/installing-the-command-line-tools/)
2. 从 Python 官网下载 **Python 3.13 的 macOS installer**，打开 `.pkg` 按提示安装。安装后在应用程序里的 `Python 3.13` 文件夹双击 `Install Certificates.command`，等它执行完，再重新打开终端。官网的 macOS 安装包可用于 Apple 芯片和 Intel Mac。 [Python 下载](https://www.python.org/downloads/macos/) · [macOS 安装说明](https://docs.python.org/3.13/using/mac.html)
3. 点屏幕左上角 ** → 关于本机**，确认机型。显示 Apple M 系列芯片，下载标为 **ARM / arm64** 的 MySQL Server 安装包。显示 Intel 处理器，就选 **x86 / x86_64**。在 MySQL 下载页选择 **8.4 LTS**、macOS 及适合你的系统版本，下载 `.dmg`。双击 `.dmg`，再双击里面的 `.pkg`。按提示安装，设置并记下 MySQL `root` 密码，最后勾选启动服务器或在安装完后手动启动。 [MySQL Server 下载](https://dev.mysql.com/downloads/mysql/8.4.html) · [macOS 安装说明](https://dev.mysql.com/doc/refman/8.4/en/macos-installation-pkg.html)
4. 下载与芯片对应的 **MySQL Workbench**。打开 `.dmg`，按窗口提示把 Workbench 放进 **应用程序**，之后从应用程序打开。 [Workbench 下载](https://dev.mysql.com/downloads/workbench/8.0.html)

在终端检查 Python 和 Tkinter。

```bash
python3.13 --version
python3.13 -m tkinter
```

看到 `Python 3.13.x` 和 Tk 测试小窗口就可以继续。先关掉小窗口。如果 `python3.13` 找不到，确认 Python 官网的安装程序已完成，再关掉并重新打开终端。

## 2. 下载项目并进入项目目录

第一次操作先在浏览器登录自己的 GitHub 账号，确认能打开小组仓库。如果页面显示 404，确认账号已接受仓库邀请。Git 下载时如果弹出登录窗口，用有仓库权限的同一个账号登录。[打开小组仓库](https://github.com/wangzimi-design/cps3740-restaurant-ingredients)

**Windows PowerShell**

```powershell
cd $HOME
git clone https://github.com/wangzimi-design/cps3740-restaurant-ingredients.git
cd cps3740-restaurant-ingredients
Get-Location
Get-ChildItem -Force -Name
```

**macOS 终端**

```bash
cd "$HOME"
git clone https://github.com/wangzimi-design/cps3740-restaurant-ingredients.git
cd cps3740-restaurant-ingredients
pwd
ls -a
```

最后的文件列表应同时出现 `app.py`、`requirements.txt` 和 `.env.example`。这个位置就是项目根目录，后面的命令都在这里执行。如果电脑上已经有项目，直接 `cd` 进入那个文件夹即可。路径里有空格时，用英文双引号把完整路径括起来。

如果 `git clone` 显示认证失败，或者终端要求输入 GitHub 密码，可以用 GitHub Desktop 登录后克隆。打开 GitHub Desktop，选 **File → Clone repository → URL**，在 URL 栏粘贴上面命令中的仓库网址，记下 **Local Path** 显示的保存位置，点击 **Clone**。完成后回到终端，输入 `cd "这个仓库的实际保存路径"`，再用上面的文件列表命令确认目录。[GitHub Desktop 克隆指南](https://docs.github.com/en/desktop/adding-and-cloning-repositories/cloning-and-forking-repositories-from-github-desktop)

## 3. 创建 Python 环境并安装项目依赖

下面第一条命令创建项目自己的 `.venv` 文件夹。后面的命令直接用里面的 Python，因此可以跳过环境激活。请在自己的电脑上运行这些命令生成 `.venv`。

**Windows PowerShell**

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
```

**macOS 终端**

```bash
python3.13 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
./.venv/bin/python -m pip check
```

安装成功后，最后一条命令应显示 `No broken requirements found.`。`Requirement already satisfied` 表示依赖之前已经装过，可以继续。

## 4. 启动 MySQL 并验证账号

1. **Windows** 按 `Win + R`，输入 `services.msc` 并回车。在服务列表里找 MySQL，名字可能是 `MySQL80`、`MySQL84`，或安装时自己设置的名称。如果状态是运行中，直接进行下一步。如果已停止，右键选 **启动**。
2. **macOS** 如果使用官方 `.dmg` 安装，打开 **系统设置**，搜索 `MySQL`，进入 MySQL 设置，看到服务停止时点 **Start MySQL Server**。使用其他方式安装过 MySQL 的组员，可以沿用原来的服务启动方式。 [MySQL 服务面板说明](https://dev.mysql.com/doc/refman/8.4/en/macos-installation-prefpane.html)
3. 打开 **MySQL Workbench**。首页 **MySQL Connections** 旁边有个 `+`，点它新建连接。连接名称可以写 `CPS3740 Local`，连接方式选 `Standard (TCP/IP)`，Hostname 填 `127.0.0.1`，Port 填 `3306`，Username 填 `root` 或你已有的本地 MySQL 用户名。Default Schema 暂留空。
4. 点 **Test Connection**。它要的是你在 MySQL 安装时设的数据库密码。连接成功后按 **OK** 保存。本机 MySQL 如果设置了其他端口，Workbench 和下一步的 `.env` 都填写那个端口。 [Workbench 连接教程](https://dev.mysql.com/doc/workbench/en/wb-getting-started-tutorial-create-connection.html)

## 5. 配置项目并初始化数据库

### 5.1 填写 `.env`

`.env.example` 是示例文件。下面会把它复制成 `.env` 再打开。如果已经有 `.env`，命令会保留它并打开现有配置。

**Windows PowerShell**

```powershell
if (!(Test-Path .env)) { Copy-Item .env.example .env }
notepad .env
```

**macOS 终端**

```bash
if [ ! -f .env ]; then cp .env.example .env; fi
nano .env
```

用你刚在 Workbench 验证成功的信息填写右侧。`DB_NAME` 第一次保留默认值。下面的 `换成你自己的MySQL密码` 是占位文字，保存前删掉它，换成真实密码。

```dotenv
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=root
DB_PASSWORD=换成你自己的MySQL密码
DB_NAME=restaurant_inventory
```

密码直接写在等号后面。配置文件会把密码里的引号和空格当作实际字符，所以只填写密码本身。Windows 在记事本按 `Ctrl + S` 保存并关闭，文件名保持 `.env`。macOS 在 `nano` 按 `Control + O`，按一次回车确认文件名，再按 `Control + X` 退出。这里用的是 `Control` 键和字母 `O`。`.env` 只存在自己的电脑上，由 `.gitignore` 排除。

### 5.2 运行初始化

回到项目目录的终端。先检查环境，再建数据库，最后测试项目自己的数据库连接。

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe -m scripts.check_environment
.\.venv\Scripts\python.exe -m scripts.init_database
.\.venv\Scripts\python.exe -m scripts.check_environment --connect
```

**macOS 终端**

```bash
./.venv/bin/python -m scripts.check_environment
./.venv/bin/python -m scripts.init_database
./.venv/bin/python -m scripts.check_environment --connect
```

首次成功应看到 `Created and verified: restaurant_inventory`，下面列出六张表的记录数，依次是 `4、6、4、5、5、5`。最后一条应显示 `MySQL connection:`，后面是服务器版本和库名。如果数据库已经初始化过，再运行会显示 `Verified existing schema without changes`，只检查已有库。环境检查里如果只有 `mysql` 或 `mysqld` 显示 `not found on PATH`，而最后一步能显示 `MySQL connection:`，就可以继续。Python 通过连接器访问 MySQL 服务。

## 6. 打开应用并确认跑通

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe app.py
```

**macOS 终端**

```bash
./.venv/bin/python app.py
```

1. 先看到一个桌面窗口，标题页是 **Dashboard**。终端此时会一直等到你关闭应用，这是正常的。
2. 点左侧 **Categories**。新建的库会显示四条分类记录，底部状态栏会显示 `4 categories shown.`。
3. 想确认写入也正常，可以点 **Add**，在名称里填 `Demo Category` 并保存。在表格点选刚添加的记录，可以点 **View**、**Edit** 或 **Delete**。删除时只选自己刚加的测试记录。
4. 下次打开时，先确认 MySQL 服务运行，再进入项目目录，执行本节的启动命令。软件、依赖和初始数据已经准备好时，直接从这一步开始。

## 常见问题

| 看到的情况 | 怎么处理 |
| --- | --- |
| 找不到 `app.py` 或出现 `No module named 'scripts'` | 终端位置不对的可能性最大。回到第 2 步，用 `Get-ChildItem -Force -Name` 或 `ls -a` 确认当前目录同时有 `app.py`、`.env.example` 和 `scripts`。 |
| 找不到 `.venv` 或出现 `No module named 'mysql'` | 回到第 3 步创建环境并装依赖。启动时复制第 6 步带 `.venv` 路径的命令。 |
| `MySQL connection failed`，错误 `2003` | 确认 MySQL 服务正在运行。检查 Workbench 和 `.env` 使用同一个 IP 和端口。 |
| `MySQL connection failed`，错误 `1045` | 重新在 Workbench 测试同一账号。核对 `.env` 的用户名和密码，以及文件是否已保存。如果终端已设置同名 `DB_...` 环境变量，程序会优先读取终端里的值。 |
| 错误 `1049`，或 Workbench 没有看到 `restaurant_inventory` | 先运行第 5.2 步的初始化，再在 Workbench 左侧 **SCHEMAS** 刷新。核对项目配置中的库名和 Workbench 连接是否一致。 |
| 初始化报权限不足或已有库结构不匹配 | 使用有权限的本机 MySQL 账号。若同名库是以前建的或上一次初始化中断，可先保留它，在 `.env` 换一个未使用的名称，例如 `restaurant_inventory_dev`，再初始化。库名以小写字母开头，可使用小写字母、数字和下划线。 |
| Dashboard 能打开，但 Categories 没有正常显示数据 | 看底部英文提示，再运行第 5.2 步最后一条 `--connect` 命令定位连接问题。Dashboard 打开时还没有去读取 Categories。 |

## 在 Workbench 运行课程查询

双击打开第 4 步保存的连接。在左侧 **SCHEMAS** 找到 `.env` 里的库名并双击，设为当前库。菜单选 **File → Open SQL Script**，打开项目的 [operators.sql](database/queries/operators.sql)。选中一条完整的查询，再点工具栏的闪电按钮执行，下方会显示结果表。这份脚本包含 IN、BETWEEN、LIKE 示例。其他课程查询及截图进度见 [课程要求清单](docs/REQUIREMENTS_CHECKLIST.md)。

## 运行测试

默认测试检查配置、输入验证和窗口导航。输出里标为 `skipped` 的 MySQL 测试，需要另外开启数据库测试模式。数据库测试会在 `.env` 配置的同一台服务器上创建并清理一个临时库。本地账号需要有相关权限。

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
$env:RUN_MYSQL_TESTS = '1'
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
Remove-Item Env:RUN_MYSQL_TESTS
```

**macOS 终端**

```bash
./.venv/bin/python -m unittest discover -s tests -v
RUN_MYSQL_TESTS=1 ./.venv/bin/python -m unittest discover -s tests -v
```

## 组员开发入口

开工前先看 [项目范围](PROJECT_SPEC.md)、[AGENTS.md](AGENTS.md) 和 [候选分工](docs/TASK_ASSIGNMENT.md)。想写新页面，可以先看 Categories 的 [UI 约定](docs/UI_CONTRACT.md) 和 [模块接口](docs/MODULE_CONTRACT.md)。需要对照字段或关系时看 [数据库契约](docs/DATABASE_CONTRACT.md)。最终交接和现有验证记录见 [Phase 1 交接](docs/HANDOFF.md)，报告仍使用 [教授提供的 Word 模板](Final%20Project%20Document.docx)。
