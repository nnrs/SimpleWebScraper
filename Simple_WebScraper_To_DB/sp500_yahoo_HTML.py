import re
import json
import requests
import mysql.connector as mysql
from bs4 import BeautifulSoup

DB_CFG = dict(host="localhost", port=3306, user="appuser", password="appsecret", database="workshop")
SYMBOL = "^GSPC"
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

def fetch_sp500_html():
    url = "https://finance.yahoo.com/quote/%5EGSPC"
    r = requests.get(url, headers=HEADERS, timeout=15)
    r.raise_for_status()

    # 1) Try embedded JSON (more stable)
    m = re.search(r'root\.App\.main\s*=\s*({.*?});\s*}\(this\)\);\s*</script>', r.text, re.S)
    if m:
        data = json.loads(m.group(1))
        try:
            price = data["context"]["dispatcher"]["stores"]["QuoteSummaryStore"]["price"]["regularMarketPrice"]["raw"]
            return float(price), {"mode": "json"}
        except Exception:
            pass

    # 2) Fallback: parse visible price element
    soup = BeautifulSoup(r.text, "html.parser")
    span = soup.find("fin-streamer", {"data-field": "regularMarketPrice"})
    if span and span.text:
        return float(span.text.replace(",", "")), {"mode": "html"}

    raise RuntimeError("Could not extract ^GSPC price from Yahoo page")

def insert_row(conn, src, sym, price, meta):
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO sp500_prices (source, symbol, price_usd, meta_json) VALUES (%s, %s, %s, %s)",
            (src, sym, price, json.dumps(meta))
        )
    conn.commit()

def main():
    price, meta = fetch_sp500_html()
    conn = mysql.connect(**DB_CFG)
    insert_row(conn, "yahoo_html", SYMBOL, price, meta)
    conn.close()
    print(f"Inserted S&P 500 price {price} from yahoo_html")

if __name__ == "__main__":
    main()
