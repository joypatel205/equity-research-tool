import yfinance as yf
import pandas as pd
import os
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class DataFetcher:
    def __init__(self, cache_dir='./data/raw'):
        self.cache_dir = cache_dir
        os.makedirs(cache_dir, exist_ok=True)
    
    def fetch_price_history(self, ticker, period='5y', use_cache=True):
        cache_file = f"{self.cache_dir}/{ticker}_price.csv"
        
        if use_cache and os.path.exists(cache_file):
            logger.info(f"Loading {ticker} from cache")
            return pd.read_csv(cache_file, index_col=0, parse_dates=True)
        
        try:
            logger.info(f"Fetching {ticker} data from yfinance...")
            data = yf.download(ticker, period=period, progress=False)
            
            if data.empty:
                raise ValueError(f"No data found for {ticker}")
            
            data.to_csv(cache_file)
            logger.info(f"Cached {ticker} to {cache_file}")
            return data
        
        except Exception as e:
            logger.error(f"Error fetching {ticker}: {str(e)}")
            raise
    
    def fetch_financial_statements(self, ticker):
        try:
            logger.info(f"Fetching financial statements for {ticker}...")
            stock = yf.Ticker(ticker)
            
            statements = {
                'income_stmt': stock.income_stmt,
                'balance_sheet': stock.balance_sheet,
                'cash_flow': stock.cashflow
            }
            
            return statements
        
        except Exception as e:
            logger.error(f"Error fetching statements for {ticker}: {str(e)}")
            raise
    
    def fetch_company_info(self, ticker):
        try:
            stock = yf.Ticker(ticker)
            info = stock.info
            
            return {
                'sector': info.get('sector', 'N/A'),
                'industry': info.get('industry', 'N/A'),
                'market_cap': info.get('marketCap', None),
                'website': info.get('website', 'N/A')
            }
        
        except Exception as e:
            logger.warning(f"Could not fetch company info: {str(e)}")
            return {}
