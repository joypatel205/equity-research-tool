import numpy as np
import pandas as pd
import logging

logger = logging.getLogger(__name__)

class DCFValuation:
    def __init__(self, revenue_current, fcf_current, projection_years=5, 
                 terminal_growth_rate=0.025, wacc=0.10, net_debt=0, shares_outstanding=1):
        
        self.revenue_current = revenue_current
        self.fcf_current = fcf_current
        self.projection_years = projection_years
        self.terminal_growth = terminal_growth_rate
        self.wacc = wacc
        self.net_debt = net_debt
        self.shares_outstanding = shares_outstanding
        
        self.fcf_projections = []
        self.pv_fcf = []
        self.terminal_value = 0
        self.enterprise_value = 0
        self.equity_value = 0
        self.value_per_share = 0
    
    def estimate_fcf(self, growth_rates, fcf_margin=None):
        try:
            if len(growth_rates) != self.projection_years:
                raise ValueError(f"Expected {self.projection_years} rates, got {len(growth_rates)}")
            
            fcf_list = []
            revenue = self.revenue_current
            
            if fcf_margin is None:
                fcf_margin = self.fcf_current / self.revenue_current
            
            for growth in growth_rates:
                revenue = revenue * (1 + growth)
                fcf = revenue * fcf_margin
                fcf_list.append(fcf)
            
            self.fcf_projections = fcf_list
            logger.info(f"FCF projections calculated")
            return fcf_list
        
        except Exception as e:
            logger.error(f"Error in FCF projection: {str(e)}")
            raise
    
    def calculate_pv_fcf(self):
        try:
            if not self.fcf_projections:
                raise ValueError("Call estimate_fcf() first")
            
            pv_list = []
            for year, fcf in enumerate(self.fcf_projections, 1):
                df = 1 / ((1 + self.wacc) ** year)
                pv = fcf * df
                pv_list.append(pv)
            
            total_pv = sum(pv_list)
            self.pv_fcf = pv_list
            logger.info(f"Total PV of FCF = {total_pv:.0f} Cr")
            return pv_list, total_pv
        
        except Exception as e:
            logger.error(f"Error calculating PV: {str(e)}")
            raise
    
    def calculate_terminal_value(self):
        try:
            if self.wacc <= self.terminal_growth:
                raise ValueError(f"WACC must be > terminal growth")
            
            if not self.fcf_projections:
                raise ValueError("Calculate FCF first")
            
            final_year_fcf = self.fcf_projections[-1]
            tv = (final_year_fcf * (1 + self.terminal_growth)) / (self.wacc - self.terminal_growth)
            
            final_df = 1 / ((1 + self.wacc) ** self.projection_years)
            pv_tv = tv * final_df
            
            self.terminal_value = tv
            logger.info(f"Terminal Value = {tv:.0f} Cr, PV = {pv_tv:.0f} Cr")
            return tv, pv_tv
        
        except Exception as e:
            logger.error(f"Error calculating terminal value: {str(e)}")
            raise
    
    def calculate_enterprise_value(self):
        try:
            _, pv_fcf_total = self.calculate_pv_fcf()
            _, pv_tv = self.calculate_terminal_value()
            ev = pv_fcf_total + pv_tv
            self.enterprise_value = ev
            logger.info(f"Enterprise Value = {ev:.0f} Cr")
            return ev
        
        except Exception as e:
            logger.error(f"Error calculating EV: {str(e)}")
            raise
    
    def calculate_equity_value(self):
        try:
            if self.enterprise_value == 0:
                self.calculate_enterprise_value()
            
            equity_value = self.enterprise_value - self.net_debt
            self.equity_value = equity_value
            logger.info(f"Equity Value = {equity_value:.0f} Cr")
            return equity_value
        
        except Exception as e:
            logger.error(f"Error calculating equity value: {str(e)}")
            raise
    
    def calculate_value_per_share(self):
        try:
            if self.equity_value == 0:
                self.calculate_equity_value()
            
            if self.shares_outstanding == 0:
                raise ValueError("Shares outstanding must be > 0")
            
            value_per_share = self.equity_value / self.shares_outstanding
            self.value_per_share = value_per_share
            logger.info(f"Intrinsic Value per Share = Rs {value_per_share:.2f}")
            return value_per_share
        
        except Exception as e:
            logger.error(f"Error calculating value per share: {str(e)}")
            raise
