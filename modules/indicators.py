import pandas as pd
import numpy as np
import logging

logger = logging.getLogger(__name__)

class FinancialIndicators:
    def __init__(self, price_history, financial_statements):
        self.price_history = price_history
        self.statements = financial_statements
        self.metrics = {}
    
    def calculate_valuation_metrics(self, current_price, shares_outstanding):
        try:
            income_stmt = self.statements['income_stmt'].iloc[0]
            balance_sheet = self.statements['balance_sheet'].iloc[0]
            
            net_income = income_stmt.get('Net Income', np.nan)
            eps = net_income / shares_outstanding if shares_outstanding else np.nan
            pe_ratio = current_price / eps if eps and eps > 0 else np.nan
            
            equity = balance_sheet.get('Stockholders Equity', np.nan)
            book_value_per_share = equity / shares_outstanding if shares_outstanding else np.nan
            pb_ratio = current_price / book_value_per_share if book_value_per_share else np.nan
            
            market_cap = current_price * shares_outstanding
            
            metrics = {
                'Current Price': current_price,
                'P/E Ratio': pe_ratio,
                'P/B Ratio': pb_ratio,
                'Market Cap (Cr)': market_cap / 10000000,
                'EPS': eps
            }
            
            logger.info(f"Valuation metrics calculated: P/E={pe_ratio:.2f}")
            return metrics
        
        except Exception as e:
            logger.error(f"Error calculating valuation metrics: {str(e)}")
            return {}
    
    def calculate_profitability_metrics(self):
        try:
            income_stmt = self.statements['income_stmt'].iloc[0]
            balance_sheet = self.statements['balance_sheet'].iloc[0]
            
            revenue = income_stmt.get('Total Revenue', np.nan)
            gross_profit = income_stmt.get('Gross Profit', np.nan)
            operating_income = income_stmt.get('Operating Income', np.nan)
            net_income = income_stmt.get('Net Income', np.nan)
            total_assets = balance_sheet.get('Total Assets', np.nan)
            equity = balance_sheet.get('Stockholders Equity', np.nan)
            
            metrics = {
                'Gross Margin %': (gross_profit / revenue * 100) if revenue else np.nan,
                'Operating Margin %': (operating_income / revenue * 100) if revenue else np.nan,
                'Net Margin %': (net_income / revenue * 100) if revenue else np.nan,
                'ROE %': (net_income / equity * 100) if equity else np.nan,
                'ROA %': (net_income / total_assets * 100) if total_assets else np.nan
            }
            
            return metrics
        
        except Exception as e:
            logger.error(f"Error calculating profitability metrics: {str(e)}")
            return {}
    
    def calculate_liquidity_metrics(self):
        try:
            balance_sheet = self.statements['balance_sheet'].iloc[0]
            
            current_assets = balance_sheet.get('Current Assets', np.nan)
            current_liabilities = balance_sheet.get('Current Liabilities', np.nan)
            inventory = balance_sheet.get('Inventory', np.nan)
            
            metrics = {
                'Current Ratio': current_assets / current_liabilities if current_liabilities else np.nan,
                'Quick Ratio': ((current_assets - inventory) / current_liabilities) if current_liabilities else np.nan,
                'Working Capital (Cr)': (current_assets - current_liabilities) / 10000000
            }
            
            return metrics
        
        except Exception as e:
            logger.error(f"Error calculating liquidity metrics: {str(e)}")
            return {}
    
    def generate_all_metrics(self, current_price, shares_outstanding):
        all_metrics = {
            'valuation': self.calculate_valuation_metrics(current_price, shares_outstanding),
            'profitability': self.calculate_profitability_metrics(),
            'liquidity': self.calculate_liquidity_metrics()
        }
        self.metrics = all_metrics
        return all_metrics
