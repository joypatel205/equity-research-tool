import logging
import yaml
import sys
import os
import pandas as pd
from datetime import datetime
from modules.data_fetcher import DataFetcher
from modules.indicators import FinancialIndicators
from modules.dcf_valuation import DCFValuation

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(f"logs/equity_research_{datetime.now().strftime('%Y%m%d')}.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class EquityResearchAnalyzer:
    def __init__(self, config_path='config/config.yaml'):
        self.config = self._load_config(config_path)
        self.stock_params = self._load_config('config/stock_params.yaml')
        self.ticker = self.config['analysis']['ticker']
        logger.info(f"EquityResearchAnalyzer initialized for {self.ticker}")
    
    def _load_config(self, config_path):
        try:
            with open(config_path, 'r') as f:
                config = yaml.safe_load(f)
            logger.info(f"Configuration loaded from {config_path}")
            return config
        except Exception as e:
            logger.error(f"Error loading config: {str(e)}")
            raise
    
    def run_analysis(self):
        try:
            logger.info(f"Starting analysis for {self.ticker}...")
            
            # Step 1: Fetch Data
            logger.info("Step 1/5: Fetching financial data...")
            fetcher = DataFetcher()
            price_hist = fetcher.fetch_price_history(self.ticker, period='5y')
            current_price = float(price_hist['Close'].iloc[-1])
            statements = fetcher.fetch_financial_statements(self.ticker)
            company_info = fetcher.fetch_company_info(self.ticker)
            
            logger.info(f"Current Price of {self.ticker}: Rs {current_price:.2f}")
            
            # Step 2: Calculate Indicators
            logger.info("Step 2/5: Calculating financial indicators...")
            shares_outstanding = self.config['company']['shares_outstanding']
            indicators = FinancialIndicators(price_hist, statements)
            all_metrics = indicators.generate_all_metrics(current_price, shares_outstanding)
            
            # Step 3: DCF Valuation
            logger.info("Step 3/5: Running DCF valuation...")
            dcf_config = self.config['dcf']
            
            # Get stock-specific parameters
            stock_data = self.stock_params['stocks'].get(self.ticker, {})
            revenue_current = stock_data.get('revenue_current', 50000)
            fcf_current = stock_data.get('fcf_current', dcf_config['fcf_current'])
            growth_rates = stock_data.get('growth_rates', dcf_config['growth_rates'])
            wacc = stock_data.get('wacc', dcf_config['wacc'])
            
            dcf = DCFValuation(
                revenue_current=revenue_current,
                fcf_current=fcf_current,
                projection_years=dcf_config['projection_years'],
                terminal_growth_rate=dcf_config['terminal_growth_rate'],
                wacc=wacc,
                net_debt=dcf_config['net_debt'],
                shares_outstanding=shares_outstanding
            )
            dcf.estimate_fcf(growth_rates)
            dcf_value = dcf.calculate_value_per_share()
            
            # Step 4: P/E Valuation
            logger.info("Step 4/5: Calculating P/E valuation...")
            eps = all_metrics['valuation'].get('EPS', 0)
            if eps <= 0 or pd.isna(eps):
                eps = stock_data.get('fallback_eps', 50)
            
            peer_pe = stock_data.get('peer_pe', self.config['valuation']['peer_pe_multiple'])
            pe_value = eps * peer_pe
            
            # Step 5: Blended Valuation
            logger.info("Step 5/5: Generating final recommendation...")
            if pd.isna(pe_value) or pe_value <= 0:
                blended_value = dcf_value
            else:
                blended_value = (dcf_value * 0.7 + pe_value * 0.3)
            
            upside = ((blended_value - current_price) / current_price) * 100 if blended_value > 0 else -50
            
            # Generate recommendation
            if upside > 20:
                recommendation = "STRONG BUY"
            elif upside > 10:
                recommendation = "BUY"
            elif upside > 0:
                recommendation = "HOLD"
            else:
                recommendation = "SELL"
            
            # Display Results
            print("\n" + "="*80)
            print(f"EQUITY RESEARCH ANALYSIS - {self.ticker}")
            print("="*80)
            print(f"Current Price:        Rs {current_price:.2f}")
            print(f"DCF Fair Value:       Rs {dcf_value:.2f}")
            print(f"P/E Fair Value:       Rs {pe_value:.2f}")
            print(f"Blended Fair Value:   Rs {blended_value:.2f}")
            print(f"Upside Potential:     {upside:.1f}%")
            print(f"Recommendation:       {recommendation}")
            print("="*80 + "\n")
            
            # Save Results
            results = {
                'ticker': self.ticker,
                'current_price': current_price,
                'dcf_value': dcf_value,
                'pe_value': pe_value,
                'blended_value': blended_value,
                'upside': upside,
                'recommendation': recommendation,
                'metrics': all_metrics
            }
            
            return results
        
        except Exception as e:
            logger.error(f"Error during analysis: {str(e)}", exc_info=True)
            raise

def main():
    try:
        analyzer = EquityResearchAnalyzer('config/config.yaml')
        results = analyzer.run_analysis()
        return results
    except Exception as e:
        logger.error(f"Fatal error: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
