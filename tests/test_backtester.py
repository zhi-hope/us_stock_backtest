import pytest
import pandas as pd
from datetime import datetime

from src.backtester import run_backtest

class TestBacktester:
    """Test cases for backtester module"""
    
    def setup_method(self):
        """Set up test data for each test method"""
        # Create sample data for testing
        dates = pd.date_range(start='2020-01-01', end='2023-01-01', freq='D')
        self.sample_data = pd.DataFrame({
            'Date': dates,
            'Close': [100 + i * 0.1 for i in range(len(dates))]  # Simple increasing prices
        })
        self.holding_periods = [
            (1, 'months'), (3, 'months'), (6, 'months'),
            (1, 'years'), (3, 'years')
        ]
    
    def test_run_backtest_success(self):
        """Test successful backtest execution"""
        # Run backtest
        result = run_backtest(self.sample_data, '2021-01-01', self.holding_periods)
        
        # Assertions
        assert isinstance(result, dict)
        assert 'buy_date' in result
        assert 'buy_price' in result
        assert 'holding_results' in result
        assert result['buy_price'] is not None
        assert len(result['holding_results']) > 0
    
    def test_run_backtest_valid_returns(self):
        """Test that backtest returns valid calculations"""
        # Run backtest
        result = run_backtest(self.sample_data, '2021-01-01', [(1, 'years')])
        
        # Get the first holding result
        holding_result = result['holding_results'][0]
        
        # Assertions
        assert holding_result['period'] == '1 years'
        assert holding_result['sell_price'] is not None
        assert holding_result['return_pct'] is not None
        # Since prices are increasing, return should be positive
        assert holding_result['return_pct'] > 0
    
    def test_run_backtest_invalid_date(self):
        """Test backtest with invalid date"""
        # This should raise an IndexError since the date is after all available data
        with pytest.raises(IndexError):
            run_backtest(self.sample_data, '2025-01-01', self.holding_periods)
    
    def test_run_backtest_empty_results(self):
        """Test backtest with empty data"""
        empty_data = pd.DataFrame(columns=['Date', 'Close'])
        with pytest.raises(IndexError):
            run_backtest(empty_data, '2021-01-01', self.holding_periods)