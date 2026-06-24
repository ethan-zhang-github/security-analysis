# 格雷厄姆《证券分析》- 真实盈利能力评估 (Earning Power) 设计说明书

本项目旨在建立一个系统性学习和实践格雷厄姆价值投资理论的平台。
第二阶段的核心主题为：**“挤水分”与真实盈利能力评估（Earning Power）**。

---

## 1. 知识库目录结构扩展

在现有的 Obsidian Vault 结构中，我们将新增和扩展以下内容：

```text
security-analysis/
├── 10_理论研究/                      
│   └── 12_真实盈利能力评估.md         # [新增] 理论笔记：非经常性损益、变异系数波动度
├── 20_案例分析/                      
│   ├── _template_earning_power.md   # [新增] 盈利能力分析报告模板
│   └── YYYY-MM-DD_TICKER_盈利分析.md # [新增] 自动生成的个股盈利能力分析报告
├── 30_我的持仓与观测/                 
│   └── 盈利能力观测看板.md            # [新增] 利用 Dataview 自动汇总盈利稳定性与格雷厄姆 PE
└── src/                             
    ├── data_fetcher.py              # [扩展] 增加年度损益表（Income Statement）获取逻辑
    └── ncav_analyzer.py             # [扩展] 增加盈利能力分析的计算、分类与报告生成逻辑
```

---

## 2. 财务分析调节与计算模型

### 2.1 剔除非经常性损益 (Adjusted Net Income)
格雷厄姆主张剔除偶发事件对公司盈利能力的短期扰动：
$$Adjusted\ Net\ Income = Net\ Income - Non\ Recurring\ Items$$
*若非经常性损益（如商誉减值、一次性重组费用等）在原始财报中为负数，减去负数相当于加回，从而还原出可持续的经常性运营盈利。*

### 2.2 均值与波动性量化 (CV)
我们采用统计学中的**变异系数 (Coefficient of Variation, CV)** 衡量盈利稳定性。CV 越低，表明盈利抵御经济周期的能力越强：
$$\mu (均值) = \frac{1}{N}\sum_{i=1}^N Adjusted\ Net\ Income_i$$
$$\sigma (标准差) = \sqrt{\frac{1}{N}\sum_{i=1}^N (Adjusted\ Net\ Income_i - \mu)^2}$$
$$CV (变异系数) = \frac{\sigma}{\mu}$$

### 2.3 中长期增长与周期趋势比率 (Trend)
对比最近两年与前两年的总调整利润，过滤单一年度的意外扰动：
$$Trend = \frac{Adjusted\ Net\ Income_{Y1} + Adjusted\ Net\ Income_{Y2}}{Adjusted\ Net\ Income_{Y3} + Adjusted\ Net\ Income_{Y4}} - 1$$

### 2.4 格雷厄姆 PE (Graham PE)
用平均每股收益（Average EPS）评估当前的估值倍数：
$$Average\ EPS = \frac{1}{N}\sum_{i=1}^N Diluted\ EPS_i$$
$$Graham\ PE = \frac{当前股价}{Average\ EPS}$$

---

## 3. Python 财务引擎扩展设计

### 3.1 数据获取 (`src/data_fetcher.py`)
* 调用 `yfinance` 的 `ticker.income_stmt`，提取过去 4 个财年的数据项：
  * `Net Income` (净利润)
  * `Normalized Income` / `Non Recurring Items` (非经常性项目)
  * `Diluted EPS` (稀释每股收益)
* 在匹配键名时，加入备选字段以适配 yfinance 的动态变化。

### 3.2 盈利能力判定逻辑 (`src/ncav_analyzer.py`)
根据计算得出的变异系数 $CV$ 与趋势系数 $Trend$，自动划分股票的盈利状态：
* **稳定盈利型**：4 年无年度亏损，且 $CV \le 0.20$。
* **周期性波动**：4 年无年度亏损，且 $0.20 < CV \le 0.45$。
* **剧烈波动型**：4 年中有年度亏损，或 $CV > 0.45$。
* **利润萎缩型**：4 年无年度亏损，但趋势比率 $Trend < -15\%$。

---

## 4. Obsidian 联动与看板设计

### 4.1 个股报告中的可视化
在个股分析报告中，我们将自动画出一个 4 年对比的 Mermaid 柱状图，直观展示“原始净利润”与“剔除水分后净利润”的差别。

### 4.2 汇总看板 (`30_我的持仓与观测/盈利能力观测看板.md`)
通过 Dataview 自动提取所有报告的 Frontmatter 元数据，生成动态排序列表：

```markdown
```dataview
table ticker as "代码", status as "判定状态", avg_eps as "4年均EPS", cv_net_income as "变异系数", graham_pe as "格雷厄姆PE", growth_trend as "趋势(2y/2y)"
from "20_案例分析"
where avg_eps != null
sort cv_net_income asc
```
```
这样，用户可以根据“变异系数”从小到大（稳定性从高到低）进行对比，寻找最稳定、市盈率最合理的价值投资机会。
