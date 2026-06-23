import os
import argparse
import math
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

def calculate_earning_metrics(data):
    """
    根据4年年度损益表计算平均EPS、调整后利润、变异系数及增长趋势，并判定盈利状态
    """
    stmt = data.get('annual_income_stmt', [])
    price = data.get('current_price', 0.0)
    
    if not stmt or len(stmt) < 4:
        return {
            'ticker': data['ticker'],
            'company_name': data['company_name'],
            'avg_net_inc': 0.0,
            'avg_eps': 0.0,
            'cv_net_income': 99.0,
            'growth_trend': "0.0%",
            'graham_pe': 999.0,
            'status': '数据不足',
            'current_price': price,
            'details': []
        }
    
    details = []
    adj_incomes = []
    eps_list = []
    for s in stmt:
        adj_inc = s['net_income'] - s['non_recurring']
        adj_incomes.append(adj_inc)
        eps_list.append(s['eps'] if s['eps'] is not None else 0.0)
        details.append({
            'net_income': s['net_income'],
            'non_recurring': s['non_recurring'],
            'adj_income': adj_inc,
            'eps': s['eps']
        })
    
    avg_net_inc = sum(adj_incomes) / 4.0
    avg_eps = sum(eps_list) / 4.0
    
    # 计算标准差与变异系数
    variance = sum((x - avg_net_inc) ** 2 for x in adj_incomes) / 4.0
    std_dev = math.sqrt(variance)
    cv = std_dev / avg_net_inc if avg_net_inc > 0 else 99.0
    
    # 趋势 (Y1 + Y2) / (Y3 + Y4) - 1 (Y1是最新，Y4是四年前)
    denom = adj_incomes[2] + adj_incomes[3]
    trend = (adj_incomes[0] + adj_incomes[1]) / denom - 1.0 if denom != 0 else 0.0
    
    # 估值 PE
    graham_pe = price / avg_eps if avg_eps > 0 else 999.0
    
    # 状态判定
    has_loss = any(x <= 0 for x in adj_incomes)
    if has_loss:
        status = "剧烈波动/亏损型"
    elif trend < -0.15:
        status = "利润萎缩型"
    elif cv <= 0.20:
        status = "稳定盈利型"
    elif cv <= 0.45:
        status = "周期性波动"
    else:
        status = "剧烈波动/亏损型"
        
    return {
        'ticker': data['ticker'],
        'company_name': data['company_name'],
        'avg_net_inc': round(avg_net_inc, 2),
        'avg_eps': round(avg_eps, 2),
        'cv_net_income': round(cv, 2),
        'growth_trend': f"{trend*100:.1f}%",
        'graham_pe': round(graham_pe, 2),
        'status': status,
        'current_price': price,
        'details': details
    }

def generate_earning_chart(details):
    """
    生成 Mermaid 图，直观对比历年原始利润与剔除水分后调整利润
    """
    chart = "```mermaid\ngraph TB\n"
    for i, d in enumerate(reversed(details)):
        # i=0 代表四年前，i=3 代表最新
        year_lbl = f"Y{4-i}"
        chart += f"    subgraph {year_lbl}\n"
        chart += f"        n{i}[原始净利润: {d['net_income']:.1f}M] --> a{i}[调整后利润: {d['adj_income']:.1f}M]\n"
        chart += f"    end\n"
    chart += "```"
    return chart

def run_analysis(ticker_symbol, mode="ncav"):
    """
    运行分析流程，获取财务数据，根据 mode 计算指标并生成对应的 Markdown 报告
    """
    raw_data = get_financial_data(ticker_symbol)
    
    out_dir = "20_案例分析"
    os.makedirs(out_dir, exist_ok=True)
    
    if mode == "earning":
        metrics = calculate_earning_metrics(raw_data)
        template_path = "20_案例分析/_template_earning_power.md"
        if not os.path.exists(template_path):
            print(f"错误: 在 {template_path} 未找到模板文件")
            return
            
        with open(template_path, "r", encoding="utf-8") as f:
            content = f.read()
            
        chart = generate_earning_chart(metrics['details'])
        
        replacements = {
            '${ticker}': metrics['ticker'],
            '${company_name}': metrics['company_name'],
            '${analysis_date}': str(date.today()),
            '${avg_net_inc}': f"{metrics['avg_net_inc']:.2f}",
            '${avg_eps}': f"{metrics['avg_eps']:.2f}",
            '${cv_net_income}': f"{metrics['cv_net_income']:.2f}",
            '${cv_status}': "稳定" if metrics['cv_net_income'] <= 0.20 else "普通波动" if metrics['cv_net_income'] <= 0.45 else "高波动",
            '${growth_trend}': metrics['growth_trend'],
            '${graham_pe}': f"{metrics['graham_pe']:.2f}",
            '${current_price}': f"{metrics['current_price']:.2f}",
            '${status}': metrics['status'],
            '${mermaid_chart}': chart
        }
        
        # 4年细节替换 (Y1=最新，Y4=最旧，但 details[0] 是最新，因此 details[idx] 对应 Y{idx+1})
        details = metrics['details']
        if len(details) >= 4:
            for idx in range(4):
                d = details[idx]
                replacements[f'${{net_inc_y{idx+1}}}'] = f"{d['net_income']:.2f}"
                replacements[f'${{non_rec_y{idx+1}}}'] = f"{d['non_recurring']:.2f}"
                replacements[f'${{adj_net_inc_y{idx+1}}}'] = f"{d['adj_income']:.2f}"
                replacements[f'${{eps_y{idx+1}}}'] = f"{d['eps']:.2f}" if d['eps'] is not None else "0.00"
                
        rendered = content
        for k, v in replacements.items():
            rendered = rendered.replace(k, v)
            
        out_file = os.path.join(out_dir, f"{date.today()}_{ticker_symbol}_盈利分析.md")
        with open(out_file, "w", encoding="utf-8") as f:
            f.write(rendered)
        print(f"盈利能力分析完成。报告已生成至: {out_file}")
        
    else:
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
            
        out_file = os.path.join(out_dir, f"{date.today()}_{ticker_symbol}_NCAV分析.md")
        with open(out_file, "w", encoding="utf-8") as f:
            f.write(rendered)
            
        print(f"分析完成。报告已生成至: {out_file}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="格雷厄姆价值投资分析器")
    parser.add_argument("--ticker", required=True, help="股票代码 (例如 INTC)")
    parser.add_argument("--mode", default="ncav", choices=["ncav", "earning"], help="分析模式: ncav(捡烟蒂) 或 earning(真实盈利能力)")
    args = parser.parse_args()
    run_analysis(args.ticker, args.mode)

