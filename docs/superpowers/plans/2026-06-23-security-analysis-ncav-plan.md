# 格雷厄姆《证券分析》- NCAV 财务分析系统实施计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 构建一个与 Obsidian 笔记库无缝结合的“捡烟蒂（NCAV）”理论学习与自动化财务分析系统。

**Architecture:** 
1. 通过 Python 脚本使用 `yfinance` 拉取公司最新财务报表；
2. 财务引擎计算净流动资产价值 (NCAV) 与清算价值；
3. 将分析结果与图形以 Markdown 形式写入 Obsidian 库指定目录，配合 Obsidian 的 Dataview 插件展示汇总看板。

**Tech Stack:** Python 3, `yfinance`, `pytest`, Markdown, Obsidian (Mermaid, Dataview)

---

## 2. 拟创建及修改的文件列表

- `00_学习大纲.md`：核心学习大纲与进度。
- `10_理论研究/11_捡烟蒂理论与NCAV.md`：记录格雷厄姆 NCAV 理论。
- `20_案例分析/_template_ncav.md`：分析报告的 Markdown 模板。
- `30_我的持仓与观测/烟蒂股观测看板.md`：Dataview 汇总看板。
- `requirements.txt`：Python 依赖定义。
- `src/data_fetcher.py`：数据拉取模块，获取资产负债表与股价。
- `src/ncav_analyzer.py`：核心计算与报告生成脚本。
- `tests/test_data_fetcher.py`：数据拉取模块的单元测试。
- `tests/test_ncav_analyzer.py`：财务计算模块的单元测试。

---

## 2. 实施任务分解

### Task 1: 搭建项目结构与 Obsidian 基础知识库

**Files:**
- Create: `README.md`
- Create: `00_学习大纲.md`
- Create: `10_理论研究/11_捡烟蒂理论与NCAV.md`
- Create: `20_案例分析/_template_ncav.md`
- Create: `30_我的持仓与观测/烟蒂股观测看板.md`

- [ ] **Step 1: 创建项目 `README.md`**
  写入项目基本介绍。
  ```markdown
  # 证券分析学习与实践库
  这是一个系统性学习格雷厄姆《证券分析》的库，结合了理论笔记与自动化财务分析脚本。
  ```

- [ ] **Step 2: 创建 `00_学习大纲.md`**
  写入大纲：
  ```markdown
  # 价值投资学习大纲
  
  - [ ] 里程碑 1：捡烟蒂与资产安全边际 (NCAV) <!-- id: milestone-1 -->
  - [ ] 里程碑 2：真实盈利能力评估 (Earning Power) <!-- id: milestone-2 -->
  - [ ] 里程碑 3：内在价值与估值模型 <!-- id: milestone-3 -->
  - [ ] 里程碑 4：债务与财务安全边界 <!-- id: milestone-4 -->
  ```

- [ ] **Step 3: 创建 `10_理论研究/11_捡烟蒂理论与NCAV.md`**
  写入理论笔记：
  ```markdown
  # 捡烟蒂理论与 NCAV 分析

  ## 1. 核心公式
  $$NCAV = 流动资产总额 - 总负债$$
  
  ## 2. 清算打折率
  - 现金及等价物: 100%
  - 应收账款: 75%
  - 存货: 50%
  - 固定资产及其他非流动资产: 0%
  
  ## 3. 安全边际标准
  当 市值 <= 2/3 * NCAV 时，具备极高安全边际。
  ```

- [ ] **Step 4: 创建 `20_案例分析/_template_ncav.md`**
  写入模板：
  ```markdown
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
  ```

- [ ] **Step 5: 创建 `30_我的持仓与观测/烟蒂股观测看板.md`**
  写入 Dataview 看板文件：
  ```markdown
  # 烟蒂股观测看板

  ```dataview
  table ticker as "代码", status as "状态", ncav_ratio as "市值/NCAV", safety_margin as "安全边际率", analysis_date as "分析日期"
  from "20_案例分析"
  where ticker != null
  sort ncav_ratio asc
  ```
  ```

- [ ] **Step 6: 提交代码**
  ```bash
  git add README.md 00_学习大纲.md 10_理论研究/ 20_案例分析/ 30_我的持仓与观测/
  git commit -m "docs: initialize Obsidian vault folders and templates"
  ```

---

### Task 2: 依赖配置与数据抓取模块

**Files:**
- Create: `requirements.txt`
- Create: `src/data_fetcher.py`
- Create: `tests/test_data_fetcher.py`

