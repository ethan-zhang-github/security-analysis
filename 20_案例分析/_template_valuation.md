---
ticker: "${ticker}"
company_name: "${company_name}"
analysis_date: ${analysis_date}
current_price: ${current_price}
avg_eps: ${avg_eps}
default_growth_rate: ${default_g}
ten_year_treasury_rate: ${treasury_y}
graham_value: ${graham_value}
undervaluation_ratio: ${undervaluation_ratio}
status: "${status}"
---
# ${company_name} (${ticker}) 内在价值评估报告

## 一、 判定结论
**当前估值状态**：${status}
* 当前股价：$${current_price}
* 默认内在价值估算：$${graham_value} (当前股价为内在价值的 ${undervaluation_ratio_pct}%)
* 4年平均每股收益 (EPS)：${avg_eps}
* 默认预期年均增长率 G：${default_g}% (基于历史 CAGR 计算)
* 当前无风险折现率 Y (十年美债)：${treasury_y}%

## 二、 股价与内在价值对比 (Mermaid 可视化)
${mermaid_chart}

## 三、 估值敏感度矩阵分析表
这里展示了在不同预期年均增长率 $G$ 与不同美债收益率 $Y$ 组合下计算出的每股内在价值。

${sensitivity_matrix}

*(注：您可以根据您对公司未来增长率的最新预期，在表格中找到对应的折现率交叉点获取估值结果)*
