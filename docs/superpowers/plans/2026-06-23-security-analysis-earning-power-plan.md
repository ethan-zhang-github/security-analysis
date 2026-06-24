# 格雷厄姆《证券分析》- Earning Power 盈利能力 analysis 系统实施计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 扩展现有的分析系统，使其支持对上市公司近 4 年的年度损益表进行“去水分”调节，并评估其盈利稳定性（变异系数）与趋势，将报告与 Obsidian 看板联动。

**Architecture:** 
1. 扩展 `src/data_fetcher.py` 获取过去 4 个年度的损益表（Income Statement）；
2. 扩建 `src/ncav_analyzer.py` 支持 `--mode earning`，计算调整后净利润、平均 EPS、变异系数 (CV)、Trend 趋势；
3. 将分析结果与对比 Mermaid 图以 Markdown 形式写入 Obsidian 案例目录，配合 Obsidian 的 Dataview 插件展示盈利能力看板。

**Tech Stack:** Python 3, `yfinance`, `pytest`, Markdown, Obsidian (Mermaid, Dataview)

---

## 1. 拟创建及修改的文件列表

- `10_理论研究/12_真实盈利能力评估.md`：新增，记录真实盈利能力核心理论。
- `20_案例分析/_template_earning_power.md`：新增，盈利分析报告的 Markdown 模板。
- `30_我的持仓与观测/盈利能力观测看板.md`：新增，Dataview 汇总看板。
- `src/data_fetcher.py`：修改，增加损益表字段的提取。
- `src/ncav_analyzer.py`：修改，增加 Earning Power 模式、计算逻辑与报告渲染。
- `tests/test_data_fetcher.py`：修改，增加对损益表提取的单元测试。
- `tests/test_ncav_analyzer.py`：修改，增加对盈利计算的单元测试。

---

## 2. 实施任务分解

### Task 1: 搭建里程碑 2 的 Obsidian 知识库骨架

**Files:**
- Create: `10_理论研究/12_真实盈利能力评估.md`
- Create: `20_案例分析/_template_earning_power.md`
- Create: `30_我的持仓与观测/盈利能力观测看板.md`

- [ ] **Step 1: 创建理论笔记 `10_理论研究/12_真实盈利能力评估.md`**
  写入理论笔记内容：
  ```markdown
  # 真实盈利能力评估 (Earning Power)

  ## 1. 为什么关注盈利稳定性
  格雷厄姆认为，单年利润极其不可靠，只有连续数年稳定的盈利能力才具有内在价值。
  
  ## 2. 核心公式
  - 调整后净利润 = 原始净利润 - 非经常性损益
  - 变异系数 (CV) = 调整后净利润的标准差 / 均值
    * CV <= 0.20: 极佳稳定性
    * 0.20 < CV <= 0.45: 中度周期波动
    * CV > 0.45: 高度不稳定
  - 趋势系数 (Trend) = (Y1+Y2)/(Y3+Y4) - 1
  ```

- [ ] **Step 2: 创建报告模板 `20_案例分析/_template_earning_power.md`**
  写入模板内容：
  ```markdown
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
  | 年度 | 原始净利润 (百万) | 非经常性项目 (百万) | 调整后净利润 (百万) | 稀释每股收益 (EPS) |
  | --- | --- | --- | --- | --- |
  | Y1 (最新) | ${net_inc_y1} | ${non_rec_y1} | ${adj_net_inc_y1} | ${eps_y1} |
  | Y2 | ${net_inc_y2} | ${non_rec_y2} | ${adj_net_inc_y2} | ${eps_y2} |
  | Y3 | ${net_inc_y3} | ${non_rec_y3} | ${adj_net_inc_y3} | ${eps_y3} |
  | Y4 | ${net_inc_y4} | ${non_rec_y4} | ${adj_net_inc_y4} | ${eps_y4} |
  ```