- [ ] **Step 1: 创建 `requirements.txt`**
  写入依赖库：
  ```text
  yfinance>=0.2.40
  pytest>=8.0.0
  pandas>=2.0.0
  ```

- [ ] **Step 2: 安装依赖**
  运行：`pip install -r requirements.txt`

- [ ] **Step 3: 编写数据抓取单元测试 `tests/test_data_fetcher.py`**
  编写测试，利用 Mock 模拟 `yfinance` 的 API 返回：
  ```python
  import unittest
  from unittest.mock import MagicMock, patch
  import pandas as pd
  from src.data_fetcher import get_financial_data

  class TestDataFetcher(unittest.TestCase):
      @patch('yfinance.Ticker')
      def test_get_financial_data(self, mock_ticker_class):
          # 模拟 yfinance Ticker 实例
          mock_ticker = MagicMock()
          mock_ticker_class.return_value = mock_ticker
          
          # 模拟资产负债表 DataFrame
          mock_balance_sheet = pd.DataFrame(
              index=[
                  'Total Current Assets',
                  'Cash Cash Equivalents And Short Term Investments',
                  'Receivables',
                  'Inventory',
                  'Total Liabilities Net Minority Interest'
              ],
              columns=['2026-03-31'],
              data=[[100.0], [40.0], [30.0], [20.0], [60.0]]
          )
          mock_ticker.quarterly_balance_sheet = mock_balance_sheet
          
          # 模拟股价和总股本
          mock_ticker.info = {
              'longName': 'Test Company',
              'currentPrice': 2.0,
              'sharesOutstanding': 25
          }
          
          data = get_financial_data("TEST")
          
          self.assertEqual(data['ticker'], "TEST")
          self.assertEqual(data['company_name'], "Test Company")
          self.assertEqual(data['total_current_assets'], 100.0)
          self.assertEqual(data['cash_equiv'], 40.0)
          self.assertEqual(data['receivables'], 30.0)
          self.assertEqual(data['inventory'], 20.0)
          self.assertEqual(data['total_liabilities'], 60.0)
          self.assertEqual(data['market_cap'], 50.0) # 2.0 * 25
  ```

- [ ] **Step 4: 运行测试并确认失败**
  运行：`pytest tests/test_data_fetcher.py`
  预期：FAIL，因为 `src/data_fetcher.py` 还未实现。

- [ ] **Step 5: 编写 `src/data_fetcher.py` 实现**
  写入抓取逻辑：
  ```python
  import yfinance as yf

  def get_financial_data(ticker_symbol):
      ticker = yf.Ticker(ticker_symbol)
      bs = ticker.quarterly_balance_sheet
      
      # 安全获取 DataFrame 某一行的辅助方法
      def get_row_value(df, row_name, default=0.0):
          if row_name in df.index:
              val = df.loc[row_name].iloc[0]
              return float(val) if not pd.isna(val) else default
          return default

      info = ticker.info
      company_name = info.get('longName', ticker_symbol)
      price = info.get('currentPrice', 0.0)
      shares = info.get('sharesOutstanding', 0)
      market_cap = price * shares if price and shares else info.get('marketCap', 0.0)
      
      import pandas as pd
      
      return {
          'ticker': ticker_symbol,
          'company_name': company_name,
          'total_current_assets': get_row_value(bs, 'Total Current Assets'),
          'cash_equiv': get_row_value(bs, 'Cash Cash Equivalents And Short Term Investments'),
          'receivables': get_row_value(bs, 'Receivables'),
          'inventory': get_row_value(bs, 'Inventory'),
          'total_liabilities': get_row_value(bs, 'Total Liabilities Net Minority Interest'),
          'market_cap': float(market_cap) / 1000000.0 if market_cap else 0.0 # 统一以百万为单位
      }
  ```

- [ ] **Step 6: 重新运行测试验证通过**
  运行：`pytest tests/test_data_fetcher.py`
  预期：PASS。

- [ ] **Step 7: 提交代码**
  ```bash
  git add requirements.txt src/data_fetcher.py tests/test_data_fetcher.py
  git commit -m "feat: implement data_fetcher module with pytest"
  ```

---

### Task 3: 核心财务计算与报告生成引擎

**Files:**
- Create: `src/ncav_analyzer.py`
- Create: `tests/test_ncav_analyzer.py`

