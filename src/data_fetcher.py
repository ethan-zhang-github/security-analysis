import yfinance as yf
import pandas as pd

def get_financial_data(ticker_symbol):
    # 动态拉取十年期美债利率 Y (即 ^TNX)
    try:
        tnx = yf.Ticker("^TNX")
        tnx_price = tnx.info.get('currentPrice', None)
        # TNX报价形式一般为 4.25 代表 4.25%
        treasury_yield = float(tnx_price) if tnx_price is not None else 4.5
    except Exception:
        # 如果网络故障，默认回退到 4.5%
        treasury_yield = 4.5

    ticker = yf.Ticker(ticker_symbol)
    bs = ticker.quarterly_balance_sheet
    income_stmt = ticker.income_stmt
    
    # 安全获取 DataFrame 某一行的辅助方法
    def get_row_value(df, row_names, default=0.0):
        if isinstance(row_names, str):
            row_names = [row_names]
        for row_name in row_names:
            if row_name in df.index:
                val = df.loc[row_name]
                # If val is a Series, take the first element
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
        cols = income_stmt.columns[:4] # 只取最近 4 年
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
            
            # 匹配净利润、非经常性项目、EPS
            net_inc = get_series_val(['Net Income', 'Net Income Common Stockholders'])
            non_rec = get_series_val(['Normalized Income', 'Non Recurring Items', 'Extraordinary Items'], default=0.0)
            
            # 如果有 Normalized Income，非经常性项目 = Net Income - Normalized Income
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
        'market_cap': float(market_cap) / 1000000.0 if market_cap else 0.0, # 统一以百万为单位
        'current_price': float(price) if price else 0.0,
        'annual_income_stmt': annual_data,
        'treasury_yield': treasury_yield,
        
        # 新增的负债安全分析科目
        'total_assets': get_row_value(bs, ['Total Assets']) / 1000000.0,
        'intangibles': get_row_value(bs, ['Goodwill And Other Intangible Assets', 'Goodwill', 'Intangible Assets', 'Other Intangible Assets'], default=0.0) / 1000000.0,
        'current_liabilities': get_row_value(bs, ['Total Current Liabilities', 'Current Liabilities']) / 1000000.0
    }



