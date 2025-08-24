# 美国股票回测工具

这是一个基于Python的工具，用于回测美国股票的投资策略。它能获取历史股票数据，使用不同的持有周期进行回测，并将结果可视化。

## 功能

- **数据获取:** 从雅虎财经下载历史股票数据。
- **回测引擎:** 基于不同的购买日期和持有周期测试投资策略。
- **可视化:** 生成图表以可视化回测结果，显示不同持有周期随时间的回报率。
- **可定制:** 在 `src/main.py` 文件中轻松配置股票代码、日期范围和持有周期。
- **性能优化:** 使用并行处理和高效数据结构加速回测计算。
- **测试覆盖:** 完整的单元测试覆盖，确保代码质量和功能正确性。

## 安装

1.  **克隆代码库:**
    ```bash
    git clone https://github.com/zhi-hope/us_stock_backtest
    cd us_stock_backtest
    ```

2.  **安装所需软件包:**
    ```bash
    pip install -r requirements.txt
    ```

## 使用方法

要运行回测工具，请在 `src` 目录下执行 `main.py` 脚本:

```bash
cd src
python main.py
```

该脚本将：
1.  获取已配置股票代码的历史数据。
2.  对指定的日期范围和持有周期进行回测。
3.  在 `charts/` 目录中生成并保存结果图表。

### 命令行参数

现在支持通过命令行参数灵活配置回测参数：

```bash
python main.py [-h] [-t TICKER] [--data-start DATA_START]
               [--data-end DATA_END] [--backtest-start BACKTEST_START]
               [--backtest-end BACKTEST_END] [--output-dir OUTPUT_DIR] [-v]
               [--freq FREQ]
```

#### 参数说明:

- `-t TICKER`, `--ticker TICKER`: 股票代码 (默认: TQQQ)
- `--data-start DATA_START`: 数据获取开始日期 (格式: YYYY-MM-DD, 默认: 2000-01-01)
- `--data-end DATA_END`: 数据获取结束日期 (格式: YYYY-MM-DD, 默认: 今天)
- `--backtest-start BACKTEST_START`: 回测开始日期 (格式: YYYY-MM-DD, 默认: 2005-01-01)
- `--backtest-end BACKTEST_END`: 回测结束日期 (格式: YYYY-MM-DD, 默认: 2014-01-01)
- `--output-dir OUTPUT_DIR`: 图表输出目录 (默认: ../charts)
- `-v`, `--verbose`: 启用详细输出
- `--freq FREQ`: 回测频率 (默认: QS-JAN)

#### 使用示例:

```bash
# 回测SPY ETF，使用默认参数
python main.py -t SPY

# 回测AAPL，自定义时间范围
python main.py -t AAPL --data-start 2010-01-01 --backtest-start 2015-01-01

# 回测TSLA，启用详细输出
python main.py -t TSLA -v

# 回测QQQ，指定输出目录
python main.py -t QQQ --output-dir /tmp/charts
```

## 项目结构

```
us_stock_backtest/
├───README.md
├───requirements.txt
├───charts/
│   └───SPY_backtest_results.png
├───data/
└───src/
    ├───__init__.py
    ├───backtester.py       # 包含核心回测逻辑。
    ├───data_fetcher.py     # 从雅虎财经获取数据。
    ├───main.py             # 运行回测的主脚本。
    └───visualizer.py       # 生成结果图表。
```

## 输出示例

该工具在 `charts/` 目录中生成一个PNG图表文件，以股票代码命名 (例如, `SPY_backtest_results.png`)。此图表显示了各个持有周期的投资回报，并根据购买日期绘制。

![SPY 回测结果](charts/SPY_backtest_results.png)

## 测试

本项目包含单元测试，使用pytest框架。要运行测试，请执行以下命令：

```bash
pytest
```

要查看测试覆盖率报告，请运行：

```bash
pytest --cov=src
```

## 性能优化

本项目实现了多项性能优化以加速回测计算：

1. **并行处理**: 使用Python的`concurrent.futures`模块实现多进程并行计算，充分利用多核CPU资源。
2. **高效数据结构**: 在回测过程中使用优化的数据索引结构，减少数据查找时间。
3. **避免重复计算**: 通过缓存和优化算法减少重复的数据类型转换和计算。

这些优化使得在处理大量历史数据和多个回测场景时能够显著提升性能。
