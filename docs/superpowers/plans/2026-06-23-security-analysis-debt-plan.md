# 格雷厄姆《证券分析》- 债务与财务安全分析实施计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 扩展财务分析系统，使其能够提取上市公司总资产、无形资产与商誉、流动负债、EBIT 与利息费用，计算流动比率、速动比率、利息保障倍数与有形净资产负债率，给出 Tier 1 至 Tier 4 财务评级，并自动生成财务防线分析报告与 Obsidian 汇总看板。

**Architecture:** 
1. 扩展 `src/data_fetcher.py` 获取总资产、商誉无形、流动负债、息税前利润 (EBIT) 与利息费用；
2. 扩建 `src/ncav_analyzer.py` 支持 `--mode debt`，计算短期、中期、长期债务防线指标并进行四级评级；
3. 将分析结果与有形资产负债 Mermaid 可视化图以 Markdown 形式写入财务安全报告，配合 Obsidian 展示财务安全看板。

**Tech Stack:** Python 3, `yfinance`, `pytest`, Markdown, Obsidian (Mermaid, Dataview)

---

## 1. 拟创建及修改的文件列表

- `10_理论研究/14_债务与财务安全边界.md`：新增，记录债务安全理论。
- `20_案例分析/_template_debt.md`：新增，财务安全报告的 Markdown 模板。
- `30_我的持仓与观测/财务安全看板.md`：新增，Dataview 汇总看板。
- `src/data_fetcher.py`：修改，增加商誉、流动负债、EBIT 与利息费用的匹配提取。
- `src/ncav_analyzer.py`：修改，增加 Debt 模式、计算与评级逻辑、报告渲染。
- `tests/test_data_fetcher.py`：修改，增加对新负债/利润科目匹配的单元测试。
- `tests/test_ncav_analyzer.py` : 修改，增加对债务指标计算与四级状态判定的单元测试。

---

## 2. 实施任务分解

### Task 1: 搭建里程碑 4 的 Obsidian 知识库骨架

**Files:**
- Create: `10_理论研究/14_债务与财务安全边界.md`
- Create: `20_案例分析/_template_debt.md`
- Create: `30_我的持仓与观测/财务安全看板.md`

- [ ] **Step 1: 创建理论笔记 `10_理论研究/14_债务与财务安全边界.md`**
  写入理论笔记：
  ```markdown
  # 债务与财务安全边界

  ## 1. 偿债能力三维防线
  - **短期流动性**：流动比率（流动资产/流动负债）应 >= 2.0；速动比率应 >= 1.0。
  - **中期收益保障**：利息保障倍数（EBIT/利息费用）应 >= 4.0。
  - **长期实体资产防线**：有形资产净值（总资产 - 负债 - 商誉无形）应覆盖总债务。

  ## 2. 安全等级划分
  - **Tier 1 (财务坚如磐石)**：利息保障倍数 >= 4.0 且 流动比率 >= 2.0，且总负债/有形净资产 <= 0.5。
  - **Tier 2 (财务稳健)**：利息保障倍数 >= 4.0 且 流动比率 >= 2.0。
  - **Tier 3 (防线薄弱)**：任一指标未达标（流动比率 < 2.0 或 利息保障倍数 < 4.0），但均 >= 1.0。
  - **Tier 4 (高危债务危机)**：利息保障倍数 < 1.0 或 流动比率 < 1.0 或 资不抵债。
  ```

- [ ] **Step 2: 创建报告模板 `20_案例分析/_template_debt.md`**
  写入模板：
  ```markdown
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
  ```

- [ ] **Step 3: 创建汇总看板 `30_我的持仓与观测/财务安全看板.md`**
  写入 Dataview 看板文件：
  ```markdown
  # 财务安全看板

  ```dataview
  table ticker as "代码", status as "安全防线评级", interest_coverage as "利息保障倍数", current_ratio as "流动比率", quick_ratio as "速动比率", debt_to_tangible_ratio as "负债/有形净资产", tangible_net_worth as "有形净资产"
  from "20_案例分析"
  where interest_coverage != null
  sort status asc
  ```
  ```

- [ ] **Step 4: 提交代码**
  ```bash
  git add 10_理论研究/14_债务与财务安全边界.md 20_案例分析/_template_debt.md 30_我的持仓与观测/财务安全看板.md
  git commit -m "docs: initialize Milestone 4 templates and notes"
  ```

---

### Task 2: 扩展数据抓取模块获取负债、商誉及利息相关科目

**Files:**
- Modify: `src/data_fetcher.py`
- Modify: `tests/test_data_fetcher.py`

