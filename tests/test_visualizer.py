import pytest
import pandas as pd
import os
import tempfile
from unittest.mock import patch, MagicMock

from src.visualizer import plot_results

class TestVisualizer:
    """Test cases for visualizer module"""
    
    def setup_method(self):
        """Set up test data for each test method"""
        self.sample_results = [
            {
                'buy_date': '2020-01-01',
                'buy_price': 100,
                'holding_results': [
                    {'period': '1 months', 'return_pct': 5.0},
                    {'period': '3 months', 'return_pct': 10.0},
                    {'period': '1 years', 'return_pct': 20.0}
                ]
            },
            {
                'buy_date': '2020-06-01',
                'buy_price': 110,
                'holding_results': [
                    {'period': '1 months', 'return_pct': -2.0},
                    {'period': '3 months', 'return_pct': 15.0},
                    {'period': '1 years', 'return_pct': 25.0}
                ]
            }
        ]
    
    def test_plot_results_success(self):
        """Test successful plotting of results"""
        # Create a temporary directory for output
        with tempfile.TemporaryDirectory() as temp_dir:
            # Call the function
            plot_results(self.sample_results, 'TEST', temp_dir)
            
            # Check that the file was created
            expected_file = os.path.join(temp_dir, 'TEST_backtest_results.png')
            assert os.path.exists(expected_file)
    
    def test_plot_results_empty_data(self):
        """Test plotting with empty results"""
        # Create a temporary directory for output
        with tempfile.TemporaryDirectory() as temp_dir:
            # Call the function with empty data
            plot_results([], 'TEST', temp_dir)
            
            # Check that no file was created
            expected_file = os.path.join(temp_dir, 'TEST_backtest_results.png')
            assert not os.path.exists(expected_file)
    
    def test_plot_results_invalid_data(self):
        """Test plotting with invalid results data"""
        # Create invalid data (missing keys)
        invalid_results = [
            {
                'buy_date': '2020-01-01',
                # Missing 'buy_price' and 'holding_results'
            }
        ]
        
        # Create a temporary directory for output
        with tempfile.TemporaryDirectory() as temp_dir:
            # Call the function with invalid data
            plot_results(invalid_results, 'TEST', temp_dir)
            
            # Check that no file was created
            expected_file = os.path.join(temp_dir, 'TEST_backtest_results.png')
            assert not os.path.exists(expected_file)