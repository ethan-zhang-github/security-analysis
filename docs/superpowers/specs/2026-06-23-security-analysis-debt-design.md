# 格雷厄姆《证券分析》- 债务与财务安全边界设计说明书

本项目旨在建立一个系统性学习和实践格雷厄姆价值投资理论的平台。
第四阶段的核心主题为：**债务与财务安全边界 (Debt & Financial Security Margins)**。

---

## 1. 知识库目录结构扩展

在现有的 Obsidian Vault 结构中，我们将新增和扩展以下内容：

```text
security-analysis/
├── 10_理论研究/                      
│   └── 14_债务与财务安全边界.md       # [新增] 理论笔记：三维债务安全指标、双倍流动性法则、资产水分剥离
├── 20_案例分析/                      
│   ├── _template_debt.md            # [新增] 财务安全分析报告模板
│   └── YYYY-MM-DD_TICKER_财务安全.md # [新增] 自动生成的个股财务安全分析报告
├── 30_我的持仓与观测/                 
│   └── 财务安全看板.md                # [新增] 利用 Dataview 自动汇总并评级个股债务安全度
└── src/                             
    ├── data_fetcher.py              # [扩展] 增加资产、负债、商誉、无形资产与利息支出的获取逻辑
    └── ncav_analyzer.py             # [扩展] 增加财务防线评级、计算与报告生成逻辑
```

---

## 2. 财务安全与债务计算模型

### 2.1 资产水分剥离与有形净资产 (Tangible Net Worth)
格雷厄姆认为，无形资产和商誉在危机或清算中无法提供真实保护，应将其从资产负债表中彻底剥离：
$$有形资产总额 (Tangible\ Assets) = 总资产 (Total\ Assets) - 商誉 (Goodwill) - 无形资产 (Intangibles)$$
$$有形净资产 (Tangible\ Net\ Worth) = 有形资产总额 - 总负债 (Total\ Liabilities)$$

### 2.2 流动性防御比率 (流动比率 & 速动比率)
评估短期防线，确保流动性不会因突发危机枯竭：
$$流动比率 = \frac{流动资产 (Total\ Current\ Assets)}{流动负债 (Total\ Current\ Liabilities)} \ge 2.0 (达标)$$
$$速动比率 = \frac{现金及等价物 + 应收账款}{流动负债} \ge 1.0 (达标)$$

### 2.3 收益对利息的保障度 (Interest Coverage)
评估中期防线。格雷厄姆认为企业利润必须数倍于利息开支：
$$\text{利息保障倍数} = \frac{EBIT (息税前利润)}{利息费用 (Interest\ Expense)} \ge 4.0 (达标)$$
* *特别说明：若公司利息费用为 0（无付息负债），利息保障倍数计为 999.0；若 EBIT 为负，利息保障倍数计为 0.0。*

### 2.4 总负债/有形净资产比 (Debt to Tangible Net Worth Ratio)
评估长期偿债杠杆：
$$\text{负债/有形净资产比} = \frac{总负债}{有形净资产} \le 0.5 ( Tier 1 标准)$$

---

## 3. Python 财务引擎扩展设计

### 3.1 财务科目匹配 (`src/data_fetcher.py`)
* 获取最新季度或年度资产负债表与损益表中的如下字段（加入多重键名匹配机制）：
  * `Total Assets` (总资产)
  * `Goodwill` 与 `Other Intangible Assets` (商誉与无形资产)
  * `Total Current Liabilities` (流动负债总额)
  * `EBIT` 与 `Operating Income` (息税前利润)
  * `Interest Expense` 与 `Interest Expense Non Operating` (利息支出)

### 3.2 评级引擎逻辑 (`src/ncav_analyzer.py`)
* 支持命令行运行参数 `--mode debt` 启动债务安全模式。
* 自动进行财务安全等级判定：
  * **Tier 1 (财务坚如磐石)**：利息保障倍数 $\ge 4.0$ 且 流动比率 $\ge 2.0$，且有形资产净值 $> 0$，且负债/有形净资产比率 $\le 0.5$。
  * **Tier 2 (财务稳健)**：利息保障倍数 $\ge 4.0$ 且 流动比率 $\ge 2.0$。
  * **Tier 3 (防线薄弱)**：流动比率 $< 2.0$ 或 利息保障倍数 $< 4.0$ (但均大于等于 1.0)。
  * **Tier 4 (高危债务危机)**：利息保障倍数 $< 1.0$ 或 流动比率 $< 1.0$ 或 有形资产净值 $\le 0$。

---

## 4. Obsidian 联动与看板设计 (`30_我的持仓与观测/财务安全看板.md`)

汇总看板自动检索所有财务防线个股报告，按照安全等级排序：

```markdown
```dataview
table ticker as "代码", status as "安全防线评级", interest_coverage as "利息保障倍数", current_ratio as "流动比率", quick_ratio as "速动比率", debt_to_tangible_ratio as "负债/有形净资产", tangible_net_worth as "有形净资产"
from "20_案例分析"
where interest_coverage != null
sort status asc
```
```
这样，用户可以清楚对比各股的抗风险防线，将那些虽然被“低估”但债台高筑的危险“烟屁股”公司及时排除，防止落入价值陷阱。