- [ ] **Step 1: 修改 `tests/test_data_fetcher.py` 增加债务与利息字段提取测试**
  在 `TestDataFetcher` 中增加 Mock 测试：
  ```python
      @patch('yfinance.Ticker')
      def test_get_financial_data_with_debt_metrics(self, mock_ticker_class):
          mock_stock_ticker = MagicMock()
          mock_tnx_ticker = MagicMock()
          
          def side_effect(symbol):
              if symbol == "^TNX":
                  return mock_tnx_ticker
              return mock_stock_ticker
              
          mock_ticker_class.side_effect = side_effect
          
          # 模拟股票的资产负债表与损益表
          mock_stock_ticker.quarterly_balance_sheet = pd.DataFrame(
              index=[
                  'Total Current Assets', 'Total Liabilities Net Minority Interest',
                  'Total Assets', 'Goodwill And Other Intangible Assets', 'Total Current Liabilities'
              ],
              columns=['2026-03-31'],
              data=[[100.0], [50.0], [200.0], [20.0], [40.0]]
          )
          
          # 模拟年度损益表
          mock_income = pd.DataFrame(
              index=['EBIT', 'Interest Expense', 'Diluted EPS'],
              columns=['2025-12-31', '2024-12-31', '2023-12-31', '2022-12-31'],
              data=[
                  [40.0, 30.0, 20.0, 10.0],
                  [5.0, 4.0, 3.0, 2.0],
                  [1.0, 0.8, 0.6, 0.4]
              ]
          )
          mock_stock_ticker.income_stmt = mock_income
          
          mock_stock_ticker.info = {
              'longName': 'Stock Company',
              'currentPrice': 10.0,
              'sharesOutstanding': 1000000
          }
          
          # 模拟 ^TNX
          mock_tnx_ticker.info = {'currentPrice': 4.0}
          
          data = get_financial_data("TEST")
          
          self.assertEqual(data['total_assets'], 0.0002)
          self.assertEqual(data['intangibles'], 0.00002)
          self.assertEqual(data['current_liabilities'], 0.00004)
          self.assertEqual(data['annual_income_stmt'][0]['ebit'], 40.0)
  ```

- [ ] **Step 2: 运行测试并确认失败**
  运行：`PYTHONPATH=. pytest tests/test_data_fetcher.py -k test_get_financial_data_with_debt_metrics`
  预期：FAIL，无 `total_assets`, `intangibles` 等字段。

- [ ] **Step 3: 扩展 `src/data_fetcher.py` 实现**
  修改 `src/data_fetcher.py` 补充债务负债相关科目的抓取逻辑：
  ```python
  def get_financial_data(ticker_symbol):
      try:
          tnx = yf.Ticker("^TNX")
          tnx_price = tnx.info.get('currentPrice', None)
          treasury_yield = float(tnx_price) if tnx_price is not None else 4.5
      except Exception:
          treasury_yield = 4.5

      ticker = yf.Ticker(ticker_symbol)
      bs = ticker.quarterly_balance_sheet
      income_stmt = ticker.income_stmt
      
      def get_row_value(df, row_names, default=0.0):
          if not isinstance(row_names, list):
              row_names = [row_names]
          for row_name in row_names:
              if row_name in df.index:
                  val = df.loc[row_name]
                  if hasattr(val, 'iloc'):
                      val = val.iloc[0]
                  return float(val) if not pd.isna(val) else default
          return default

      info = ticker.info
      company_name = info.get('longName', ticker_symbol)
      price = info.get('currentPrice', 0.0)
      shares = info.get('sharesOutstanding', 0)
      market_cap = price * shares if price and shares else info.get('marketCap', 0.0)
      
      annual_data = []
      if income_stmt is not None and not income_stmt.empty:
          cols = income_stmt.columns[:4]
          for col in cols:
              col_series = income_stmt[col]
              
              def get_series_val(keys, default=0.0):
                  if not isinstance(keys, list):
                      keys = [keys]
                  for k in keys:
                      if k in col_series.index:
                          val = col_series[k]
                          if hasattr(val, 'iloc'):
                              val = val.iloc[0]
                          return float(val) if not pd.isna(val) else default
                  return default
              
              net_inc = get_series_val(['Net Income', 'Net Income Common Stockholders'])
              non_rec = get_series_val(['Normalized Income', 'Non Recurring Items', 'Extraordinary Items'], default=0.0)
              
              norm_inc = get_series_val(['Normalized Income'])
              if norm_inc != 0.0:
                  non_rec_calc = net_inc - norm_inc
              else:
                  non_rec_calc = non_rec
                  
              eps = get_series_val(['Diluted EPS', 'Basic EPS'])
              ebit = get_series_val(['EBIT', 'Operating Income'])
              interest = get_series_val(['Interest Expense', 'Interest Expense Non Operating'], default=0.0)
              
              annual_data.append({
                  'year': str(col),
                  'net_income': net_inc / 1000000.0,
                  'non_recurring': non_rec_calc / 1000000.0,
                  'eps': eps,
                  'ebit': ebit / 1000000.0,
                  'interest_expense': interest / 1000000.0
              })
              
      return {
          'ticker': ticker_symbol,
          'company_name': company_name,
          'total_current_assets': get_row_value(bs, ['Current Assets', 'Total Current Assets']) / 1000000.0,
          'cash_equiv': get_row_value(bs, ['Cash Cash Equivalents And Short Term Investments', 'Cash And Cash Equivalents']) / 1000000.0,
          'receivables': get_row_value(bs, ['Receivables', 'Accounts Receivable']) / 1000000.0,
          'inventory': get_row_value(bs, 'Inventory') / 1000000.0,
          'total_liabilities': get_row_value(bs, ['Total Liabilities Net Minority Interest', 'Total Liabilities']) / 1000000.0,
          'market_cap': float(market_cap) / 1000000.0 if market_cap else 0.0,
          'current_price': float(price) if price else 0.0,
          'annual_income_stmt': annual_data,
          'treasury_yield': treasury_yield,
          
          'total_assets': get_row_value(bs, ['Total Assets']) / 1000000.0,
          'intangibles': get_row_value(bs, ['Goodwill And Other Intangible Assets', 'Goodwill', 'Intangible Assets', 'Other Intangible Assets'], default=0.0) / 1000000.0,
          'current_liabilities': get_row_value(bs, ['Total Current Liabilities', 'Current Liabilities']) / 1000000.0
      }
  ```

