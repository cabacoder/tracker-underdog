import yfinance as yf
import pandas as pd
import numpy as np
import os
from datetime import datetime, timedelta

# ==========================================
# ⚙️ CONFIGURATION & ASSET LIST
# ==========================================
# BENCHMARK for Beta Calculation (S&P 500)
MARKET_TICKER = "^GSPC" 

# THE WATCHLIST
# Format: (Ticker, Name, Region, Category, Verdict)
ASSETS = [
    # 🛡️ SAFE HAVENS
    ("MELI", "MercadoLibre", "🇦🇷 Arg/LatAm", "SAFE", "The 'Amazon' of LatAm"),
    ("NU",   "Nu Holdings",  "🇧🇷 Brazil",    "SAFE", "Fortress Balance Sheet"),
    ("KSPI", "Kaspi.kz",     "🇰🇿 Kazakhstan","SAFE", "Super-App Monopoly"),
    ("CPA",  "Copa Holdings","🇵🇦 Panama",    "SAFE", "Top Airline Efficiency"),
    ("MMYT", "MakeMyTrip",   "🇮🇳 India",     "SAFE", "Travel Boom Proxy"),
    ("HDB",  "HDFC Bank",    "🇮🇳 India",     "SAFE", "Systemic Banking Giant"),
    ("GRAB", "Grab Holdings","🇸🇬 SE Asia",   "SAFE", "Turnaround Profitable"),

    # ⚠️ WILDLANDS
    ("VFS",  "VinFast Auto", "🇻🇳 Vietnam",   "WILD", "☢️ Falling Knife"),
    ("JMIA", "Jumia Tech",   "🌍 Africa",    "WILD", "⚠️ High Volatility"),
    ("YPF",  "YPF Energy",   "🇦🇷 Argentina", "WILD", "🔥 Momentum Leader"),
    ("ARGT", "Argentina ETF","🇦🇷 Argentina", "WILD", "⚡ Policy Play"),
    ("TUR",  "Turkey ETF",   "🇹🇷 Turkey",    "WILD", "⚠️ Inflation Hedge"),
    ("EPOL", "Poland ETF",   "🇵🇱 Poland",    "WILD", "🛡️ Geopolitics Play"),
    ("VNM",  "Vietnam ETF",  "🇻🇳 Vietnam",   "WILD", "⏳ Value Trap?"),

    # 🎲 BONUS / FUN
    ("CCJ",  "Cameco Corp",  "🇨🇦 Can/Kaz",   "BONUS", "☢️ Uranium Supercycle"),
    ("STNE", "StoneCo",      "🇧🇷 Brazil",    "BONUS", "💳 Fintech Turnaround"),
    ("SE",   "Sea Limited",  "🇸🇬 Singapore", "BONUS", "🎮 Gaming + Ecom"),
    ("AGRO", "Adecoagro",    "🇦🇷 Arg/Uru",   "BONUS", "🌾 Global Food Security"),
    ("ERJ",  "Embraer SA",   "🇧🇷 Brazil",    "BONUS", "✈️ Aerospace Defense"),
]

# ==========================================
# 📊 TECHNICAL ANALYSIS FUNCTIONS
# ==========================================

def calculate_rsi(series, period=14):
    """Calculates Relative Strength Index (RSI)"""
    delta = series.diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    rs = gain / loss
    return 100 - (100 / (1 + rs))

def get_returns(history):
    """Calculates returns for various timeframes based on available data"""
    current_price = history['Close'].iloc[-1]
    today = history.index[-1]
    
    # Helper to find closest price N days/years ago
    def get_price_ago(days=None, specific_date=None):
        target_date = today - timedelta(days=days) if days else specific_date
        # Find index closest to target_date (search backwards)
        idx = history.index.get_indexer([target_date], method='nearest')[0]
        if idx < 0 or idx >= len(history): return None # Not enough history
        return history['Close'].iloc[idx]

    # YTD (Year To Date)
    start_of_year = datetime(today.year, 1, 1)
    price_ytd = get_price_ago(specific_date=start_of_year)
    
    # Historical Prices
    price_1y = get_price_ago(days=365)
    price_3y = get_price_ago(days=365*3)
    price_5y = get_price_ago(days=365*5)
    price_max = history['Close'].iloc[0] # First available price (IPO/Listing)
    max_date = history.index[0].year

    # Calculate % Change
    def calc_pct(old, new):
        return ((new - old) / old) * 100 if old else None

    return {
        "Price": current_price,
        "YTD": calc_pct(price_ytd, current_price),
        "1Y": calc_pct(price_1y, current_price),
        "3Y": calc_pct(price_3y, current_price),
        "5Y": calc_pct(price_5y, current_price),
        "Max": calc_pct(price_max, current_price),
        "Since": max_date
    }