- [ ] **Step 3: 创建汇总看板 `30_我的持仓与观测/盈利能力观测看板.md`**
  写入 Dataview 看板语法：
  ```markdown
  # 盈利能力观测看板

  ```dataview
  table ticker as "代码", status as "判定状态", avg_eps as "4年均EPS", cv_net_income as "变异系数", graham_pe as "格雷厄姆PE", growth_trend as "趋势(2y/2y)"
  from "20_案例分析"
  where avg_eps != null
  sort cv_net_income asc
  ```
  ```

- [ ] **Step 4: 提交代码**
  ```bash
  git add 10_理论研究/12_真实盈利能力评估.md 20_案例分析/_template_earning_power.md 30_我的持仓与观测/盈利能力观测看板.md
  git commit -m "docs: initialize Milestone 2 templates and theory notes"
  ```

---

### Task 2: 扩展数据抓取模块获取损益表

**Files:**
- Modify: `src/data_fetcher.py`
- Modify: `tests/test_data_fetcher.py`

- [ ] **Step 1: 修改 `tests/test_data_fetcher.py` 增加损益表提取测试**
  在 `TestDataFetcher` 中增加一个 Mock 测试方法：
  ```python
      @patch('yfinance.Ticker')
      def test_get_financial_data_with_income(self, mock_ticker_class):
          mock_ticker = MagicMock()
          mock_ticker_class.return_value = mock_ticker
          
          # 模拟 Balance Sheet
          mock_ticker.quarterly_balance_sheet = pd.DataFrame(
              index=['Total Current Assets', 'Total Liabilities Net Minority Interest'],
              columns=['2026-03-31'],
              data=[[100.0], [50.0]]
          )
          
          # 模拟 Income Statement (4个年度)
          mock_income = pd.DataFrame(
              index=['Net Income', 'Normalized Income', 'Diluted EPS'],
              columns=['2025-12-31', '2024-12-31', '2023-12-31', '2022-12-31'],
              data=[
                  [120.0, 100.0, 80.0, 60.0],
                  [20.0, 0.0, -10.0, 10.0],
                  [3.0, 2.5, 2.0, 1.5]
              ]
          )
          mock_ticker.income_stmt = mock_income
          
          mock_ticker.info = {
              'longName': 'Test Company',
              'currentPrice': 30.0,
              'sharesOutstanding': 10000000
          }
          
          data = get_financial_data("TEST")
          
          # 验证损益数据存在且单位换算正确 (统一为百万)
          self.assertIn('annual_income_stmt', data)
          self.assertEqual(len(data['annual_income_stmt']), 4)
          self.assertEqual(data['annual_income_stmt'][0]['net_income'], 120.0)
          self.assertEqual(data['annual_income_stmt'][0]['non_recurring'], 20.0)
          self.assertEqual(data['annual_income_stmt'][0]['eps'], 3.0)
          self.assertEqual(data['current_price'], 30.0)
  ```

- [ ] **Step 2: 运行测试并确认失败**
  运行：`PYTHONPATH=. pytest tests/test_data_fetcher.py`
  预期：FAIL，因为 `get_financial_data` 返回值中还没有 `annual_income_stmt` 字段。