- [ ] **Step 4: 运行所有测试验证通过**
  运行：`PYTHONPATH=. pytest tests/test_data_fetcher.py`
  预期：全部通过（共 4 个用例）。

- [ ] **Step 5: 提交代码**
  ```bash
  git add src/data_fetcher.py tests/test_data_fetcher.py
  git commit -m "feat: fetch goodwill, assets, ebit and interest for debt safety analysis"
  ```

---

### Task 3: 编写债务防线评级与报告生成逻辑

**Files:**
- Modify: `src/ncav_analyzer.py`
- Modify: `tests/test_ncav_analyzer.py`

- [ ] **Step 1: 修改 `tests/test_ncav_analyzer.py` 增加债务安全计算与评级测试**
  在 `TestNCAVAnalyzer` 中增加测试用例：
  ```python
      def test_calculate_debt_metrics(self):
          from src.ncav_analyzer import calculate_debt_metrics
          annual_data = [
              {'net_income': 100.0, 'non_recurring': 0.0, 'eps': 2.0, 'ebit': 50.0, 'interest_expense': 10.0},
              {'net_income': 80.0, 'non_recurring': 0.0, 'eps': 1.6, 'ebit': 40.0, 'interest_expense': 10.0},
              {'net_income': 80.0, 'non_recurring': 0.0, 'eps': 1.6, 'ebit': 40.0, 'interest_expense': 10.0},
              {'net_income': 80.0, 'non_recurring': 0.0, 'eps': 1.6, 'ebit': 40.0, 'interest_expense': 10.0}
          ]
          raw_data = {
              'ticker': 'TEST',
              'company_name': 'Test Company',
              'current_price': 10.0,
              'annual_income_stmt': annual_data,
              'total_current_assets': 100.0,
              'cash_equiv': 40.0,
              'receivables': 20.0,
              'total_liabilities': 60.0,
              'total_assets': 200.0,
              'intangibles': 20.0,
              'current_liabilities': 40.0
          }
          
          metrics = calculate_debt_metrics(raw_data)
          self.assertEqual(metrics['interest_coverage'], 5.0)
          self.assertEqual(metrics['current_ratio'], 2.5)
          self.assertEqual(metrics['tangible_net_worth'], 120.0)
          self.assertEqual(metrics['debt_to_tangible_ratio'], 0.5)
          self.assertEqual(metrics['status'], '财务坚如磐石(Tier 1)')
  ```

- [ ] **Step 2: 运行测试并确认失败**
  运行：`PYTHONPATH=. pytest tests/test_ncav_analyzer.py`
  预期：FAIL，找不到 `calculate_debt_metrics`。

