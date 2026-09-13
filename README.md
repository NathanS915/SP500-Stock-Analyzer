# S&P 500 Stock Screener

Python tool that pulls the S&P 500 list from Wikipedia, fetches financials for each company via yfinance, and lets you look up a ticker or rank the whole index by any metric.

## Usage

```
pip install yfinance pandas lxml
python Python_Stock_Tracker.py
```

Then enter a ticker (`AAPL`), a sort command (`sort by PE`, `sort by sector and MARKET CAP`), or `exit`.

First run takes a few minutes to fetch all 500 companies. Results cache to `stock_cache.csv`; delete it to refresh.

Built July 2025.
