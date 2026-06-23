import unittest
from src.ncav_analyzer import calculate_metrics, generate_mermaid_chart

class TestNCAVAnalyzer(unittest.TestCase):
    def test_calculate_metrics(self):
        # 模拟原始数据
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
        
        # 验证净流动资产价值 (NCAV) = 100 - 50 = 50
        self.assertEqual(metrics['ncav'], 50.0)
        # 验证估算清算价值 = 40*1.0 + 20*0.75 + 30*0.5 + (100 - (40 + 20 + 30))*0.5 - 50 = 40 + 15 + 15 + 5 - 50 = 25
        self.assertEqual(metrics['liquidation_value'], 25.0)
        # 验证市值与NCAV的比率 = 30 / 50 = 0.6
        self.assertAlmostEqual(metrics['ncav_ratio'], 0.6)
        # 验证烟蒂股状态划分，市值 30 <= NCAV*2/3 (33.33) -> 烟蒂股(超安全)
        self.assertEqual(metrics['status'], '烟蒂股(超安全)')
        # 验证安全边际 = (50 - 30) / 50 = 0.4
        self.assertAlmostEqual(metrics['safety_margin'], 0.4)

    def test_generate_mermaid_chart(self):
        # 验证Mermaid图表生成
        chart = generate_mermaid_chart(50.0, 30.0, 25.0)
        self.assertIn("gantt", chart)
        self.assertIn("当前市值", chart)

    def test_calculate_earning_metrics(self):
        from src.ncav_analyzer import calculate_earning_metrics
        annual_data = [
            {'net_income': 100.0, 'non_recurring': 20.0, 'eps': 2.0},  # Y1: Adj = 80.0
            {'net_income': 90.0, 'non_recurring': 10.0, 'eps': 1.8},   # Y2: Adj = 80.0
            {'net_income': 80.0, 'non_recurring': 0.0, 'eps': 1.6},    # Y3: Adj = 80.0
            {'net_income': 70.0, 'non_recurring': -10.0, 'eps': 21.0}  # Y4: Adj = 80.0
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
        self.assertAlmostEqual(metrics['graham_pe'], 16.0 / 6.6, places=2) # (2+1.8+1.6+21)/4 = 6.6. PE = 16.0 / 6.6 = 2.42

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
        # EPS CAGR = (2.0 / 1.0) ** (1/3) - 1 ≈ 25.99% -> 限制到 15.0% 增长
        self.assertEqual(metrics['default_g'], 15.0)
        
        # 估值计算：Average EPS = (2+1.8+1.6+1.0)/4 = 1.6
        # Value = 1.6 * (8.5 + 2*15.0) * 4.4 / 4.4 = 1.6 * 38.5 = 61.6
        self.assertAlmostEqual(metrics['graham_value'], 61.6)
        # 低估率 = 20.0 / 61.6 = 0.3246... -> round(2) = 0.32
        self.assertAlmostEqual(metrics['undervaluation_ratio'], 0.32)
        # 低估率 <= 0.67 -> 极度低估(黄金安全边际)
        self.assertEqual(metrics['status'], '极度低估(黄金安全边际)')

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
        # 利息保障 = 50.0 / 10.0 = 5.0
        self.assertEqual(metrics['interest_coverage'], 5.0)
        # 流动比率 = 100.0 / 40.0 = 2.5
        self.assertEqual(metrics['current_ratio'], 2.5)
        # 有形净资产 = 200.0 - 20.0 (商誉) - 60.0 (负债) = 120.0
        self.assertEqual(metrics['tangible_net_worth'], 120.0)
        # 负债/有形净资产 = 60.0 / 120.0 = 0.5
        self.assertEqual(metrics['debt_to_tangible_ratio'], 0.5)
        # 满足 Tier 1 全部条件：IC>=4, CR>=2, D/T<=0.5 -> Tier 1
        self.assertEqual(metrics['status'], '财务坚如磐石(Tier 1)')



