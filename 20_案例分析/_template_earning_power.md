---
ticker: "${ticker}"
company_name: "${company_name}"
analysis_date: ${analysis_date}
avg_adjusted_net_income: ${avg_net_inc}
avg_eps: ${avg_eps}
cv_net_income: ${cv_net_income}
growth_trend: ${growth_trend}
graham_pe: ${graham_pe}
status: "${status}"
---
# ${company_name} (${ticker}) 真实盈利能力分析报告

## 一、 判定结论
**当前判定状态**：${status}
* 4年平均调整后净利润：${avg_net_inc} 百万
* 4年平均每股收益 (EPS)：${avg_eps}
* 净利润变异系数 (CV)：${cv_net_income} (${cv_status})
* 中长期盈利趋势：${growth_trend}
* 格雷厄姆历史市盈率：${graham_pe} 倍 (当前股价: ${current_price})

## 二、 原始利润与调整后利润对比 (Mermaid 可视化)
${mermaid_chart}

## 三、 财务调节明细表
| 财务科目 (单位: 百万) | Y1 (最新) | Y2 | Y3 | Y4 |
| --- | --- | --- | --- | --- |
| 原始净利润 | ${net_inc_y1} | ${net_inc_y2} | ${net_inc_y3} | ${net_inc_y4} |
| 非经常性项目 | ${non_rec_y1} | ${non_rec_y2} | ${non_rec_y3} | ${non_rec_y4} |
| **调整后净利润** | **${adj_net_inc_y1}** | **${adj_net_inc_y2}** | **${adj_net_inc_y3}** | **${adj_net_inc_y4}** |
| 稀释每股收益 (EPS) | ${eps_y1} | ${eps_y2} | ${eps_y3} | ${eps_y4} |
