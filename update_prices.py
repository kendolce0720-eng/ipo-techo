import json
from datetime import datetime, timezone, timedelta
import yfinance as yf

JST = timezone(timedelta(hours=9))
DATA_PATH = "data.json"

def main():
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    updated_count = 0
    for item in data.get("items", []):
        if not item.get("listed"):
            continue
        code = item.get("code", "").strip()
        if not code:
            continue
        ticker_symbol = f"{code}.T"
        try:
            tk = yf.Ticker(ticker_symbol)
            hist = tk.history(period="5d")
            if hist.empty:
                print(f"[SKIP] {ticker_symbol}: no data")
                continue
            last_row = hist.iloc[-1]
            last_date = hist.index[-1].strftime("%Y-%m-%d")
            last_close = int(round(float(last_row["Close"])))
            post = item.setdefault("post", {
                "conditionAmount": (item.get("offerPrice") or 0) * 100,
                "openPrice": item.get("offerPrice") or 0,
                "history": []
            })
            history = post.setdefault("history", [])
            existing = next((h for h in history if h["date"] == last_date), None)
            if existing:
                existing["price"] = last_close
            else:
                history.append({"date": last_date, "price": last_close})
            history.sort(key=lambda x: x["date"])
            post["currentPrice"] = last_close
            updated_count += 1
            print(f"[OK] {ticker_symbol}: {last_date} -> {last_close} yen")
        except Exception as e:
            print(f"[ERROR] {ticker_symbol}: {e}")

    data["lastUpdated"] = datetime.now(JST).strftime("%Y-%m-%d %H:%M JST")
    with open(DATA_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"Done. Updated {updated_count} stocks.")

if __name__ == "__main__":
    main()
