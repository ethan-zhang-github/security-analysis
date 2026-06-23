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
            data=[[100000000.0], [40000000.0], [30000000.0], [20000000.0], [60000000.0]]
        )
        mock_ticker.quarterly_balance_sheet = mock_balance_sheet
        
        # 模拟股价和总股本
        mock_ticker.info = {
            'longName': 'Test Company',
            'currentPrice': 2.0,
            'sharesOutstanding': 25000000
        }
        
        data = get_financial_data("TEST")
        
        self.assertEqual(data['ticker'], "TEST")
        self.assertEqual(data['company_name'], "Test Company")
        self.assertEqual(data['total_current_assets'], 100.0)
        self.assertEqual(data['cash_equiv'], 40.0)
        self.assertEqual(data['receivables'], 30.0)
        self.assertEqual(data['inventory'], 20.0)
        self.assertEqual(data['total_liabilities'], 60.0)
        self.assertEqual(data['market_cap'], 50.0) # 2.0 * 25000000 / 1000000 (股价*股本)
