import yfinance as yf
import pandas as pd
from datetime import datetime

def fetch_data(ticker: str, start_date: str, end_date: str) -> pd.DataFrame:
    """
    从雅虎财经获取历史股票数据，并确保列结构扁平。

    参数:
        ticker (str): 股票代码 (例如, 'AAPL')。
        start_date (str): 数据的开始日期，格式为'YYYY-MM-DD'。
        end_date (str): 数据的结束日期，格式为'YYYY-MM-DD'。

    返回:
        pd.DataFrame: 一个包含简单列名 ('Open', 'High'等) 的pandas DataFrame，
                      如果下载失败则返回一个空的DataFrame。
    """
    try:
        downloaded_data = yf.download(ticker, start=start_date, end=end_date, progress=False)
        if downloaded_data.empty:
            print(f"警告: 未找到股票 {ticker} 从 {start_date} 到 {end_date} 的数据。")
            return pd.DataFrame()

        # 创建一个具有简化、扁平列结构的新DataFrame
        # 这对于yfinance的输出格式 (单个或多个股票) 是稳健的
        stock_data = pd.DataFrame()
        stock_data['Date'] = downloaded_data.index
        stock_data['Open'] = downloaded_data[('Open', ticker)].values
        stock_data['High'] = downloaded_data[('High', ticker)].values
        stock_data['Low'] = downloaded_data[('Low', ticker)].values
        stock_data['Close'] = downloaded_data[('Close', ticker)].values
        stock_data['Volume'] = downloaded_data[('Volume', ticker)].values
        
        stock_data.reset_index(drop=True, inplace=True)
        return stock_data
    except Exception as e:
        print(f"获取股票 {ticker} 数据时出错: {e}")
        # 针对旧版yfinance或不同格式的回退方案
        try:
            if not downloaded_data.empty:
                downloaded_data.reset_index(inplace=True)
                return downloaded_data
        except:
            pass
        return pd.DataFrame()

if __name__ == '__main__':
    # 示例用法:
    ticker = 'SPY'
    start_date = '2020-01-01'
    end_date = datetime.today().strftime('%Y-%m-%d')
    
    data = fetch_data(ticker, start_date, end_date)
    
    if not data.empty:
        print(f"已成功获取 {ticker} 的数据。")
        print("列名:", data.columns)
        print("\n前5行:")
        print(data.head())
    else:
        print(f"获取 {ticker} 的数据失败。")
