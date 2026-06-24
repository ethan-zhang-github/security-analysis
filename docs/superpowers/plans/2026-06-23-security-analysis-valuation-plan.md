# 格雷厄姆《证券分析》- 内在价值与估值模型实施计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 扩展现有的财务分析工具，使其能够动态拉取 10 年期美债收益率作为无风险折现率，计算默认复合年化增长率（ CAGR 并施加 15% 上限），计算每股内在价值并生成 G 轴与 Y 轴的敏感度估值矩阵报告，最终在 Obsidian 看板中实现多股横向对比。

**Architecture:** 
1. 扩展 `src/data_fetcher.py` 动态拉取符号 `^TNX` 获取美债收益率；
2. 扩建 `src/ncav_analyzer.py` 支持 `--mode valuation`，处理 CAGR、美债折现、判定安全边际、生成 HTML/Markdown 二维敏感度表格；
3. 将分析结果与对比条形图以 Markdown 形式写入个股估值报告，配合 Obsidian 的 Dataview 展示估值对比看板。

**Tech Stack:** Python 3, `yfinance`, `pytest`, Markdown, Obsidian (Mermaid, Dataview)

---

## 1. 拟创建及修改的文件列表

- `10_理论研究/13_内在价值与估值模型.md`：新增，记录格雷厄姆修正估值理论。
- `20_案例分析/_template_valuation.md`：新增，估值分析报告的 Markdown 模板。
- `30_我的持仓与观测/估值对比看板.md`：新增，Dataview 汇总看板。
- `src/data_fetcher.py`：修改，增加十年期国债收益率的提取。
- `src/ncav_analyzer.py`：修改，增加 Valuation 模式、计算逻辑、敏感度矩阵生成与报告渲染。
- `tests/test_data_fetcher.py`：修改，增加对美债利率提取的单元测试。
- `tests/test_ncav_analyzer.py`：修改，增加对内在价值与 CAGR 估值的单元测试。

---

## 2. 实施任务分解

### Task 1: 搭建里程碑 3 的 Obsidian 知识库骨架

**Files:**
- Create: `10_理论研究/13_内在价值与估值模型.md`
- Create: `20_案例分析/_template_valuation.md`
- Create: `30_我的持仓与观测/估值对比看板.md`

- [ ] **Step 1: 创建理论笔记 `10_理论研究/13_内在价值与估值模型.md`**
  写入理论笔记：
  ```markdown
  # 内在价值与估值模型

  ## 1. 经典估值公式
  $$内在价值 = \frac{EPS \times (8.5 + 2G) \times 4.4}{Y}$$
  - $EPS$：4年平均调整后每股收益。
  - $G$：预期未来 7-10 年年均增长率。
  - $Y$：十年期国债收益率（当前无风险利率）。
  
  ## 2. 安全边际判定
  - 股价 / 内在价值 <= 0.67: 黄金安全边际
  - 股价 / 内在价值 <= 0.85: 具备安全边际
  - 股价 / 内在价值 > 1.15: 估值偏高
  ```

- [ ] **Step 2: 创建报告模板 `20_案例分析/_template_valuation.md`**
  写入模板：
  ```markdown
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
  ```

- [ ] **Step 3: 创建汇总看板 `30_我的持仓与观测/估值对比看板.md`**
  写入 Dataview 看板文件：
  ```markdown
  # 估值对比看板

  ```dataview
  table ticker as "代码", status as "估值状态", current_price as "当前股价", graham_value as "内在价值", undervaluation_ratio as "股价/价值比率", ten_year_treasury_rate as "美债收益率Y"
  from "20_案例分析"
  where graham_value != null
  sort undervaluation_ratio asc
  ```
  ```

- [ ] **Step 4: 提交代码**
  ```bash
  git add 10_理论研究/13_内在价值与估值模型.md 20_案例分析/_template_valuation.md 30_我的持仓与观测/估值对比看板.md
  git commit -m "docs: initialize Milestone 3 templates and notes"
  ```

---

### Task 2: 扩展数据抓取模块获取无风险利率

**Files:**
- Modify: `src/data_fetcher.py`
- Modify: `tests/test_data_fetcher.py`

