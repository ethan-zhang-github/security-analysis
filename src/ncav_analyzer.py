import os
import argparse
from datetime import date
from src.data_fetcher import get_financial_data

def calculate_metrics(data):
    """
    根据原始财务数据计算NCAV（净流动资产价值）、估算清算价值、安全边际等指标
    """
    tc = data['total_current_assets']
    cash = data['cash_equiv']
    rec = data['receivables']
    inv = data['inventory']
    liab = data['total_liabilities']
    mcap = data['market_cap']
    
    # 计算其他流动资产 (流动资产总额 - 现金 - 应收账款 - 存货)
    other_current = tc - (cash + rec + inv)
    other_current = max(0.0, other_current)
    
    # 计算 NCAV = 流动资产总额 - 总负债
    ncav = tc - liab
    
    # 计算清算价值 = 现金*100% + 应收*75% + 存货*50% + 其他流动*50% - 总负债
    liq_val = (cash * 1.0) + (rec * 0.75) + (inv * 0.5) + (other_current * 0.5) - liab
    
    # 计算市值与NCAV的比率以及安全边际
    ncav_ratio = mcap / ncav if ncav > 0 else 999.0
    safety_margin = (ncav - mcap) / ncav if ncav > 0 else -999.0
    
    # 根据格雷厄姆的原则进行状态划分
    # 市值低于或等于NCAV的2/3 (67%)，定义为“超安全烟蒂股”
    if ncav > 0 and mcap <= ncav * 0.67:
        status = "烟蒂股(超安全)"
    # 市值低于或等于NCAV，定义为“烟蒂股”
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
    """
    生成用于Markdown报告展示资产负债对比的Mermaid甘特图
    """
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
    """
    运行完整的NCAV分析流程，获取财务数据，计算指标并生成Markdown报告
    """
    raw_data = get_financial_data(ticker_symbol)
    metrics = calculate_metrics(raw_data)
    
    # 读取模板并替换
    template_path = "20_案例分析/_template_ncav.md"
    if not os.path.exists(template_path):
        print(f"错误: 在 {template_path} 未找到模板文件")
        return
        
    with open(template_path, "r", encoding="utf-8") as f:
        content = f.read()
        
    mermaid_chart = generate_mermaid_chart(metrics['ncav'], metrics['market_cap'], metrics['liquidation_value'])
    
    # 渲染模板中的占位符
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
    os.makedirs(out_dir, exist_ok=True)
    out_file = os.path.join(out_dir, f"{date.today()}_{ticker_symbol}_NCAV分析.md")
    
    with open(out_file, "w", encoding="utf-8") as f:
        f.write(rendered)
        
    print(f"分析完成。报告已生成至: {out_file}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="格雷厄姆 NCAV 价值投资分析器")
    parser.add_argument("--ticker", required=True, help="股票代码 (例如 INTC)")
    args = parser.parse_args()
    run_analysis(args.ticker)