- [ ] **Step 3: 扩展 `src/data_fetcher.py` 实现**
  修改 `src/data_fetcher.py` 中的 `get_financial_data` 函数：
  ```python
  def get_financial_data(ticker_symbol):
      ticker = yf.Ticker(ticker_symbol)
      bs = ticker.quarterly_balance_sheet
      income_stmt = ticker.income_stmt
      
      def get_row_value(df, row_names, default=0.0):
          # 兼容备选名
          if not isinstance(row_names, list):
              row_names = [row_names]
          for name in row_names:
              if name in df.index:
                  val = df.loc[name].iloc[0]
                  return float(val) if not pd.isna(val) else default
          return default

      info = ticker.info
      company_name = info.get('longName', ticker_symbol)
      price = info.get('currentPrice', 0.0)
      shares = info.get('sharesOutstanding', 0)
      market_cap = price * shares if price and shares else info.get('marketCap', 0.0)
      
      # 提取损益表 4 年的列表数据
      annual_data = []
      if income_stmt is not None and not income_stmt.empty:
          cols = income_stmt.columns[:4] # 只取最近 4 年
          for col in cols:
              col_series = income_stmt[col]
              
              def get_series_val(keys, default=0.0):
                  if not isinstance(keys, list):
                      keys = [keys]
                  for k in keys:
                      if k in col_series.index:
                          val = col_series[k]
                          return float(val) if not pd.isna(val) else default
                  return default
              
              # 匹配净利润、非经常性项目、EPS
              net_inc = get_series_val(['Net Income', 'Net Income Common Stockholders'])
              non_rec = get_series_val(['Normalized Income', 'Non Recurring Items', 'Extraordinary Items'], default=0.0)
              # 注意: yfinance 中 Normalized Income 往往是扣除了非经常损益后的数值。
              # 如果有 Normalized Income，非经常性项目 = Net Income - Normalized Income
              # 我们优先提取这个差值
              norm_inc = get_series_val(['Normalized Income'])
              if norm_inc != 0.0:
                  non_rec_calc = net_inc - norm_inc
              else:
                  non_rec_calc = non_rec
                  
              eps = get_series_val(['Diluted EPS', 'Basic EPS'])
              
              annual_data.append({
                  'year': str(col),
                  'net_income': net_inc / 1000000.0,
                  'non_recurring': non_rec_calc / 1000000.0,
                  'eps': eps
              })
      
      return {
          'ticker': ticker_symbol,
          'company_name': company_name,
          'total_current_assets': get_row_value(bs, ['Current Assets', 'Total Current Assets']),
          'cash_equiv': get_row_value(bs, ['Cash Cash Equivalents And Short Term Investments', 'Cash And Cash Equivalents']),
          'receivables': get_row_value(bs, ['Receivables', 'Net Receivables']),
          'inventory': get_row_value(bs, ['Inventory', 'Net Inventory']),
          'total_liabilities': get_row_value(bs, ['Total Liabilities Net Minority Interest', 'Total Liabilities']),
          'market_cap': float(market_cap) / 1000000.0 if market_cap else 0.0,
          'current_price': float(price) if price else 0.0,
          'annual_income_stmt': annual_data
      }
  ```

- [ ] **Step 4: 运行测试并确认通过**
  运行：`PYTHONPATH=. pytest tests/test_data_fetcher.py`
  预期：PASS。

- [ ] **Step 5: 提交代码**
  ```bash
  git add src/data_fetcher.py tests/test_data_fetcher.py
  git commit -m "feat: extend data_fetcher to retrieve income statement data"
  ```

---

### Task 3: 编写盈利分析与报告生成逻辑

**Files:**
- Modify: `src/ncav_analyzer.py`
- Modify: `tests/test_ncav_analyzer.py`

- [ ] **Step 1: 修改 `tests/test_ncav_analyzer.py` 增加盈利计算与图表生成的测试**
  增加测试方法：
  ```python
      def test_calculate_earning_metrics(self):
          from src.ncav_analyzer import calculate_earning_metrics
          annual_data = [
              {'net_income': 100.0, 'non_recurring': 20.0, 'eps': 2.0},  # Y1: Adj = 80.0
              {'net_income': 90.0, 'non_recurring': 10.0, 'eps': 1.8},   # Y2: Adj = 80.0
              {'net_income': 80.0, 'non_recurring': 0.0, 'eps': 1.6},    # Y3: Adj = 80.0
              {'net_income': 70.0, 'non_recurring': -10.0, 'eps': 80.0}   # Y4: Adj = 80.0
          ]
          raw_data = {
              'ticker': 'TEST',
              'company_name': 'Test Company',
              'current_price': 16.0,
              'annual_income_stmt': annual_data
          }
          
          metrics = calculate_earning_metrics(raw_data)
          self.assertEqual(metrics['avg_net_inc'], 80.0) # 80均值
          self.assertEqual(metrics['cv_net_income'], 0.0) # 标准差为 0
          self.assertEqual(metrics['status'], '稳定盈利型')
          self.assertAlmostEqual(metrics['graham_pe'], 16.0 / 21.35, places=1) # (2+1.8+1.6+80)/4 = 21.35
  ```