- [ ] **Step 1: 修改 `tests/test_data_fetcher.py` 增加美债收益率获取测试**
  在 `TestDataFetcher` 中增加一个 Mock 测试方法：
  ```python
      @patch('yfinance.Ticker')
      def test_get_financial_data_with_treasury(self, mock_ticker_class):
          # 我们需要 Patch 两次 Ticker，第一次是 TEST 股票，第二次是 ^TNX 债券
          # 为此，让 mock_ticker_class 配合不同的输入返回不同的 mock 实例
          mock_stock_ticker = MagicMock()
          mock_tnx_ticker = MagicMock()
          
          def side_effect(symbol):
              if symbol == "^TNX":
                  return mock_tnx_ticker
              return mock_stock_ticker
              
          mock_ticker_class.side_effect = side_effect
          
          # 模拟股票的资产负债表与股价
          mock_stock_ticker.quarterly_balance_sheet = pd.DataFrame(
              index=['Total Current Assets', 'Total Liabilities Net Minority Interest'],
              columns=['2026-03-31'],
              data=[[100.0], [50.0]]
          )
          mock_stock_ticker.info = {
              'longName': 'Stock Company',
              'currentPrice': 10.0,
              'sharesOutstanding': 1000000
          }
          
          # 模拟 ^TNX 收益率报价为 4.25%
          mock_tnx_ticker.info = {
              'currentPrice': 4.25
          }
          
          # 确保 income_stmt 存在防止报错
          mock_stock_ticker.income_stmt = pd.DataFrame()
          
          data = get_financial_data("TEST")
          
          self.assertEqual(data['ticker'], "TEST")
          self.assertEqual(data['treasury_yield'], 4.25)
  ```

- [ ] **Step 2: 运行测试并确认失败**
  运行：`PYTHONPATH=. pytest tests/test_data_fetcher.py -k test_get_financial_data_with_treasury`
  预期：FAIL，因为 `get_financial_data` 返回值中还没有 `treasury_yield` 字段。

- [ ] **Step 3: 扩展 `src/data_fetcher.py` 实现**
  修改 `src/data_fetcher.py`，加入对 `^TNX` 利率的动态抓取，并在失败时提供回退值：
  ```python
  def get_financial_data(ticker_symbol):
      # 动态拉取十年期美债利率 Y (即 ^TNX)
      try:
          tnx = yf.Ticker("^TNX")
          tnx_price = tnx.info.get('currentPrice', None)
          treasury_yield = float(tnx_price) if tnx_price is not None else 4.5
      except Exception:
          treasury_yield = 4.5

      ticker = yf.Ticker(ticker_symbol)
      bs = ticker.quarterly_balance_sheet
      income_stmt = ticker.income_stmt
      
      # 安全获取 DataFrame 某一行的辅助方法
      def get_row_value(df, row_names, default=0.0):
          if isinstance(row_names, list) is False:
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
      
      # 提取损益表 4 年的列表数据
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
              
              annual_data.append({
                  'year': str(col),
                  'net_income': net_inc / 1000000.0,
                  'non_recurring': non_rec_calc / 1000000.0,
                  'eps': eps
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
          'treasury_yield': treasury_yield
      }
  ```

- [ ] **Step 4: 运行所有测试验证通过**
  运行：`PYTHONPATH=. pytest tests/test_data_fetcher.py`
  预期：全部通过（共 3 个用例）。

- [ ] **Step 5: 提交代码**
  ```bash
  git add src/data_fetcher.py tests/test_data_fetcher.py
  git commit -m "feat: fetch US 10-year treasury yield from ^TNX for discounting"
  ```

---

### Task 3: 编写内在价值计算与报告生成引擎

**Files:**
- Modify: `src/ncav_analyzer.py`
- Modify: `tests/test_ncav_analyzer.py`