- [ ] **Step 3: 扩展 `src/ncav_analyzer.py` 债务计算逻辑**
  编写 `calculate_debt_metrics`，`generate_debt_chart`，并修改 `run_analysis` 支持 `--mode debt`：
  ```python
  def calculate_debt_metrics(data):
      stmt = data.get('annual_income_stmt', [])
      tc_assets = data.get('total_current_assets', 0.0)
      cash = data.get('cash_equiv', 0.0)
      rec = data.get('receivables', 0.0)
      liab = data.get('total_liabilities', 0.0)
      total_assets = data.get('total_assets', 0.0)
      intangibles = data.get('intangibles', 0.0)
      c_liab = data.get('current_liabilities', 0.0)
      price = data.get('current_price', 0.0)
      
      current_ratio = tc_assets / c_liab if c_liab > 0 else 999.0
      quick_ratio = (cash + rec) / c_liab if c_liab > 0 else 999.0
      
      ebit = 0.0
      interest = 0.0
      if stmt and len(stmt) > 0:
          ebit = stmt[0].get('ebit', 0.0)
          interest = stmt[0].get('interest_expense', 0.0)
          
      if interest > 0.0:
          interest_coverage = ebit / interest if ebit > 0.0 else 0.0
      elif interest == 0.0:
          interest_coverage = 999.0
      else:
          interest_coverage = 0.0
          
      tangible_assets = total_assets - intangibles
      tangible_net_worth = tangible_assets - liab
      debt_to_tangible = liab / tangible_net_worth if tangible_net_worth > 0.0 else 999.0
      
      if interest_coverage < 1.0 or current_ratio < 1.0 or tangible_net_worth <= 0.0:
          status = "高危债务危机(Tier 4)"
      elif interest_coverage >= 4.0 and current_ratio >= 2.0 and tangible_net_worth > 0.0 and debt_to_tangible <= 0.5:
          status = "财务坚如磐石(Tier 1)"
      elif interest_coverage >= 4.0 and current_ratio >= 2.0:
          status = "财务稳健(Tier 2)"
      else:
          status = "防线薄弱(Tier 3)"
          
      return {
          'ticker': data['ticker'],
          'company_name': data['company_name'],
          'interest_coverage': round(interest_coverage, 2),
          'current_ratio': round(current_ratio, 2),
          'quick_ratio': round(quick_ratio, 2),
          'total_assets': round(total_assets, 2),
          'intangibles': round(intangibles, 2),
          'tangible_assets': round(tangible_assets, 2),
          'total_liabilities': round(liab, 2),
          'tangible_net_worth': round(tangible_net_worth, 2),
          'debt_to_tangible_ratio': round(debt_to_tangible, 2),
          'status': status,
          'current_price': price,
          'ebit': round(ebit, 2),
          'interest_expense': round(interest, 2)
      }

  def generate_debt_chart(total_assets, intangibles, total_liabilities, tangible_net_worth):
      max_val = max(total_assets, 1.0)
      scale = 100.0 / max_val
      
      assets_scaled = int(total_assets * scale)
      water_scaled = int(intangibles * scale)
      liab_scaled = int(total_liabilities * scale)
      net_scaled = max(0, int(tangible_net_worth * scale))
      
      chart = f"""```mermaid
  gantt
      title 资产负债结构与有形净资产拆解
      dateFormat  X
      axisFormat %s
      
      section 资产构成
      总资产(含水分) : active, 0, {assets_scaled}
      商誉与无形水分 : active, {assets_scaled - water_scaled}, {assets_scaled}
      
      section 负债与权益
      总负债(杠杆) : active, 0, {liab_scaled}
      有形资产净值(防空洞) : crit, {liab_scaled}, {liab_scaled + net_scaled}
  ```"""
      return chart
  ```

  并在 `run_analysis` 中加入 `mode == "debt"` 处理逻辑与替换规则。

- [ ] **Step 4: 运行所有测试确认通过**
  运行：`PYTHONPATH=. pytest`
  预期：8 个单元测试全部通过。

- [ ] **Step 5: 提交代码**
  ```bash
  git add src/ncav_analyzer.py tests/test_ncav_analyzer.py
  git commit -m "feat: implement Graham Debt Safety and Financial Margin analysis"
  ```

---

### Task 4: 实战运行与 Obsidian 看板联动验证

**Files:**
- Modify: `30_我的持仓与观测/财务安全看板.md`

- [ ] **Step 1: 实战分析 INTC（英特尔）债务防线**
  运行：`PYTHONPATH=. python3 src/ncav_analyzer.py --ticker INTC --mode debt`
  预期：输出成功并生成 `20_案例分析/YYYY-MM-DD_INTC_财务安全.md`。

- [ ] **Step 2: 实战分析 AAPL（苹果）债务防线**
  运行：`PYTHONPATH=. python3 src/ncav_analyzer.py --ticker AAPL --mode debt`
  预期：输出成功并生成 `20_案例分析/YYYY-MM-DD_AAPL_财务安全.md`。

- [ ] **Step 3: 检查 Obsidian 看板汇总与 Mermaid**
  打开 Obsidian 确认：
  - 苹果与英特尔的 `财务安全` 看板自动汇总。
  - 报告中的资产负债杠杆图正常显示。

- [ ] **Step 4: 提交生成的真实案例报告**
  ```bash
  git add 20_案例分析/
  git commit -m "test: run test debt analyses on INTC and AAPL to verify layout"
  ```