- [ ] **Step 2: 运行测试确认失败**
  运行：`PYTHONPATH=. pytest tests/test_ncav_analyzer.py`
  预期：FAIL，找不到 `calculate_earning_metrics`。

- [ ] **Step 3: 扩建 `src/ncav_analyzer.py` 功能**
  添加计算盈利和生成 Mermaid 条形图的函数，并支持命令行 `--mode earning` 参数：
  ```python
  import math

  def calculate_earning_metrics(data):
      stmt = data.get('annual_income_stmt', [])
      price = data.get('current_price', 0.0)
      
      if not stmt or len(stmt) < 4:
          return {
              'ticker': data['ticker'], 'company_name': data['company_name'],
              'avg_net_inc': 0.0, 'avg_eps': 0.0, 'cv_net_income': 99.0,
              'growth_trend': 0.0, 'graham_pe': 999.0, 'status': '数据不足',
              'current_price': price, 'details': []
          }
      
      details = []
      adj_incomes = []
      eps_list = []
      for s in stmt:
          adj_inc = s['net_income'] - s['non_recurring']
          adj_incomes.append(adj_inc)
          eps_list.append(s['eps'])
          details.append({
              'net_income': s['net_income'],
              'non_recurring': s['non_recurring'],
              'adj_income': adj_inc,
              'eps': s['eps']
          })
      
      avg_net_inc = sum(adj_incomes) / 4.0
      avg_eps = sum(eps_list) / 4.0
      
      variance = sum((x - avg_net_inc) ** 2 for x in adj_incomes) / 4.0
      std_dev = math.sqrt(variance)
      cv = std_dev / avg_net_inc if avg_net_inc > 0 else 99.0
      
      denom = adj_incomes[2] + adj_incomes[3]
      trend = (adj_incomes[0] + adj_incomes[1]) / denom - 1.0 if denom != 0 else 0.0
      
      graham_pe = price / avg_eps if avg_eps > 0 else 999.0
      
      has_loss = any(x <= 0 for x in adj_incomes)
      if has_loss:
          status = "剧烈波动/亏损型"
      elif trend < -0.15:
          status = "利润萎缩型"
      elif cv <= 0.20:
          status = "稳定盈利型"
      elif cv <= 0.45:
          status = "周期性波动"
      else:
          status = "剧烈波动/亏损型"
          
      return {
          'ticker': data['ticker'],
          'company_name': data['company_name'],
          'avg_net_inc': round(avg_net_inc, 2),
          'avg_eps': round(avg_eps, 2),
          'cv_net_income': round(cv, 2),
          'growth_trend': f"{trend*100:.1f}%",
          'graham_pe': round(graham_pe, 2),
          'status': status,
          'current_price': price,
          'details': details
      }

  def generate_earning_chart(details):
      chart = "```mermaid\ngraph TB\n"
      for i, d in enumerate(reversed(details)):
          year_lbl = f"Y{4-i}"
          chart += f"    subgraph {year_lbl}\n"
          chart += f"        n{i}[原始净利润: {d['net_income']:.1f}M] --> a{i}[调整后利润: {d['adj_income']:.1f}M]\n"
          chart += f"    end\n"
      chart += "```"
      return chart
  ```

  在 `run_analysis` 函数及主入口中实现：
  ```python
  def run_analysis(ticker_symbol, mode="ncav"):
      raw_data = get_financial_data(ticker_symbol)
      
      if mode == "earning":
          metrics = calculate_earning_metrics(raw_data)
          template_path = "20_案例分析/_template_earning_power.md"
          if not os.path.exists(template_path):
              print(f"Error: Template not found at {template_path}")
              return
          with open(template_path, "r", encoding="utf-8") as f:
              content = f.read()
              
          chart = generate_earning_chart(metrics['details'])
          
          replacements = {
              '${ticker}': metrics['ticker'],
              '${company_name}': metrics['company_name'],
              '${analysis_date}': str(date.today()),
              '${avg_net_inc}': f"{metrics['avg_net_inc']:.2f}",
              '${avg_eps}': f"{metrics['avg_eps']:.2f}",
              '${cv_net_income}': f"{metrics['cv_net_income']:.2f}",
              '${cv_status}': "稳定" if metrics['cv_net_income'] <= 0.20 else "普通波动" if metrics['cv_net_income'] <= 0.45 else "高波动",
              '${growth_trend}': metrics['growth_trend'],
              '${graham_pe}': f"{metrics['graham_pe']:.2f}",
              '${current_price}': f"{metrics['current_price']:.2f}",
              '${status}': metrics['status'],
              '${mermaid_chart}': chart
          }
          
          details = metrics['details']
          for idx in range(4):
              d = details[idx]
              replacements[f'${{net_inc_y{idx+1}}}'] = f"{d['net_income']:.2f}"
              replacements[f'${{non_rec_y{idx+1}}}'] = f"{d['non_recurring']:.2f}"
              replacements[f'${{adj_net_inc_y{idx+1}}}'] = f"{d['adj_income']:.2f}"
              replacements[f'${{eps_y{idx+1}}}'] = f"{d['eps']:.2f}" if d['eps'] is not None else "0.00"
              
          for k, v in replacements.items():
              rendered = content.replace(k, v)
              content = rendered
              
          out_file = f"20_案例分析/{date.today()}_{ticker_symbol}_盈利分析.md"
          with open(out_file, "w", encoding="utf-8") as f:
              f.write(rendered)
          print(f"Earning analysis complete. Report: {out_file}")
      else:
          # 保持原 NCAV 逻辑不变
          ...
  ```

- [ ] **Step 4: 运行所有测试并确保通过**
  运行：`PYTHONPATH=. pytest`
  预期：所有测试全部通过（共 4 个用例）。

- [ ] **Step 5: 提交代码**
  ```bash
  git add src/ncav_analyzer.py tests/test_ncav_analyzer.py
  git commit -m "feat: extend ncav_analyzer with earning power mode and metrics calculation"
  ```

---

### Task 4: 实战运行与 Obsidian 联动验证

**Files:**
- Modify: `30_我的持仓与观测/盈利能力观测看板.md`

- [ ] **Step 1: 实战分析 INTC（英特尔）盈利能力**
  运行：`PYTHONPATH=. python src/ncav_analyzer.py --ticker INTC --mode earning`
  预期：输出成功并生成 `20_案例分析/YYYY-MM-DD_INTC_盈利分析.md`。

- [ ] **Step 2: 实战分析 AAPL（苹果）盈利能力**
  运行：`PYTHONPATH=. python src/ncav_analyzer.py --ticker AAPL --mode earning`
  预期：输出成功并生成 `20_案例分析/YYYY-MM-DD_AAPL_盈利分析.md`。

- [ ] **Step 3: 检查 Obsidian 中 Dataview 渲染**
  打开 Obsidian 确认：
  - 英特尔与苹果的盈利分析报告内容渲染正常，包含了剔除水分对比的 Mermaid 拓扑图。
  - `盈利能力观测看板.md` 的 Dataview 列表正常拉取两家公司，并按变异系数从低到高排列。

- [ ] **Step 4: 提交生成的真实案例报告**
  ```bash
  git add 20_案例分析/
  git commit -m "test: run test earning analyses on INTC and AAPL to verify layout"
  ```