- [ ] **Step 1: 修改 `tests/test_ncav_analyzer.py` 增加估值计算测试**
  在 `TestNCAVAnalyzer` 中增加测试用例：
  ```python
      def test_calculate_valuation_metrics(self):
          from src.ncav_analyzer import calculate_valuation_metrics
          annual_data = [
              {'net_income': 100.0, 'non_recurring': 0.0, 'eps': 2.0},  # Y1
              {'net_income': 90.0, 'non_recurring': 0.0, 'eps': 1.8},   # Y2
              {'net_income': 80.0, 'non_recurring': 0.0, 'eps': 1.6},   # Y3
              {'net_income': 70.0, 'non_recurring': 0.0, 'eps': 1.0}    # Y4
          ]
          raw_data = {
              'ticker': 'TEST',
              'company_name': 'Test Company',
              'current_price': 20.0,
              'annual_income_stmt': annual_data,
              'treasury_yield': 4.4
          }
          
          metrics = calculate_valuation_metrics(raw_data)
          self.assertEqual(metrics['default_g'], 15.0)
          
          self.assertAlmostEqual(metrics['graham_value'], 61.6)
          self.assertAlmostEqual(metrics['undervaluation_ratio'], 0.32)
          self.assertEqual(metrics['status'], '极度低估(黄金安全边际)')
  ```

- [ ] **Step 2: 运行测试并确认失败**
  运行：`PYTHONPATH=. pytest tests/test_ncav_analyzer.py`
  预期：FAIL，找不到 `calculate_valuation_metrics`。

- [ ] **Step 3: 扩展 `src/ncav_analyzer.py` 估值逻辑**
  在 `src/ncav_analyzer.py` 中编写 `calculate_valuation_metrics`，`generate_sensitivity_table`，`generate_valuation_chart`，并修改 `run_analysis` 支持 `--mode valuation` 模式：
  ```python
  def calculate_valuation_metrics(data):
      stmt = data.get('annual_income_stmt', [])
      price = data.get('current_price', 0.0)
      y_rate = data.get('treasury_yield', 4.5)
      
      if not stmt or len(stmt) < 4:
          return {
              'ticker': data['ticker'], 'company_name': data['company_name'],
              'current_price': price, 'avg_eps': 0.0, 'default_g': 0.0,
              'treasury_y': y_rate, 'graham_value': 0.0, 'undervaluation_ratio': 999.0,
              'status': '数据不足'
          }
      
      eps_list = [s['eps'] if s['eps'] is not None else 0.0 for s in stmt]
      avg_eps = sum(eps_list) / 4.0
      
      eps_y1 = eps_list[0]
      eps_y4 = eps_list[3]
      
      default_g = 0.0
      if eps_y1 > 0.0 and eps_y4 > 0.0:
          try:
              cagr = (eps_y1 / eps_y4) ** (1.0 / 3.0) - 1.0
              default_g = max(0.0, min(cagr * 100.0, 15.0))
          except Exception:
              default_g = 0.0
              
      def calculate_value(eps, g, y):
          if eps <= 0.0 or y <= 0.0:
              return 0.0
          return (eps * (8.5 + 2.0 * g) * 4.4) / y

      graham_val = calculate_value(avg_eps, default_g, y_rate)
      underval_ratio = price / graham_val if graham_val > 0.0 else 999.0
      
      if graham_val <= 0.0:
          status = "估值偏高/无价值"
      elif underval_ratio <= 0.67:
          status = "极度低估(黄金安全边际)"
      elif underval_ratio <= 0.85:
          status = "具备安全边际"
      elif underval_ratio <= 1.15:
          status = "估值合理"
      else:
          status = "估值偏高"
          
      return {
          'ticker': data['ticker'],
          'company_name': data['company_name'],
          'current_price': price,
          'avg_eps': round(avg_eps, 2),
          'default_g': round(default_g, 2),
          'treasury_y': round(y_rate, 2),
          'graham_value': round(graham_val, 2),
          'undervaluation_ratio': round(underval_ratio, 2),
          'status': status
      }

  def generate_sensitivity_table(avg_eps):
      g_list = [0.0, 3.0, 5.0, 8.0, 12.0]
      y_list = [3.0, 4.0, 5.0, 6.0]
      
      table = "| 预期增长率 G \\ 美债收益率 Y | 3.0% | 4.0% | 5.0% | 6.0% |\n"
      table += "| --- | --- | --- | --- | --- |\n"
      
      for g in g_list:
          row = f"| **{g:.1f}%** |"
          for y in y_list:
              if avg_eps <= 0:
                  val = 0.0
              else:
                  val = (avg_eps * (8.5 + 2.0 * g) * 4.4) / y
              row += f" ${val:.2f} |"
          table += row + "\n"
      return table

  def generate_valuation_chart(price, value):
      max_val = max(price, value, 1.0)
      scale = 100.0 / max_val
      
      price_scaled = int(price * scale)
      value_scaled = int(value * scale)
      
      chart = f"""```mermaid
  gantt
      title 股价与内在价值对比 (相对比例)
      dateFormat  X
      axisFormat %s
      
      section 价值对比
      格雷厄姆内在价值 : active, 0, {value_scaled}
      当前股价 : crit, 0, {price_scaled}
  ```"""
      return chart
  ```

  修改 `run_analysis` 支持 `--mode valuation` 渲染：
  ```python
  def run_analysis(ticker_symbol, mode="ncav"):
      raw_data = get_financial_data(ticker_symbol)
      out_dir = "20_案例分析"
      os.makedirs(out_dir, exist_ok=True)
      
      if mode == "valuation":
          metrics = calculate_valuation_metrics(raw_data)
          template_path = "20_案例分析/_template_valuation.md"
          if not os.path.exists(template_path):
              print(f"错误: 在 {template_path} 未找到模板文件")
              return
              
          with open(template_path, "r", encoding="utf-8") as f:
              content = f.read()
              
          chart = generate_valuation_chart(metrics['current_price'], metrics['graham_value'])
          matrix = generate_sensitivity_table(metrics['avg_eps'])
          
          replacements = {
              '${ticker}': metrics['ticker'],
              '${company_name}': metrics['company_name'],
              '${analysis_date}': str(date.today()),
              '${current_price}': f"{metrics['current_price']:.2f}",
              '${avg_eps}': f"{metrics['avg_eps']:.2f}",
              '${default_g}': f"{metrics['default_g']:.2f}",
              '${treasury_y}': f"{metrics['treasury_y']:.2f}",
              '${graham_value}': f"{metrics['graham_value']:.2f}",
              '${undervaluation_ratio}': f"{metrics['undervaluation_ratio']:.2f}",
              '${undervaluation_ratio_pct}': f"{int(metrics['undervaluation_ratio'] * 100)}",
              '${status}': metrics['status'],
              '${mermaid_chart}': chart,
              '${sensitivity_matrix}': matrix
          }
          
          rendered = content
          for k, v in replacements.items():
              rendered = rendered.replace(k, v)
              
          out_file = os.path.join(out_dir, f"{date.today()}_{ticker_symbol}_估值分析.md")
          with open(out_file, "w", encoding="utf-8") as f:
              f.write(rendered)
          print(f"估值分析完成。报告已生成至: {out_file}")
      elif mode == "earning":
          ...
  ```
  *(注：在 `__main__` 解析器中调整 `--mode` 包含 `valuation` 选择)*

