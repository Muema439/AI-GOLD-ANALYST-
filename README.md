# AI Gold Analyst — XAUUSD

A responsive Streamlit web app for analysing MT5 and TradingView chart screenshots.
It is designed to work in a desktop browser and a mobile browser on Android.

## What it does

- Accepts up to six PNG, JPG, JPEG or WEBP chart screenshots.
- Lets you label every screenshot with its timeframe and platform.
- Compares short-term charts (M15/M30/H1) with swing charts (H4/D1/W1).
- Reviews visible market structure, support/resistance, patterns, breakouts and liquidity areas.
- Produces conditional bullish, bearish and range scenarios.
- Explains confirmation and invalidation conditions.
- Includes risk-discipline guidance and a downloadable Markdown report.

## What it does NOT do

- Does not connect to MT5 or receive live prices.
- Does not execute, place, modify or close trades.
- Does not guarantee direction or profitability.
- Does not calculate broker-accurate lot sizes. XAUUSD contract size, tick value,
  account currency, spread and commissions differ by broker.
- Does not independently verify a user-entered current price.

## Requirements

- Python 3.10 or newer.
- An OpenAI API key with access to a vision-capable model.
- Internet connection.

API usage is billed separately from a ChatGPT subscription. Check your API account's
billing and model access before using the app.

## Run locally on a computer

1. Install Python 3.10+.
2. Extract this project folder.
3. Open a terminal in the folder.
4. Create and activate a virtual environment (recommended):

   Windows:
   ```powershell
   py -m venv .venv
   .venv\Scripts\activate
   ```

   macOS/Linux:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

5. Install packages:
   ```bash
   pip install -r requirements.txt
   ```

6. Copy `.env.example` to `.env` and insert your API key:
   ```text
   OPENAI_API_KEY=your_real_key
   OPENAI_MODEL=gpt-6-sol
   ```

7. Start the app:
   ```bash
   streamlit run app.py
   ```

8. Open the local URL shown in the terminal (normally http://localhost:8501).

## Use it on Android

### Option A — Run on your own computer and open it on the phone
Both devices must be on the same Wi-Fi network.

1. Start Streamlit on the computer with:
   ```bash
   streamlit run app.py --server.address 0.0.0.0
   ```
2. Find your computer's local IPv4 address (for example, 192.168.1.20).
3. On Android, open Chrome and visit:
   `http://COMPUTER-IP:8501`
4. Allow the connection through your computer firewall if prompted.

This works only while the computer and app are running on the same network.

### Option B — Deploy online
1. Put the project in a private or public GitHub repository (do not upload `.env`).
2. Create a Streamlit Community Cloud app and select `app.py` as the entry point.
3. In the app's Settings → Secrets, add:
   ```toml
   OPENAI_API_KEY = "your_real_key"
   OPENAI_MODEL = "gpt-6-sol"
   ```
4. Deploy and open the generated HTTPS app URL on Android or computer.

For a private trading tool, review the hosting provider's privacy and access controls.
Do not make an app containing your API key public.

## Security

- Keep `.env` and `.streamlit/secrets.toml` private.
- Never paste an API key into source code or share it in screenshots.
- If a key is exposed, revoke it and create a new one.
- Use hosting secrets for deployed apps.
- Uploaded chart screenshots are sent to the OpenAI API for analysis.

## Better screenshot practice

Upload separate charts with timeframe and price scale visible. A useful set is:
D1 + H4 for swing context, H1 + M15 for short-term execution context.
Avoid blurry, cropped or compressed screenshots.

## Important trading warning

This is an educational chart-reading assistant. AI can misread candle shapes, chart labels,
indicators and price levels. Verify every observation on your broker platform. Always define
risk before a trade, use a stop-loss, and test the workflow on a demo account before relying
on it in live markets.
