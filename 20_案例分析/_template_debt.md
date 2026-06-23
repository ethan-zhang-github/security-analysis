---
ticker: "${ticker}"
company_name: "${company_name}"
analysis_date: ${analysis_date}
interest_coverage: ${interest_coverage}
current_ratio: ${current_ratio}
quick_ratio: ${quick_ratio}
tangible_net_worth: ${tangible_net_worth}
debt_to_tangible_ratio: ${debt_to_tangible}
status: "${status}"
---
# ${company_name} (${ticker}) 财务安全与债务防线评估报告

## 一、 判定结论
**当前安全防线状态**：${status}
* 利息保障倍数 (EBIT / 利息费用)：${interest_coverage} 倍 (格雷厄姆门槛: 4.0)
* 流动比率：${current_ratio} (格雷厄姆门槛: 2.0)
* 速动比率：${quick_ratio} (格雷厄姆门槛: 1.0)
* 有形净资产：${tangible_net_worth} 百万
* 总负债 / 有形净资产比率：${debt_to_tangible} (安全标准: <= 0.5)

## 二、 资产杠杆与商誉水分拆解 (Mermaid 可视化)
${mermaid_chart}

## 三、 财务安全明细表
| 财务科目 | 账面原值 (百万) | 资产/债务占比 | 说明 |
| --- | --- | --- | --- |
| 总资产 | ${total_assets} | 100% | 资产负债表规模 |
| 无形资产与商誉 | ${intangibles} | ${intangibles_pct}% | 评估水分，在危机中难以变现 |
| **有形资产总额** | **${tangible_assets}** | ${tangible_assets_pct}% | 剔除水分后的有形变现资产 |
| **总负债** | **${total_liabilities}** | ${liabilities_pct}% | 所有的长短期负债总额 |
| **有形净资产** | **${tangible_net_worth}** | - | 属于普通股股东的真实防空洞 |
