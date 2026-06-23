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

    @patch('yfinance.Ticker')
    def test_get_financial_data_with_income(self, mock_ticker_class):
        mock_ticker = MagicMock()
        mock_ticker_class.return_value = mock_ticker
        
        # 模拟 Balance Sheet
        mock_ticker.quarterly_balance_sheet = pd.DataFrame(
            index=['Total Current Assets', 'Total Liabilities Net Minority Interest'],
            columns=['2026-03-31'],
            data=[[100000000.0], [50000000.0]]
        )
        
        # 模拟 Income Statement (4个年度，数据单位需是原始美元)
        mock_income = pd.DataFrame(
            index=['Net Income', 'Normalized Income', 'Diluted EPS'],
            columns=['2025-12-31', '2024-12-31', '2023-12-31', '2022-12-31'],
            data=[
                [120000000.0, 100000000.0, 80000000.0, 60000000.0],
                [100000000.0, 100000000.0, 90000000.0, 50000000.0], # 特别设置 Normalized Income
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
        # non_recurring = net_income - normalized_income = 120 - 100 = 20
        self.assertEqual(data['annual_income_stmt'][0]['non_recurring'], 20.0)
        self.assertEqual(data['annual_income_stmt'][0]['eps'], 3.0)
        self.assertEqual(data['current_price'], 30.0)

    @patch('yfinance.Ticker')
    def test_get_financial_data_with_treasury(self, mock_ticker_class):
        # 模拟两次 Ticker 调用，分别对应股票和美债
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
            data=[[100000000.0], [50000000.0]]
        )
        mock_stock_ticker.info = {
            'longName': 'Stock Company',
            'currentPrice': 10.0,
            'sharesOutstanding': 10000000
        }
        mock_stock_ticker.income_stmt = pd.DataFrame()
        
        # 模拟 ^TNX 收益率报价为 4.25%
        mock_tnx_ticker.info = {
            'currentPrice': 4.25
        }
        
        data = get_financial_data("TEST")
        
        self.assertEqual(data['ticker'], "TEST")
        self.assertEqual(data['treasury_yield'], 4.25)

    @patch('yfinance.Ticker')
    def test_get_financial_data_with_debt_metrics(self, mock_ticker_class):
        # 模拟两次 Ticker 调用，分别对应股票和美债
        mock_stock_ticker = MagicMock()
        mock_tnx_ticker = MagicMock()
        
        def side_effect(symbol):
            if symbol == "^TNX":
                return mock_tnx_ticker
            return mock_stock_ticker
            
        mock_ticker_class.side_effect = side_effect
        
        # 模拟股票的资产负债表与股价
        mock_stock_ticker.quarterly_balance_sheet = pd.DataFrame(
            index=[
                'Total Current Assets', 'Total Liabilities Net Minority Interest',
                'Total Assets', 'Goodwill And Other Intangible Assets', 'Total Current Liabilities'
            ],
            columns=['2026-03-31'],
            data=[[100000000.0], [50000000.0], [200000000.0], [20000000.0], [40000000.0]]
        )
        mock_stock_ticker.info = {
            'longName': 'Stock Company',
            'currentPrice': 10.0,
            'sharesOutstanding': 10000000
        }
        
        # 模拟年度损益表
        mock_income = pd.DataFrame(
            index=['EBIT', 'Interest Expense', 'Diluted EPS'],
            columns=['2025-12-31', '2024-12-31', '2023-12-31', '2022-12-31'],
            data=[
                [40000000.0, 30000000.0, 20000000.0, 10000000.0],
                [5000000.0, 4000000.0, 3000000.0, 2000000.0],
                [1.0, 0.8, 0.6, 0.4]
            ]
        )
        mock_stock_ticker.income_stmt = mock_income
        
        # 模拟 ^TNX 收益率报价为 4.0%
        mock_tnx_ticker.info = {
            'currentPrice': 4.0
        }
        
        data = get_financial_data("TEST")
        
        self.assertEqual(data['total_assets'], 200.0) # 200000000 / 1000000 = 200.0
        self.assertEqual(data['intangibles'], 20.0) # 20000000 / 1000000 = 20.0
        self.assertEqual(data['current_liabilities'], 40.0) # 40000000 / 1000000 = 40.0
        
        # 检查年度损益表中最新年的 EBIT 与利息支出 (最新年 Y1)
        self.assertEqual(data['annual_income_stmt'][0]['ebit'], 40.0) # 40000000 / 1000000 = 40.0
        self.assertEqual(data['annual_income_stmt'][0]['interest_expense'], 5.0) # 5000000 / 1000000 = 5.0



