---
ticker: "${ticker}"
company_name: "${company_name}"
analysis_date: ${analysis_date}
ncav: ${ncav}
market_cap: ${market_cap}
ncav_ratio: ${ncav_ratio}
safety_margin: ${safety_margin}
status: "${status}"
---
# ${company_name} (${ticker}) NCAV 分析报告

## 一、 判定结论
**当前状态**：${status}
* 市值/NCAV 比例：${ncav_ratio}
* 安全边际率：${safety_margin}

## 二、 资产构成与负债对比 (Mermaid 可视化)
${mermaid_chart}

## 三、 财务明细表
| 财务科目 | 账面原值 (百万) | 清算折算率 | 估算清算价值 (百万) |
| --- | --- | --- | --- |
| 现金及等价物 | ${cash} | 100% | ${cash_discounted} |
| 应收账款 | ${receivables} | 75% | ${receivables_discounted} |
| 存货 | ${inventory} | 50% | ${inventory_discounted} |
| 其他流动资产 | ${other_current} | 50% | ${other_current_discounted} |
| **流动资产总额** | **${total_current}** | - | **${total_current_discounted}** |
| **总负债** | **${total_liabilities}** | 100% | **${total_liabilities}** |
| **NCAV** | **${ncav}** | - | - |
| **当前市值** | **${market_cap}** | - | - |
