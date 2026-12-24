<!-- TraceLoom Studio 主页模板。将本文件放入 templates，运行 Seller.cmd 并选择 3。 -->
<div align="center">

# TraceLoom

**结构溯源 · 离线静态分析工具**

追踪报表字段的来源，梳理 Kettle 作业流程，核对应用版本之间的变化。

<p>
  <img alt="分析模式：本机离线" src="https://img.shields.io/badge/ANALYSIS-OFFLINE-0D9488?style=flat-square&amp;labelColor=172B46">
  <img alt="批量分析：至多 25 个文件" src="https://img.shields.io/badge/BATCH-25%20FILES-2563EB?style=flat-square&amp;labelColor=172B46">
  <img alt="报告格式：HTML 和 JSON" src="https://img.shields.io/badge/REPORT-HTML%20%2B%20JSON-7654BE?style=flat-square&amp;labelColor=172B46">
</p>

[项目功能](#项目功能)　 · 　[报告示例](#报告示例)　 · 　[关于作者](#关于作者)　 · 　[联系购买](#联系购买)　 · 　[自愿打赏](#自愿打赏)

</div>

---

## 项目功能

| 分析对象 | 支持格式 | 你能查到什么 |
| :--- | :--- | :--- |
| **Windows 程序** | `EXE` `DLL` | 处理器架构、程序位数、各节区大小，以及静态和延迟导入的依赖库 |
| **Android 应用** | `APK` | 包名、版本、SDK、声明权限、应用组件、DEX 文件和原生库 |
| **数据库结构** | `SQLite` `DB` | 表、字段、主外键、索引和视图定义中的查询关系 |
| **SQL 字段溯源** | `SQL` `DDL` | 目标列引用了哪些源字段，经过哪些表连接、筛选和分组 |
| **Kettle 数据流** | `KTR` `KJB` | 步骤顺序、分支条件、停用的连接、字段改名和可达的输出表 |
| **版本比较** | 两个同类文件 | 哪些结构记录新增或移除，例如新版 APK 多声明了哪些权限 |

一次可分析 **1–25 个文件**。用 HTML 报告按文件、类别和关键词查找结果，或用 JSON 接入自己的脚本。分析在本机完成，无需连接生产数据库。

## 报告示例

**城市销售额 `gross`，究竟取自哪一列？**

在示例报告中搜索 `gross`，可以查到它来自 `sales.orders.paid`。再看查询规则，就能核对订单和客户如何关联、销售额按什么维度分组。

```mermaid
flowchart LR
    A["sales.orders · 实付金额 paid"] --> B["settled · 筛选已结算记录"]
    B --> C["关联客户 · 按城市汇总"]
    D["sales.customers · 城市 city"] --> C
    C --> E["revenue_by_city · 销售额 gross"]
    classDef src fill:#E8F1FF,stroke:#6795DA,color:#133865
    classDef step fill:#F0EDFF,stroke:#A18BD8,color:#452B76
    classDef dest fill:#D6F6EE,stroke:#179980,color:#104C40
    class A,D src
    class B,C step
    class E dest
```

上图根据示例 SQL 绘制。报告会用 `?` 隐藏筛选条件中的字面量，具体取值需核对原 SQL。

> **免安装试阅**　下载并解压本仓库，双击打开 [demo.html](./demo.html)。切换到 `daily.ktr`，可以看到 `paid` 改名为 `amount`，再映射到输出字段 `total` 的过程。全部示例均使用虚构数据。

<details>
<summary><b>命令行示例</b>　查看报告、分析文件和比较版本</summary>

### 公开版 · 试阅和渲染

在仓库根目录运行以下命令。需要 Python 3.11 或更高版本，报告渲染器仅使用标准库。输出目录 `preview` 应为尚未创建的新目录。

```bash
python traceloom.py demo
python traceloom.py render demo.json -o preview
```

### 完整版 · 分析自己的文件

已取得客户端和授权文件后，将客户端所在目录加入 `PATH`，或将环境变量 `TRACELOOM_BIN` 设为可执行文件的完整路径。示例文件名请换成自己的路径。

```bash
python traceloom.py activate my.lic
python traceloom.py analyze revenue.sql daily.ktr -d postgres -o results
python traceloom.py diff old.apk new.apk -o results
```

比较时先放旧版，再放新版。每次运行会在输出目录下创建独立子目录，包含 `index.html` 和 `report.json`。同一条记录发生修改时，报告会列出移除的旧记录和新增的新记录。

</details>

<details>
<summary><b>分析范围与限制</b>　支持的方言、文件大小和结果解读</summary>

- **数据库**　直接读取独立的 SQLite 备份文件。MySQL、Oracle、PostgreSQL 等请提供导出的 SQL 或 DDL 脚本。
- **SQL 方言**　支持 `auto`、`mysql`、`postgres`、`oracle`、`sqlite`、`tsql`、`spark`、`hive`。默认使用通用语法，复杂脚本建议指定方言。
- **静态分析**　不运行输入程序或 SQL，不还原程序源码。APK 声明的权限可能尚未获准。动态 SQL、通配列、Kettle 变量和自定义插件需要人工核对。
- **处理上限**　SQL、KTR、KJB 单文件上限 4 MiB，其他支持的文件上限 256 MiB。单文件解析限时 45 秒，最多输出 15,000 条记录。
- **资料保护**　请仅分析自有或已获授权的可信副本。报告可能包含文件名、表名和业务表达式，对外分享前请检查。

</details>

## 关于作者

我做过电子数据取证，也接手过原开发团队离开、文档不全的业务系统。恢复一张报表时，我通常会从一个异常字段开始，沿着 SQL、数据转换和定时任务往回查，逐步核对源表、筛选条件和写入结果。这也是我开发 TraceLoom 的起点。

| 技术方向 | 实践经验 |
| :--- | :--- |
| **软件分析与电子数据取证** | 文件结构分析、磁盘镜像检验、文件系统分析与数据提取 |
| **数据库与数据工程** | MySQL、Oracle、PostgreSQL、SQLite，跨库迁移、增量同步与数据一致性核验 |
| **遗留系统恢复** | 梳理 Kettle 作业依赖，定位数据断点，恢复历史数据并验证业务规则 |
| **自动化与 AI 应用** | 用 Python、SQL 和 PowerShell 自动化处理报表、批量核查数据，搭建 AI 辅助工作流 |

## 联系购买

公开仓库包含示例报告、渲染器和启动脚本。**购买完整分析工具、咨询技术问题或洽谈定制开发，请在 Facebook 私信我。**

[**通过 Facebook 私信购买**](https://www.facebook.com/profile.php?id=100091598336857)

初次联系时，告诉我文件格式和想解决的问题就好。请勿发送数据库密码、原始业务文件或个人隐私资料。

## 自愿打赏

如果 TraceLoom 帮你查清了一个字段的来路，欢迎请我喝杯咖啡。打赏完全自愿，与软件购买和授权无关。

<div align="center">

<img src="donate.png" width="200" alt="自愿打赏码">

</div>

---

<div align="center">

[返回顶部](#traceloom)　 · 　[示例数据](./demo.json)　 · 　[使用许可](./LICENSE)

</div>
