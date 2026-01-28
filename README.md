# 🚀 UnderDog Frontier Tracker

Automatically track emerging markets and frontier stocks daily at market close.

## Features

✅ **19 Frontier Market Assets** - Emerging markets, ETFs, and high-potential stocks  
✅ **Technical Analysis** - RSI, Beta, and risk profiling  
✅ **Automated Daily Runs** - GitHub Actions runs at 4:30 PM UTC every weekday  
✅ **CSV Reports** - Daily snapshots saved to `Frontier_Data/`  
✅ **Zero Local Storage** - Everything runs in the cloud  

## Assets Tracked

### 🛡️ Safe Havens
- MercadoLibre (MELI), Nu Holdings (NU), Kaspi.kz (KSPI), Copa Holdings (CPA), MakeMyTrip (MMYT), HDFC Bank (HDB), Grab (GRAB)

### ⚠️ Wildlands  
- VinFast (VFS), Jumia (JMIA), YPF Energy (YPF), Argentina ETF (ARGT), Turkey ETF (TUR), Poland ETF (EPOL), Vietnam ETF (VNM)

### 🎲 Bonus Plays
- Cameco (CCJ), StoneCo (STNE), Sea Limited (SE), Adecoagro (AGRO), Embraer (ERJ)

## Setup

### Option 1: GitHub Actions (Automated)

The tracker runs automatically every weekday at **4:30 PM UTC** via GitHub Actions.

**View runs:**
- Go to your repo → Actions → "UnderDog Tracker - Daily Run"

**Download results:**
- Go to recent workflow run → Artifacts → Download `tracker-results`

### Option 2: Manual Run

```bash
pip install yfinance pandas numpy
python UnderDog.py
```

Results saved to `Frontier_Data/tracker_YYYY-MM-DD.csv`

## Configuration

Edit `UnderDog.py` to:
- Change ASSETS list
- Modify market benchmark (MARKET_TICKER)
- Adjust risk thresholds

## Outputs

- **CSV** - Clean data for Excel/Pandas analysis
- **Logs** - Execution history in GitHub Actions
- **Terminal** - Live metrics table

## License

MIT - Use freely!

---

**Status:** ✅ Running automatically via GitHub Actions  
**Last Update:** See GitHub Actions tab  
**Data:** 6 years historical + live prices daily
