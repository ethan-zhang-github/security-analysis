# 📖 格雷厄姆《证券分析》系统性学习与实践项目

本项目旨在建立一个系统性学习和实践格雷厄姆价值投资理论的平台。通过将 **Obsidian 个人知识库** 与 **Python 财务分析脚本** 相结合，实现理论学习、数据量化和案例分析的有机闭环。

---

## 📂 知识库目录结构

本项目根目录即为一个完整的 Obsidian 库（Vault）。在 Obsidian 中打开本项目文件夹，您将看到以下结构：

```text
security-analysis/
├── 00_学习大纲.md                    # 整个价值投资学习路线与任务清单
├── 10_理论研究/                      # 格雷厄姆经典理论梳理
│   ├── 10_方法论总纲.md              # 四支柱决策链总纲（统领篇）
│   ├── 11_捡烟蒂理论与NCAV.md         # 净流动资产价值与安全边际理论笔记
│   ├── 12_真实盈利能力评估.md         # 真实盈利能力评估理论笔记
│   ├── 13_内在价值与估值模型.md       # 内在价值与估值模型理论笔记
│   └── 14_债务与财务安全边界.md       # 债务与财务安全边界理论笔记
├── 20_案例分析/                      # 个股财务分析报告存放处
│   ├── _template_ncav.md            # NCAV 报告模板
│   ├── _template_earning_power.md   # Earning Power 报告模板
│   ├── _template_valuation.md       # Valuation 报告模板
│   ├── _template_debt.md            # Debt 债务安全报告模板
│   ├── 2026-06-23_INTC_NCAV分析.md  # 自动生成的英特尔分析报告（示例）
│   └── 2026-06-23_AAPL_NCAV分析.md  # 自动生成的苹果分析报告（示例）
├── 30_我的持仓与观测/                 # 汇总看板与投资决策
│   ├── 烟蒂股观测看板.md              # 捡烟蒂分析汇总看板
│   ├── 盈利能力观测看板.md            # 真实盈利能力汇总看板
│   ├── 估值对比看板.md                # 估值对比汇总看板
│   └── 财务安全看板.md                # 财务安全/债务防线汇总看板
├── src/                             # Python 核心分析工具
│   ├── data_fetcher.py              # 数据抓取模块 (封装 yfinance)
│   └── ncav_analyzer.py             # 核心计算与报告生成脚本
├── tests/                           # 单元测试 (TDD 规范)
│   ├── test_data_fetcher.py
│   └── test_ncav_analyzer.py
├── requirements.txt                 # 项目依赖
└── README.md                        # 本指南
```

---

## ⚙️ 财务分析工具运行指南

### 1. 环境准备
确保您的本地已安装 Python 3.10+。在项目根目录下安装依赖：
```bash
pip install -r requirements.txt
```
*(在部分 macOS 系统上若遇到系统环境托管限制，可追加 `--break-system-packages` 参数安装。)*

### 2. 运行单元测试
本项目严格遵循测试驱动开发（TDD）规范，您可以随时运行测试验证计算逻辑的正确性：
```bash
PYTHONPATH=. pytest
```

### 3. 一键生成个股分析报告
输入任何您想分析的美股代码（例如英特尔 `INTC` 或苹果 `AAPL`），您可以指定不同的分析模式生成专属报告：
* **捡烟蒂 (NCAV) 模式**：
  ```bash
  PYTHONPATH=. python3 src/ncav_analyzer.py --ticker INTC --mode ncav
  ```
* **真实盈利能力 (Earning Power) 模式**：
  ```bash
  PYTHONPATH=. python3 src/ncav_analyzer.py --ticker INTC --mode earning
  ```
* **内在价值 (Valuation) 估值模式**：
  ```bash
  PYTHONPATH=. python3 src/ncav_analyzer.py --ticker INTC --mode valuation
  ```
* **债务安全 (Debt) 模式**：
  ```bash
  PYTHONPATH=. python3 src/ncav_analyzer.py --ticker INTC --mode debt
  ```
运行成功后，将在 `20_案例分析/` 目录下自动生成对应的 Markdown 报告（例如 `2026-06-23_INTC_债务分析.md`）。


---

## 🎨 Obsidian 联动与高级功能

### 1. 📊 Mermaid 资产负债图可视化
自动生成的个股分析报告中嵌入了 Mermaid 相对比例甘特图。在 Obsidian 中打开时，您将能直观对比**净流动资产价值（NCAV）**、**估算清算价值**与**当前市值**的差距。

### 2. 🗂️ Dataview 自动汇总看板
在 Obsidian 中安装并启用 **Dataview 插件**，然后打开 `30_我的持仓与观测/烟蒂股观测看板.md`，它将自动扫描 `20_案例分析/` 下的所有报告，自动为您提炼关键数据（如下所示）并按便宜度进行升序排列：

| 代码 | 状态 | 市值/NCAV | 安全边际率 | 分析日期 |
| --- | --- | --- | --- | --- |
| INTC | 估值合理/偏高 | 999.00 (NCAV为负) | -999.00 | 2026-06-23 |
| AAPL | 估值合理/偏高 | 999.00 (NCAV为负) | -999.00 | 2026-06-23 |

---

## 🚀 学习里程碑路线图

- [x] **里程碑 1：捡烟蒂与资产安全边际 (NCAV)**
  * *状态*：**已完成**
  * *产出*：完成计算模型、yfinance 健壮抓取模块、自动化报告生成以及 Obsidian 联动机制。
- [x] **里程碑 2：真实盈利能力评估 (Earning Power)**
  * *状态*：**已完成**
  * *产出*：实现损益表非经常性项目扣除、盈利变异系数 (CV) 及 Trend 趋势计算，配置 Obsidian 盈利观测看板。
- [x] **里程碑 3：内在价值与估值模型**
  * *状态*：**已完成**
  * *产出*：动态拉取十年期美债利率，使用格雷厄姆 1974 年利率修正估值公式，生成增长率/利率敏感度分析表格，并接入估值对比看板。
- [x] **里程碑 4：债务与财务安全边界**
  * *状态*：**已完成**
  * *产出*：建立三维偿债能力评估防线（流动比率、速动比率、利息保障倍数、有形资产覆盖率），生成资产水分拆解 Mermaid 结构图，输出债务安全分析个股报告与财务安全看板。
