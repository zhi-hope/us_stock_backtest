import pytest
import pandas as pd
from datetime import datetime
from unittest.mock import patch, MagicMock

from src.data_fetcher import fetch_data

class TestDataFetcher:
    """Test cases for data_fetcher module"""
    
    def test_fetch_data_success(self):
        """Test successful data fetching"""
        # Create mock data with multi-index columns to simulate yfinance format
        dates = pd.date_range(start='2023-01-01', periods=3)
        columns = pd.MultiIndex.from_product([['Open', 'High', 'Low', 'Close', 'Volume'], ['TEST']])
        mock_data = pd.DataFrame([
            [100.0, 105.0, 99.0, 104.0, 1000],
            [101.0, 106.0, 100.0, 105.0, 1100],
            [102.0, 107.0, 101.0, 106.0, 1200]
        ], index=dates, columns=columns)
        
        # Mock yf.download to return our test data
        with patch('src.data_fetcher.yf.download') as mock_download:
            mock_download.return_value = mock_data
            
            # Call the function
            result = fetch_data('TEST', '2023-01-01', '2023-01-03')
            
            # Assertions
            assert isinstance(result, pd.DataFrame)
            assert len(result) == 3
            assert list(result.columns) == ['Date', 'Open', 'High', 'Low', 'Close', 'Volume']
            assert not result.empty
    
    def test_fetch_data_empty_result(self):
        """Test when no data is returned"""
        # Mock yf.download to return empty DataFrame
        with patch('src.data_fetcher.yf.download') as mock_download:
            mock_download.return_value = pd.DataFrame()
            
            # Call the function
            result = fetch_data('TEST', '2023-01-01', '2023-01-03')
            
            # Assertions
            assert isinstance(result, pd.DataFrame)
            assert result.empty
    
    def test_fetch_data_exception_handling(self):
        """Test exception handling in fetch_data"""
        # Mock yf.download to raise an exception
        with patch('src.data_fetcher.yf.download') as mock_download:
            mock_download.side_effect = Exception("Network error")
            
            # Call the function
            result = fetch_data('TEST', '2023-01-01', '2023-01-03')
            
            # Assertions
            assert isinstance(result, pd.DataFrame)
            assert result.empty