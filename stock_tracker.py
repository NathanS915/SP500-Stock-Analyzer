# S&P 500 Stock Screener (July 2025)
# Pulls the S&P 500 constituent list from Wikipedia and fetches company financials
# via yfinance. Results are cached to stock_cache.csv after the first run.
# Usage: run the script, then enter a ticker or "sort by <metric>".

#REQUIRED PACKAGES: YFINANCE, PANDAS, LXML
import os
import yfinance as yf
import pandas as pd

CACHE_FILE = 'stock_cache.csv'

def hardcode_ticker(ticker):
    hardcoded = {
        'BRK.B': 'BRK-B', 'BF.B': 'BF-B'
    }
    ticker = ticker.upper()
    return hardcoded.get(ticker, ticker.replace('.', '-'))

def get_info(ticker):
    ticker = hardcode_ticker(ticker)
    stock = yf.Ticker(ticker)
    info = stock.info
    return {
        'TICKER': ticker, 'NAME': info.get('shortName'), 'SECTOR': info.get('sector'), 'PRICE': info.get('currentPrice'), '52W LOW': info.get('fiftyTwoWeekLow'), '52W HIGH': info.get('fiftyTwoWeekHigh'), 'AVG VOL': info.get('averageVolume'), 'MARKET CAP': info.get('marketCap'), 'BETA': info.get('beta'), 'PE': info.get('trailingPE'), 'EPS': info.get('epsTrailingTwelveMonths'), 'FWD DIV': info.get('dividendRate'), 'DIV YIELD': info.get('dividendYield'), '1Y TARGET EST': info.get('targetMeanPrice'),
    }

def get_data():
    print("PROCESSING S&P 500 COMPANY LIST...")
    url = 'https://en.wikipedia.org/wiki/List_of_S%26P_500_companies'
    sp_table = pd.read_html(url)[0]
    tickers = sp_table['Symbol'].tolist()
    
    print("PROCESSING STOCK INFO...")
    stock_data = []
    for i, ticker in enumerate(tickers, 1):
        try:
            data = get_info(ticker)
            stock_data.append(data)
        except Exception as e:
            print("ERROR")

    table = pd.DataFrame(stock_data)
    table.to_csv(CACHE_FILE, index=False)
    print("DATA SAVED")
    return table

if os.path.exists(CACHE_FILE):
    print("LOADING SAVED DATA...")
    stock_table = pd.read_csv(CACHE_FILE)
else:
    stock_table = get_data()

stock_table['TICKER'] = stock_table['TICKER'].apply(hardcode_ticker)
valid_metrics = stock_table.columns.tolist()

print("\nAVAILABLE METRICS:", [col for col in valid_metrics if pd.api.types.is_numeric_dtype(stock_table[col])])

while True:
    user_input = input("\nENTER AN S&P 500 TICKER, OR TYPE 'SORT BY <METRIC>', 'SORT BY SECTOR', 'SORT BY SECTOR AND <METRIC>', OR 'EXIT': ").strip()
    
    if user_input.lower() == 'exit':
        print("EXITING...")
        break

    if user_input.lower().startswith('sort by '):
        metric_input = user_input[8:].strip().lower()
        
        if metric_input.startswith('sector and '):
            sector_metric = metric_input.replace('sector and ', '').strip()
            equal_metric = next((col for col in valid_metrics if col.lower() == sector_metric), None)

            if equal_metric and pd.api.types.is_numeric_dtype(stock_table[equal_metric]):
                sorted_table = stock_table.sort_values(by=['SECTOR', equal_metric], ascending=[True, False])
                print(sorted_table[['TICKER', 'NAME', 'SECTOR', equal_metric]].to_string(index=False))
                print("\nAVAILABLE METRICS:", [col for col in valid_metrics if pd.api.types.is_numeric_dtype(stock_table[col])])
            else:
                print("INVALID METRIC")
                print("\nAVAILABLE METRICS:", [col for col in valid_metrics if pd.api.types.is_numeric_dtype(stock_table[col])])
        else:
            equal_metric = next((col for col in valid_metrics if col.lower() == metric_input), None)

            if equal_metric:
                if equal_metric == 'SECTOR':
                    sorted_table = stock_table.sort_values(by=equal_metric, ascending=True)
                elif pd.api.types.is_numeric_dtype(stock_table[equal_metric]):
                    sorted_table = stock_table.sort_values(by=equal_metric, ascending=False)
                else:
                    print("INVALID METRIC")
                    print("\nAVAILABLE METRICS:", [col for col in valid_metrics if pd.api.types.is_numeric_dtype(stock_table[col])])
                    continue
                print(sorted_table[['TICKER', 'NAME', equal_metric]].to_string(index=False))
                print("\nAVAILABLE METRICS:", [col for col in valid_metrics if pd.api.types.is_numeric_dtype(stock_table[col])])
            else:
                print("INVALID METRIC")
                print("\nAVAILABLE METRICS:", [col for col in valid_metrics if pd.api.types.is_numeric_dtype(stock_table[col])])

    else:
        ticker = hardcode_ticker(user_input)
        result = stock_table[stock_table['TICKER'] == ticker]
        if result.empty:
            print("NO DATA FOUND")
            print("\nAVAILABLE METRICS:", [col for col in valid_metrics if pd.api.types.is_numeric_dtype(stock_table[col])])

        else:
            print("\nSTOCK INFO:")
            for col in result.columns:
                value = result.iloc[0][col]
                print(f"{col:<15}: {value}")
            print("\nAVAILABLE METRICS:", [col for col in valid_metrics if pd.api.types.is_numeric_dtype(stock_table[col])])
