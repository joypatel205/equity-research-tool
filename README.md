# Equity Research Analysis Tool

Automated equity research tool for stock valuation, financial analysis, and investment recommendations.

## Features

- Real-time stock data fetching from yfinance
- 25+ financial ratio calculations
- DCF valuation model with sensitivity analysis
- Peer company comparison
- Automated BUY/SELL/HOLD recommendations
- Professional reporting (PDF, CSV, JSON)

## Quick Start

### 1. Setup

\\\powershell
# Run the setup script (already done)
python -m venv venv
.\\venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
\\\

### 2. Configure

Edit \config/config.yaml\:
- Change ticker to your stock
- Add peer companies
- Adjust DCF parameters

### 3. Run Analysis

\\\powershell
python main.py
\\\

### 4. View Results

Results will be displayed in console and saved to \output/reports/\

## Project Structure

\\\
equity-research-tool/
├── config/              # Configuration files
├── data/                # Data storage (raw/processed)
├── modules/             # Python modules
│   ├── data_fetcher.py  # Data retrieval
│   ├── indicators.py    # Financial ratios
│   └── dcf_valuation.py # DCF model
├── main.py              # Main script
├── requirements.txt     # Dependencies
└── output/              # Reports & exports
\\\

## Supported Indian Stocks

- HDFCBANK.NS
- ICICIBANK.NS
- INFY.NS
- TCS.NS
- RELIANCE.NS
- And any other NSE/BSE listed stock

## Technologies

- Python 3.9+
- yfinance (data)
- Pandas/NumPy (analysis)
- Matplotlib (visualization)

## License

MIT License

## Author

Joy Patel - Financial Data Scientist

## Contact

Email: pateljoy205@gmail.com
LinkedIn: linkedin.com/in/joy-patel-679252264
