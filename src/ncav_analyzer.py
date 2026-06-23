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

def calculate_valuation_metrics(data):
    """
    根据历史年化复合增长率(CAGR)及动态美债无风险利率计算格雷厄姆每股内在价值及安全边际
    """
    stmt = data.get('annual_income_stmt', [])
    price = data.get('current_price', 0.0)
    y_rate = data.get('treasury_yield', 4.5)
    
    if not stmt or len(stmt) < 4:
        return {
            'ticker': data['ticker'],
            'company_name': data['company_name'],
            'current_price': price,
            'avg_eps': 0.0,
            'default_g': 0.0,
            'treasury_y': y_rate,
            'graham_value': 0.0,
            'undervaluation_ratio': 999.0,
            'status': '数据不足'
        }
    
    eps_list = [s['eps'] if s['eps'] is not None else 0.0 for s in stmt]
    avg_eps = sum(eps_list) / 4.0
    
    # 估算 CAGR = (EPS_Y1 / EPS_Y4) ** (1/3) - 1.0 (Y1为最新, Y4为4年前)
    eps_y1 = eps_list[0]
    eps_y4 = eps_list[3]
    
    default_g = 0.0
    if eps_y1 > 0.0 and eps_y4 > 0.0:
        try:
            cagr = (eps_y1 / eps_y4) ** (1.0 / 3.0) - 1.0
            default_g = max(0.0, min(cagr * 100.0, 15.0)) # 保守限幅 [0%, 15%]
        except Exception:
            default_g = 0.0
            
    # 计算格雷厄姆修正价值
    def calculate_value(eps, g, y):
        if eps <= 0.0 or y <= 0.0:
            return 0.0
        return (eps * (8.5 + 2.0 * g) * 4.4) / y

    graham_val = calculate_value(avg_eps, default_g, y_rate)
    underval_ratio = price / graham_val if graham_val > 0.0 else 999.0
    
    # 状态划分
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
    """
    生成增长率 G 轴与利率 Y 轴的敏感度估值网格 Markdown 表格
    """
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
    """
    生成股价与内在价值对比的 Mermaid 甘特图
    """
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

def run_analysis(ticker_symbol, mode="ncav"):
    """
    运行分析流程，获取财务数据，根据 mode 计算指标并生成对应的 Markdown 报告
    """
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
        
        # 4年细节替换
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
    parser.add_argument("--mode", default="ncav", choices=["ncav", "earning", "valuation"], help="分析模式: ncav(捡烟蒂)、earning(真实盈利) 或 valuation(内在价值)")
    args = parser.parse_args()
    run_analysis(args.ticker, args.mode)