# ==========================================
# 🚀 MAIN ENGINE
# ==========================================
def run_frontier_bot():
    print(f"\n🚀 ACTIVATING FRONTIER BOT...")
    print(f"📡 CONNECTING TO LIVE MARKETS via YFINANCE...")
    
    # 1. Prepare Tickers
    all_tickers = [x[0] for x in ASSETS] + [MARKET_TICKER]
    
    # 2. Download data - use individual downloads for reliability
    print(f"📥 Downloading {len(all_tickers)} tickers (6 years of data)...")
    prices_dict = {}
    
    for ticker in all_tickers:
        try:
            data = yf.download(ticker, period="6y", interval="1d", progress=False)
            if data is not None and len(data) > 0:
                # Handle different column structures
                if isinstance(data.columns, pd.MultiIndex):
                    # Multi-index case - extract Close from the first level
                    if 'Close' in data.columns.get_level_values(0):
                        close_col = data[('Close', ticker)]
                        prices_dict[ticker] = close_col
                    elif 'Adj Close' in data.columns.get_level_values(0):
                        close_col = data[('Adj Close', ticker)]
                        prices_dict[ticker] = close_col
                else:
                    # Simple columns case
                    if 'Adj Close' in data.columns:
                        prices_dict[ticker] = data['Adj Close']
                    elif 'Close' in data.columns:
                        prices_dict[ticker] = data['Close']
        except Exception as e:
            pass  # Silently skip failed tickers
    
    if not prices_dict:
        print("❌ ERROR: No data downloaded successfully.")
        return
    
    # Combine into single dataframe (align dates)
    prices = pd.DataFrame(prices_dict)

    # Check if market ticker exists in data
    if MARKET_TICKER not in prices.columns:
        print(f"⚠️ WARNING: Market ticker {MARKET_TICKER} not found in downloaded data. Using 1.0 as beta fallback.")
        market_series = None
    else:
        market_series = prices[MARKET_TICKER]
    
    results = []

    for asset in ASSETS:
        ticker, name, region, category, verdict = asset
        
        try:
            # Extract single stock series (drop NaNs)
            if ticker not in prices.columns:
                print(f"⚠️ No data for {ticker}")
                continue
            
            stock_series = prices[ticker].dropna()
            
            if stock_series.empty:
                print(f"⚠️ No data for {ticker} (after dropna)")
                continue

            # --- CALCULATE RETURNS ---
            metrics = get_returns(pd.DataFrame({'Close': stock_series}))
            
            # --- CALCULATE RSI ---
            # Need strict 14 days of data
            rsi_val = calculate_rsi(stock_series).iloc[-1]
            
            # --- CALCULATE BETA ---
            # Covariance of last 1 year daily returns
            stock_rets = stock_series.pct_change().tail(252)
            
            if market_series is not None:
                market_rets = market_series.pct_change().tail(252)
                
                # Align dates
                aligned_rets = pd.concat([stock_rets, market_rets], axis=1).dropna()
                if not aligned_rets.empty:
                    cov = aligned_rets.cov().iloc[0, 1]
                    var = aligned_rets.iloc[:, 1].var()
                    beta = cov / var if var != 0 else 1.0
                else:
                    beta = 1.0
            else:
                beta = 1.0

            # --- FORMATTING ---
            # Helper for color-coding or N/A
            def fmt(val): return f"{val:+.1f}%" if val is not None else "N/A"
            
            # Risk Profile based on Beta/RSI
            risk_label = "MED"
            if beta > 1.5 or rsi_val > 75 or rsi_val < 25: risk_label = "HIGH"
            if beta < 0.8: risk_label = "LOW"
            if beta > 2.0: risk_label = "EXTREME"

            results.append({
                "Category": category,
                "Asset": name,
                "Ticker": ticker,
                "Region": region,
                "Price": f"${metrics['Price']:.2f}",
                "YTD": fmt(metrics['YTD']),
                "1Y": fmt(metrics['1Y']),
                "3Y": fmt(metrics['3Y']),
                "5Y": fmt(metrics['5Y']),
                "Max Return": f"{fmt(metrics['Max'])}",
                "Since": metrics['Since'],
                "Beta": f"{beta:.2f}",
                "RSI": f"{rsi_val:.0f}",
                "Risk": risk_label,
                "Verdict": verdict
            })
            
        except Exception as e:
            print(f"❌ Error calculating {ticker}: {e}")

    # 3. Create DataFrame
    df = pd.DataFrame(results)
    
    # Check if we have any results
    if df.empty:
        print("\n⚠️ ERROR: No data was successfully retrieved. Check your internet connection or ticker symbols.")
        print("This may be a yfinance connectivity issue. Try running again in a few moments.")
        return

    # 4. Display Logic
    print("\n" + "="*145)
    print(f"🌍 FRONTIER SURVIVOR TRACKER | LIVE DATA | {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print("="*145)

    # Universal format string for print
    row_fmt = "{:<16} {:<6} {:<15} {:<8} {:<8} {:<8} {:<8} {:<8} {:<14} {:<8} {:<5} {:<8} {:<25}"
    
    # Function to print a category block
    def print_category(cat_name, cat_code):
        print(f"\n📌 {cat_name}")
        print("-" * 145)
        print(row_fmt.format("ASSET", "TICK", "REGION", "PRICE", "YTD", "1-YR", "3-YR", "5-YR", "MAX (Since)", "BETA", "RSI", "RISK", "VERDICT"))
        print("-" * 145)
        
        subset = df[df['Category'] == cat_code]
        for _, row in subset.iterrows():
            # Clean Max Return string
            max_str = f"{row['Max Return']} ({row['Since']})"
            print(row_fmt.format(
                row['Asset'], row['Ticker'], row['Region'], row['Price'], 
                row['YTD'], row['1Y'], row['3Y'], row['5Y'], max_str, 
                row['Beta'], row['RSI'], row['Risk'], row['Verdict']
            ))

    print_category("SAFE HAVENS (Sturdy Balance Sheets)", "SAFE")
    print_category("THE WILDLANDS (High Volatility / Crash Recovery)", "WILD")
    print_category("BONUS / FUN (Global Lottery Tickets)", "BONUS")
    print("-" * 145)

    # 5. Save to CSV (The "Folder" Requirement)
    folder_name = "Frontier_Data"
    os.makedirs(folder_name, exist_ok=True)
    
    filename = f"{folder_name}/tracker_{datetime.now().strftime('%Y-%m-%d')}.csv"
    df.to_csv(filename, index=False)
    print(f"\n💾 REPORT SAVED SUCCESSFULLY TO: {filename}")
    print(f"✅ You can now import this CSV into Excel or Pandas for analysis.")

if __name__ == "__main__":
    run_frontier_bot()