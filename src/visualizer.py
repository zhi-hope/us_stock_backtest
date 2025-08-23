import matplotlib
matplotlib.use('Agg') # 使用非交互式后端
import matplotlib.pyplot as plt
import pandas as pd
import os
import matplotlib.font_manager as fm

def plot_results(all_results: list[dict], ticker: str, output_dir: str = '/root/python/us_stock_backtest/charts'):
    """
    绘制回测结果并将图表保存到文件。

    参数:
        all_results (list[dict]): 来自回测器的结果字典列表。
        ticker (str): 股票代码，用于图表标题和文件名。
        output_dir (str): 保存图表的目录。
    """
    if not all_results:
        print("没有要绘制的结果。")
        return

    # --- Font setup ---
    font_path = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
    if os.path.exists(font_path):
        prop = fm.FontProperties(fname=font_path)
    else:
        prop = fm.FontProperties() # Fallback to default font

    # 创建一个适合绘图的DataFrame
    plot_data = []
    for result in all_results:
        # 检查必需的键是否存在
        if 'buy_date' not in result or 'holding_results' not in result:
            continue
            
        buy_date = result['buy_date']
        # 确保holding_results存在且为列表
        if not isinstance(result['holding_results'], list):
            continue
            
        for holding_res in result['holding_results']:
            # 检查holding_res中的必需键
            if 'period' not in holding_res or 'return_pct' not in holding_res:
                continue
                
            plot_data.append({
                'buy_date': pd.to_datetime(buy_date),
                'period': holding_res['period'],
                'return_pct': holding_res['return_pct']
            })
    
    if not plot_data:
        print(f"没有用于绘制股票 {ticker} 的有效数据。")
        return
    
    df = pd.DataFrame(plot_data)
    df['return_pct'] = pd.to_numeric(df['return_pct'], errors='coerce')
    
    if df.empty or df['return_pct'].isnull().all():
        print(f"没有用于绘制股票 {ticker} 的有效数据。")
        return

    # 创建图表
    plt.style.use('seaborn-v0_8-whitegrid')
    fig, ax = plt.subplots(figsize=(15, 8))

    # 将DataFrame转换为以持有期为列的格式
    pivot_df = df.pivot(index='buy_date', columns='period', values='return_pct')
    
    # 定义一个一致的周期顺序
    period_order = sorted(df['period'].unique(), key=lambda x: (int(x.split()[0]), x.split()[1]))
    pivot_df = pivot_df[period_order]

    pivot_df.plot(ax=ax, marker='o', linestyle='-', markersize=4)

    # 格式化
    ax.set_title(f'{ticker} 的回测结果: 持有期回报', fontsize=16, fontproperties=prop)
    ax.set_xlabel('购买日期', fontsize=12, fontproperties=prop)
    ax.set_ylabel('回报 (%)', fontsize=12, fontproperties=prop)
    
    legend = ax.legend(title='持有期')
    for text in legend.get_texts():
        text.set_fontproperties(prop)
    if legend.get_title():
        legend.get_title().set_fontproperties(prop)

    ax.grid(True)
    
    for label in ax.get_xticklabels():
        label.set_fontproperties(prop)
    for label in ax.get_yticklabels():
        label.set_fontproperties(prop)
        
    plt.xticks(rotation=45)
    plt.tight_layout()

    # 保存图表
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    chart_path = os.path.join(output_dir, f'{ticker}_backtest_results.png')
    plt.savefig(chart_path)
    print(f"图表已保存至 {chart_path}")
    plt.close(fig) # 关闭图形以释放内存

if __name__ == '__main__':
    # 示例用法
    # 这是一个回测器可能输出的简化示例
    sample_results = [
        {
            'buy_date': '2015-01-05',
            'buy_price': 100,
            'holding_results': [
                {'period': '1 months', 'return_pct': 5},
                {'period': '1 years', 'return_pct': 20}
            ]
        },
        {
            'buy_date': '2016-01-04',
            'buy_price': 110,
            'holding_results': [
                {'period': '1 months', 'return_pct': -2},
                {'period': '1 years', 'return_pct': 15}
            ]
        },
        {
            'buy_date': '2017-01-03',
            'buy_price': 120,
            'holding_results': [
                {'period': '1 months', 'return_pct': 10},
                {'period': '1 years', 'return_pct': 30}
            ]
        }
    ]
    plot_results(sample_results, ticker='SAMPLE', output_dir='../../charts')