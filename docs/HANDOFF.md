# Phase 1 交接

## 已交付

- 当前目录是本地 Git 仓库，初始分支为 `foundation/project-bootstrap`。教授的 `Final Project Document.docx` 位于原位置。
- MySQL 六表、采购触发器、种子数据和初始化命令已经建立。程序通过公共 `Settings`、`Database` 和 Repository 访问 MySQL。
- Dashboard 直接启动，侧栏有九个入口。Categories 的多记录表格和单记录表单可用。Ingredients、Suppliers、Supplier Catalog、Purchases、Inventory、SQL Queries 和 Reports 提供可导航的页面框架。
- `database/queries/operators.sql` 有 IN、BETWEEN 和 LIKE 示例。其余课程 SQL、两份报表、课程总结反思和 Word 截图由后续阶段接续。

## 2026-12-04 验收结果

本机检测到 Python 3.13.12、Tk 8.6.15、MySQL 8.0.46、MySQL Workbench 8.0.47、Git 2.53.0 和 mysql-connector-python 9.7.0。Windows `MySQL80` 服务运行中。数据库写入测试在另一个临时 MySQL 8.0.46 实例执行，该实例已关闭。

| 检查 | 结果 | 执行证据 |
| --- | --- | --- |
| Syntax, imports, dependencies | Passed | `compileall`、应用和测试模块导入、`pip check` |
| MySQL connection | Passed | 隔离实例的 `scripts.check_environment --connect` 显示 MySQL 8.0.46 |
| Initialization and repeat verification | Passed | 首次创建 `restaurant_inventory`，再次执行只验证已有 Schema |
| Table and seed verification | Passed | 六表依次为 4、6、4、5、5、5 行。覆盖无供应商、无采购、无库存、多供应商、多批次、零库存和相对日期情形。 |
| Database constraints and trigger | Passed | 拒绝非法数值、无效外键、重名和重复批次。采购和批次一起回滚。 |
| Categories and Tkinter | Passed | 真实 Tk 窗口启动、九页导航、缩放，真实数据库的表单 CRUD 及验证提示。确认对话框应答在自动测试中模拟。 |
| SQL starter queries | Passed | 测试了 IN、BETWEEN、LIKE 的预期行，以及原生 INTERSECT、EXCEPT 的服务器语法兼容性。课程 SET 查询待实现。 |
| Full suite | Passed | `RUN_MYSQL_TESTS=1` 时运行 11 项，0 failures，0 skips。 |
| Existing service credentials and Workbench GUI | Not Tested | 常驻服务使用项目负责人自己的账号。Workbench 已核对版本。 |

## 接手顺序

1. 阅读根目录 `AGENTS.md`、`PROJECT_SPEC.md` 和所负责的 [模块契约](MODULE_CONTRACT.md)。
2. 项目负责人审核六表字段和 Proposed 规则，确定最终组员分工、课程 SQL 归属和 Word 统稿人。
3. 从同一份审核后基线开三个 feature branches。Module A 完成 Ingredients 并维护 Categories。Module B 完成 Suppliers、Supplier Catalog 和 Procurement。Module C 完成 Inventory 和 Reports。
4. 每个组员使用自己的 `.env` 和开发 Schema，按 [README](../README.md) 初始化并运行测试。为认领的课程 SQL 留存实际结果和截图，并更新 [要求清单](REQUIREMENTS_CHECKLIST.md)。

## 待确认

- 教授的 JOIN 数量措辞存在矛盾。13 条独立 JOIN、至少 5 条 OUTER JOIN 是组内暂定目标。
- 确认保质期当天及空值的语义、三天预警、价格和数量精度、历史单据修改撤销、库存扣减报损、供应关系和计量单位变更规则。
- 每位组员需要为本机 MySQL 准备账号和 `.env`。库存展示数据的相对日期以初始化时的 MySQL 日期为准，展示当天需要对应的日期场景时可初始化一个新的演示 Schema。