- [ ] **Step 4: 运行所有测试确认通过**
  运行：`PYTHONPATH=. pytest`
  预期：6 个单元测试全部通过。

- [ ] **Step 5: 提交代码**
  ```bash
  git add src/ncav_analyzer.py tests/test_ncav_analyzer.py
  git commit -m "feat: implement Graham Growth Valuation Model with sensitivity matrix"
  ```

---

### Task 4: 实战运行与 Obsidian 联动验证

**Files:**
- Modify: `30_我的持仓与观测/估值对比看板.md`

- [ ] **Step 1: 实战分析 INTC（英特尔）估值**
  运行：`PYTHONPATH=. python3 src/ncav_analyzer.py --ticker INTC --mode valuation`
  预期：输出成功并生成 `20_案例分析/YYYY-MM-DD_INTC_估值分析.md`。

- [ ] **Step 2: 实战分析 AAPL（苹果）估值**
  运行：`PYTHONPATH=. python3 src/ncav_analyzer.py --ticker AAPL --mode valuation`
  预期：输出成功并生成 `20_案例分析/YYYY-MM-DD_AAPL_估值分析.md`。

- [ ] **Step 3: 检查 Obsidian 看板汇总效果**
  打开 Obsidian 确认：
  - 看板 `估值对比看板.md` 能否自动根据 Dataview 语法抓取以上两篇报告的数据并横向比对。
  - 报告中的敏感度网格输出正常。

- [ ] **Step 4: 提交生成的真实案例报告**
  ```bash
  git add 20_案例分析/
  git commit -m "test: run test valuation analyses on INTC and AAPL to verify layout"
  ```