- [ ] **Step 1: 编写计算模块单元测试 `tests/test_ncav_analyzer.py`**
  测试计算逻辑与报告生成逻辑：
  ```python
  import unittest
  from src.ncav_analyzer import calculate_metrics, generate_mermaid_chart

  class TestNCAVAnalyzer(unittest.TestCase):
      def test_calculate_metrics(self):
          raw_data = {
              'ticker': 'TEST',
              'company_name': 'Test Company',
              'total_current_assets': 100.0,
              'cash_equiv': 40.0,
              'receivables': 20.0,
              'inventory': 30.0,
              'total_liabilities': 50.0,
              'market_cap': 30.0
          }
          
          metrics = calculate_metrics(raw_data)
          
          # NCAV = 100 - 50 = 50
          self.assertEqual(metrics['ncav'], 50.0)
          # 清算价值 = 40*1.0 + 20*0.75 + 30*0.5 + 10*0.5 - 50 = 40 + 15 + 15 + 5 - 50 = 25
          self.assertEqual(metrics['liquidation_value'], 25.0)
          # 市值/NCAV 比例 = 30 / 50 = 0.6
          self.assertAlmostEqual(metrics['ncav_ratio'], 0.6)
          # 市值 30 <= NCAV*2/3 (33.33) -> 超安全烟蒂股
          self.assertEqual(metrics['status'], '烟蒂股(超安全)')
          self.assertAlmostEqual(metrics['safety_margin'], 0.4) # (50-30)/50 = 0.4

      def test_generate_mermaid_chart(self):
          chart = generate_mermaid_chart(50.0, 30.0, 25.0)
          self.assertIn("gantt", chart)
          self.assertIn("当前市值", chart)
  ```

- [ ] **Step 2: 运行测试并确认失败**
  运行：`pytest tests/test_ncav_analyzer.py`
  预期：FAIL，因为 `src/ncav_analyzer.py` 还未实现。

