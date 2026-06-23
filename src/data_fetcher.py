import yfinance as yf
import pandas as pd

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
