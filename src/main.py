import pandas as pd
from datetime import datetime
from concurrent.futures import ProcessPoolExecutor, as_completed
import multiprocessing

from data_fetcher import fetch_data
from backtester import run_backtest
from visualizer import plot_results

def run_single_backtest(args):
    """
    辅助函数，用于在单独的进程中运行单个回测。
    """
    stock_data_dict, buy_date_str, holding_periods = args
    # 从字典重建DataFrame
    stock_data = pd.DataFrame(stock_data_dict)
    try:
        result = run_backtest(stock_data, buy_date_str, holding_periods)
        if result and result.get('buy_price') is not None:
            return result
    except IndexError:
        print(f"跳过购买日期 {buy_date_str}: 没有足够的数据进行查找。" )
    except Exception as e:
        print(f"购买日期 {buy_date_str} 发生错误: {e}")
    return None

def main():
    """
    主函数，用于运行回测和可视化流程。
    """
    # --- 配置 ---
    TICKER = 'SPY'  # 示例: 标普500 ETF
    DATA_START_DATE = '2000-01-01'
    DATA_END_DATE = datetime.today().strftime('%Y-%m-%d')
    
    # 定义回测购买信号的开始和结束日期
    BACKTEST_START_DATE = '2005-01-01'
    BACKTEST_END_DATE = '2014-01-01' # 避免不完整的长期持有

    # 定义要测试的持有期限
    HOLDING_PERIODS = [
        (1, 'months'), (3, 'months'), (6, 'months'),
        (1, 'years'), (3, 'years'), (5, 'years'), 
        (10, 'years'), (15, 'years')
    ]
    
    # --- 数据获取 ---
    print(f"正在获取 {TICKER} 从 {DATA_START_DATE} 到 {DATA_END_DATE} 的数据...")
    stock_data = fetch_data(TICKER, DATA_START_DATE, DATA_END_DATE)

    if stock_data.empty:
        print(f"无法获取 {TICKER} 的数据。正在退出。")
        return

    # --- 回测 ---
    # 生成一个购买日期列表用于测试 (例如，每季度一个)
    buy_dates = pd.date_range(start=BACKTEST_START_DATE, end=BACKTEST_END_DATE, freq='QS-JAN')
    
    print(f"正在为 {len(buy_dates)} 个不同的开始日期运行回测...")
    
    # 使用并行处理来加速回测
    all_results = []
    num_workers = min(multiprocessing.cpu_count(), len(buy_dates))
    
    # 准备参数列表，将DataFrame转换为字典以便在进程间传递
    stock_data_dict = stock_data.to_dict('series')
    args_list = [(stock_data_dict, buy_date.strftime('%Y-%m-%d'), HOLDING_PERIODS) for buy_date in buy_dates]
    
    with ProcessPoolExecutor(max_workers=num_workers) as executor:
        # 提交所有任务
        future_to_args = {executor.submit(run_single_backtest, args): args for args in args_list}
        
        # 收集结果
        for future in as_completed(future_to_args):
            result = future.result()
            if result:
                all_results.append(result)

    # --- 可视化 ---
    if not all_results:
        print("没有生成回测结果。无法创建图表。" )
        return
        
    print("正在生成结果图表...")
    plot_results(all_results, ticker=TICKER, output_dir='../charts')

    print("回测完成。" )

if __name__ == '__main__':
    main()