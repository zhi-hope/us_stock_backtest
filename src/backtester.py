import pandas as pd
from dateutil.relativedelta import relativedelta

def run_backtest(data: pd.DataFrame, buy_date: str, holding_periods: list[tuple[int, str]]) -> dict:
    """
    为单个购买日期和多个持有期运行回测。

    参数:
        data (pd.DataFrame): 包含历史股票数据的DataFrame，包括一个'Date'列。
        buy_date (str): 'YYYY-MM-DD'格式的购买日期。
        holding_periods (list[tuple[int, str]]): 一个元组列表，每个元组包含
                                                 持续时间和单位 (例如, (1, 'months'), (3, 'years'))。

    返回:
        dict: 包含回测结果的字典。
    """
    results = {
        'buy_date': buy_date,
        'buy_price': None,
        'holding_results': []
    }

    # 确保'Date'列是日期时间格式（只在需要时转换）
    if not pd.api.types.is_datetime64_any_dtype(data['Date']):
        data['Date'] = pd.to_datetime(data['Date'])
    
    buy_datetime = pd.to_datetime(buy_date)

    # 查找实际的购买日期和价格 (最近的可用日期)
    buy_rows = data[data['Date'] >= buy_datetime]
    if buy_rows.empty:
        raise IndexError(f"没有在购买日期 {buy_date} 或之后的数据可用")

    actual_buy_date = buy_rows['Date'].iloc[0]
    buy_price = buy_rows['Close'].iloc[0]

    results['buy_date'] = actual_buy_date.strftime('%Y-%m-%d')
    results['buy_price'] = buy_price

    # 创建一个已排序的日期索引以提高查找效率
    date_index = data.set_index('Date').sort_index()
    
    for amount, unit in holding_periods:
        if unit == 'months':
            sell_datetime_target = actual_buy_date + relativedelta(months=amount)
        elif unit == 'years':
            sell_datetime_target = actual_buy_date + relativedelta(years=amount)
        else:
            continue

        # 使用索引查找实际的卖出日期和价格
        sell_rows = date_index[date_index.index >= sell_datetime_target]
        if not sell_rows.empty:
            actual_sell_date = sell_rows.index[0]
            sell_price = sell_rows['Close'].iloc[0]
            
            # 计算回报
            return_pct = ((sell_price - buy_price) / buy_price) * 100

            results['holding_results'].append({
                'period': f'{amount} {unit}',
                'sell_date': actual_sell_date.strftime('%Y-%m-%d'),
                'sell_price': sell_price,
                'return_pct': round(return_pct, 2)
            })
        else:
            # 如果目标卖出日期之后没有可用数据
            results['holding_results'].append({
                'period': f'{amount} {unit}',
                'sell_date': None,
                'sell_price': None,
                'return_pct': None
            })

    return results

if __name__ == '__main__':
    # 示例用法
    # 创建一个示例DataFrame
    dates = pd.to_datetime(pd.date_range(start='2010-01-01', end='2025-01-01', freq='B'))
    sample_data = pd.DataFrame({
        'Date': dates,
        'Close': range(len(dates)) # 简单的递增价格
    })

    buy_date = '2015-06-15'
    holding_periods = [
        (1, 'months'), (3, 'months'), (6, 'months'),
        (1, 'years'), (3, 'years'), (5, 'years'), (10, 'years')
    ]

    backtest_results = run_backtest(sample_data, buy_date, holding_periods)
    
    import json
    print(json.dumps(backtest_results, indent=4))