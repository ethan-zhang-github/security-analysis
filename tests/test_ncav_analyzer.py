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