- [ ] **Step 3: 编写 `src/ncav_analyzer.py` 实现**
  写入计算与文件生成逻辑：
  ```python
  import os
  import argparse
  from datetime import date
  from src.data_fetcher import get_financial_data

  def calculate_metrics(data):
      tc = data['total_current_assets']
      cash = data['cash_equiv']
      rec = data['receivables']
      inv = data['inventory']
      liab = data['total_liabilities']
      mcap = data['market_cap']
      
      other_current = tc - (cash + rec + inv)
      other_current = max(0.0, other_current)
      
      # 计算 NCAV
      ncav = tc - liab
      
      # 计算清算价值
      liq_val = (cash * 1.0) + (rec * 0.75) + (inv * 0.5) + (other_current * 0.5) - liab
      
      # 比率与安全边际
      ncav_ratio = mcap / ncav if ncav > 0 else 999.0
      safety_margin = (ncav - mcap) / ncav if ncav > 0 else -999.0
      
      # 状态划分
      if ncav > 0 and mcap <= ncav * 0.67:
          status = "烟蒂股(超安全)"
      elif ncav > 0 and mcap <= ncav:
          status = "烟蒂股"
      else:
          status = "估值合理/偏高"
          
      return {
          'ticker': data['ticker'],
          'company_name': data['company_name'],
          'cash': cash,
          'cash_discounted': cash * 1.0,
          'receivables': rec,
          'receivables_discounted': rec * 0.75,
          'inventory': inv,
          'inventory_discounted': inv * 0.5,
          'other_current': other_current,
          'other_current_discounted': other_current * 0.5,
          'total_current': tc,
          'total_current_discounted': cash * 1.0 + rec * 0.75 + inv * 0.5 + other_current * 0.5,
          'total_liabilities': liab,
          'ncav': ncav,
          'market_cap': mcap,
          'ncav_ratio': round(ncav_ratio, 2),
          'safety_margin': round(safety_margin, 2),
          'status': status,
          'liquidation_value': liq_val
      }

  def generate_mermaid_chart(ncav, mcap, liq_val):
      # 为简化，仅在 NCAV 和清算价值大于0时画图
      max_val = max(ncav, mcap, liq_val, 1.0)
      scale = 100.0 / max_val
      
      ncav_scaled = int(ncav * scale)
      mcap_scaled = int(mcap * scale)
      liq_scaled = int(liq_val * scale)
      
      chart = f"""```mermaid
  gantt
      title 资产与负债结构可视化 (相对比例)
      dateFormat  X
      axisFormat %s
      
      section 价值对比
      净流动资产价值(NCAV) : active, 0, {ncav_scaled}
      估算清算价值 : active, 0, {liq_scaled}
      当前市值 : crit, 0, {mcap_scaled}
  ```"""
      return chart

  def run_analysis(ticker_symbol):
      raw_data = get_financial_data(ticker_symbol)
      metrics = calculate_metrics(raw_data)
      
      # 读取模板并替换
      template_path = "20_案例分析/_template_ncav.md"
      if not os.path.exists(template_path):
          print(f"Error: Template not found at {template_path}")
          return
          
      with open(template_path, "r", encoding="utf-8") as f:
          content = f.read()
          
      mermaid_chart = generate_mermaid_chart(metrics['ncav'], metrics['market_cap'], metrics['liquidation_value'])
      
      # 渲染占位符
      rendered = content
      replacements = {
          '${ticker}': metrics['ticker'],
          '${company_name}': metrics['company_name'],
          '${analysis_date}': str(date.today()),
          '${ncav}': f"{metrics['ncav']:.2f}",
          '${market_cap}': f"{metrics['market_cap']:.2f}",
          '${ncav_ratio}': f"{metrics['ncav_ratio']:.2f}",
          '${safety_margin}': f"{metrics['safety_margin']:.2f}",
          '${status}': metrics['status'],
          '${cash}': f"{metrics['cash']:.2f}",
          '${cash_discounted}': f"{metrics['cash_discounted']:.2f}",
          '${receivables}': f"{metrics['receivables']:.2f}",
          '${receivables_discounted}': f"{metrics['receivables_discounted']:.2f}",
          '${inventory}': f"{metrics['inventory']:.2f}",
          '${inventory_discounted}': f"{metrics['inventory_discounted']:.2f}",
          '${other_current}': f"{metrics['other_current']:.2f}",
          '${other_current_discounted}': f"{metrics['other_current_discounted']:.2f}",
          '${total_current}': f"{metrics['total_current']:.2f}",
          '${total_current_discounted}': f"{metrics['total_current_discounted']:.2f}",
          '${total_liabilities}': f"{metrics['total_liabilities']:.2f}",
          '${mermaid_chart}': mermaid_chart
      }
      
      for k, v in replacements.items():
          rendered = rendered.replace(k, v)
          
      out_dir = "20_案例分析"
      out_file = os.path.join(out_dir, f"{date.today()}_{ticker_symbol}_NCAV分析.md")
      
      with open(out_file, "w", encoding="utf-8") as f:
          f.write(rendered)
          
      print(f"Analysis complete. Report generated at: {out_file}")

  if __name__ == "__main__":
      parser = argparse.ArgumentParser(description="NCAV Value Investing Analyzer")
      parser.add_argument("--ticker", required=True, help="Stock ticker symbol (e.g. INTC)")
      args = parser.parse_args()
      run_analysis(args.ticker)
  ```

- [ ] **Step 4: 运行所有测试验证通过**
  运行：`pytest`
  预期：PASS。

- [ ] **Step 5: 提交代码**
  ```bash
  git add src/ncav_analyzer.py tests/test_ncav_analyzer.py
  git commit -m "feat: implement ncav_analyzer calculation and report generation"
  ```

---

### Task 4: 实战运行与 Obsidian 看板联动验证

**Files:**
- Modify: `30_我的持仓与观测/烟蒂股观测看板.md`

- [ ] **Step 1: 运行脚本分析 INTC（英特尔）**
  运行：`python src/ncav_analyzer.py --ticker INTC`
  预期：拉取最新数据，输出成功，并且在 `20_案例分析/` 目录下生成 `YYYY-MM-DD_INTC_NCAV分析.md`。

- [ ] **Step 2: 运行脚本分析 AAPL（苹果）**
  运行：`python src/ncav_analyzer.py --ticker AAPL`
  预期：输出成功，生成 `YYYY-MM-DD_AAPL_NCAV分析.md`，状态为“估值合理/偏高”。

- [ ] **Step 3: 检查 Markdown 渲染与 Dataview 看板联动**
  打开 Obsidian 确认：
  - 英特尔与苹果的报告内容正确渲染，包括 Mermaid 图表。
  - `烟蒂股观测看板.md` 的 Dataview 列表能够正确拉取两家公司的数据，并按照市值/NCAV 比例升序排列。

- [ ] **Step 4: 提交生成的真实报告案例作为示例**
  ```bash
  git add 20_案例分析/
  git commit -m "test: run test analyses on INTC and AAPL to verify Obsidian outputs"
  ```
