import pandas as pd
from datetime import datetime
from concurrent.futures import ProcessPoolExecutor, as_completed
import multiprocessing
import argparse
import sys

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

def parse_args():
    """
    解析命令行参数
    """
    parser = argparse.ArgumentParser(
        description="美国股票回测工具 - 对指定股票执行历史回测分析",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  python main.py -t SPY                         # 使用默认参数回测SPY
  python main.py -t AAPL --data-start 2010-01-01 --backtest-start 2015-01-01  # 自定义参数
  python main.py -t TSLA -v                     # 详细输出模式
        """
    )
    
    parser.add_argument('-t', '--ticker', 
                        default='TQQQ',
                        help='股票代码 (默认: TQQQ)')
    
    parser.add_argument('--data-start', 
                        default='2000-01-01',
                        help='数据获取开始日期 (格式: YYYY-MM-DD, 默认: 2000-01-01)')
    
    parser.add_argument('--data-end', 
                        default=datetime.today().strftime('%Y-%m-%d'),
                        help='数据获取结束日期 (格式: YYYY-MM-DD, 默认: 今天)')
    
    parser.add_argument('--backtest-start', 
                        default='2005-01-01',
                        help='回测开始日期 (格式: YYYY-MM-DD, 默认: 2005-01-01)')
    
    parser.add_argument('--backtest-end', 
                        default='2014-01-01',
                        help='回测结束日期 (格式: YYYY-MM-DD, 默认: 2014-01-01)')
    
    parser.add_argument('--output-dir', 
                        default='../charts',
                        help='图表输出目录 (默认: ../charts)')
    
    parser.add_argument('-v', '--verbose', 
                        action='store_true',
                        help='启用详细输出')
    
    parser.add_argument('--freq', 
                        default='QS-JAN',
                        help='回测频率 (默认: QS-JAN)')
    
    return parser.parse_args()


def main():
    """
    主函数，用于运行回测和可视化流程。
    """
    # 解析命令行参数
    args = parse_args()
    
    # --- 配置 ---
    TICKER = args.ticker
    DATA_START_DATE = args.data_start
    DATA_END_DATE = args.data_end
    
    # 定义回测购买信号的开始和结束日期
    BACKTEST_START_DATE = args.backtest_start
    BACKTEST_END_DATE = args.backtest_end

    # 定义要测试的持有期限
    HOLDING_PERIODS = [
        (1, 'months'), (3, 'months'), (6, 'months'),
        (1, 'years'), (3, 'years'), (5, 'years'), 
        (10, 'years'), (15, 'years')
    ]
    
    # 输出配置信息（如果启用详细模式）
    if args.verbose:
        print(f"配置信息:")
        print(f"  股票代码: {TICKER}")
        print(f"  数据获取范围: {DATA_START_DATE} 到 {DATA_END_DATE}")
        print(f"  回测范围: {BACKTEST_START_DATE} 到 {BACKTEST_END_DATE}")
        print(f"  输出目录: {args.output_dir}")
        print(f"  回测频率: {args.freq}")
        print("-" * 50)
    
    # --- 数据获取 ---
    if args.verbose:
        print(f"正在获取 {TICKER} 从 {DATA_START_DATE} 到 {DATA_END_DATE} 的数据...")
    stock_data = fetch_data(TICKER, DATA_START_DATE, DATA_END_DATE)

    if stock_data.empty:
        print(f"无法获取 {TICKER} 的数据。正在退出。")
        return

    # --- 回测 ---
    # 生成一个购买日期列表用于测试 (例如，每季度一个)
    buy_dates = pd.date_range(start=BACKTEST_START_DATE, end=BACKTEST_END_DATE, freq=args.freq)
    
    if args.verbose:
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
        
    if args.verbose:
        print("正在生成结果图表...")
    plot_results(all_results, ticker=TICKER, output_dir=args.output_dir)

    print("回测完成。" )

if __name__ == '__main__':
    main()
