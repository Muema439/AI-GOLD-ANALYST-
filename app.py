import base64
import os
from datetime import datetime, timezone
from io import BytesIO

import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI
from PIL import Image

load_dotenv()

st.set_page_config(
    page_title="AI Gold Analyst",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    .block-container {padding-top: 1.3rem; padding-bottom: 2rem; max-width: 1200px;}
    [data-testid="stMetric"] {background: rgba(128,128,128,.08); padding: 12px; border-radius: 12px;}
    .small-note {font-size: .86rem; opacity: .8;}
    @media (max-width: 640px) {
        .block-container {padding-left: 1rem; padding-right: 1rem;}
    }
</style>
""", unsafe_allow_html=True)

APP_TITLE = "AI GOLD ANALYST"
DEFAULT_MODEL = os.getenv("OPENAI_MODEL", "gpt-6-sol")
MAX_IMAGES = 6
MAX_IMAGE_MB = 12

SYSTEM_INSTRUCTIONS = """
You are a cautious technical-analysis assistant specializing exclusively in XAUUSD (spot gold).
You analyse user-supplied MT5/TradingView chart screenshots. You are NOT a broker, signal seller,
or financial adviser. You cannot see live market prices unless they are clearly visible in the
uploaded screenshots or explicitly supplied by the user.

Core rules:
- Treat screenshots as visual evidence, not a complete market data feed.
- Never invent a current price, candle value, indicator reading, support/resistance price,
  entry, stop, target, spread, or news event. If labels are unreadable, say so.
- Distinguish clearly between (a) what is visible, (b) interpretation, and (c) conditional scenarios.
- Do not claim certainty or fabricate probability/confidence percentages.
- If timeframe labels are not supplied or visible, ask for clarification in the report.
- Use the user's timeframe labels. Do not assume every image has the same timeframe.
- Analyse short-term context (M15/M30/H1) and swing context (H4/D1/W1) separately where
  relevant. Explain timeframe conflicts.
- Look for market structure, trend, swing highs/lows, support/resistance zones, supply/demand,
  liquidity sweeps, breakouts/retests, false breaks, candle patterns, momentum and visible indicators.
- A pattern is not confirmed until price action confirms it. Describe the confirmation needed.
- Give bullish, bearish and range-bound scenarios. State what would invalidate each.
- If the chart is unclear, contradictory, incomplete, or has poor risk/reward, recommend WAIT.
- Only propose an entry/stop/target if the screenshot provides enough readable price information.
  Otherwise describe the setup conceptually and explicitly say exact levels cannot be read.
- A stop-loss is mandatory for any trade plan. Never recommend averaging down or removing a stop.
- Do not encourage revenge trading, over-leverage, or attempts to recover losses quickly.
- A risk calculator is educational arithmetic only; it does not know the broker's contract size,
  tick value, spread, commission, or execution rules.
- Finish with a concise verdict: WAIT / bullish setup developing / bearish setup developing /
  range conditions. Do not issue an unconditional BUY or SELL command.
"""

def get_api_key():
    key = os.getenv("OPENAI_API_KEY", "").strip()
    if key:
        return key
    try:
        return str(st.secrets.get("OPENAI_API_KEY", "")).strip()
    except Exception:
        return ""

def resize_image(uploaded_file):
    """Normalize and resize images to reduce request size while retaining chart legibility."""
    image = Image.open(uploaded_file).convert("RGB")
    image.thumbnail((2200, 2200))
    buffer = BytesIO()
    image.save(buffer, format="JPEG", quality=92, optimize=True)
    return buffer.getvalue(), image.size

def build_prompt(chart_items, style, focus, current_price, notes, account_size, risk_pct):
    chart_descriptions = "\n".join(
        f"- Image {i+1}: timeframe={item['timeframe']}; platform={item['platform']}; "
        f"filename={item['name']}; resized_dimensions={item['dimensions']}."
        for i, item in enumerate(chart_items)
    )
    price_line = current_price.strip() if current_price.strip() else "Not supplied"
    account_line = account_size.strip() if account_size.strip() else "Not supplied"
    return f"""
Analyse the attached XAUUSD chart screenshot(s).

TRADING STYLE: {style}
ANALYSIS FOCUS: {focus}
USER-ENTERED CURRENT PRICE (not independently verified): {price_line}
ACCOUNT SIZE (optional; currency as entered): {account_line}
USER'S MAXIMUM RISK PER TRADE: {risk_pct}%
ADDITIONAL NOTES: {notes.strip() or "None"}

SCREENSHOT METADATA:
{chart_descriptions}

Write the report using these headings:

# XAUUSD Chart Analysis
## 1. What is actually visible
List each image's timeframe and visible evidence. Flag unreadable labels or missing context.

## 2. Market structure and trend
Discuss swing structure, direction, strength and whether structure is changing.

## 3. Key technical areas
Identify visible support/resistance, supply/demand, liquidity areas and trendlines.
Use exact prices only when legible; otherwise describe approximate chart zones without inventing values.

## 4. Short-term outlook
Assess M15/M30/H1 evidence where supplied. Give bullish, bearish and range scenarios,
confirmation conditions and invalidation conditions.

## 5. Swing outlook
Assess H4/D1/W1 evidence where supplied. Give bullish, bearish and range scenarios,
confirmation conditions and invalidation conditions.

## 6. Timeframe alignment
Explain agreement or conflict between timeframes. State which timeframe should guide bias
and which should guide execution for this user's style.

## 7. Conditional trade plans
Provide at most one bullish and one bearish plan. For each include:
- Setup trigger / confirmation
- Entry area (only if readable)
- Stop-loss logic (mandatory)
- Target areas (only if readable)
- What invalidates the setup
- Whether the setup is currently confirmed or merely developing
If exact prices cannot be read, explicitly say "No reliable exact levels from this screenshot."

## 8. Risk and discipline check
Use the stated risk limit as a ceiling, not a target. Explain that position size requires the
broker's XAUUSD contract specifications and tick value. If account size is absent, do not calculate
cash risk. Never invent lot size.

## 9. Final verdict
Choose one: WAIT / bullish setup developing / bearish setup developing / range conditions.
Give the strongest evidence and the next price-action event to watch.

Important: This is scenario analysis, not a prediction guarantee or live quote.
"""

st.title("📊 AI GOLD ANALYST")
st.caption("Screenshot-based XAUUSD technical analysis • Short-term + swing scenarios")

with st.sidebar:
    st.header("Analysis settings")
    style = st.selectbox("Trading style", ["Swing trading", "Day trading", "Scalping", "Mixed"])
    focus = st.multiselect(
        "Analysis focus",
        ["Market structure", "Support & resistance", "Candlestick patterns",
         "Breakouts / retests", "Liquidity sweeps", "Momentum", "Trend reversal"],
        default=["Market structure", "Support & resistance", "Breakouts / retests", "Liquidity sweeps"],
    )
    st.divider()
    st.subheader("Risk context (optional)")
    account_size = st.text_input("Account size", placeholder="e.g. 100 USD or 15,000 KES")
    risk_pct = st.number_input("Maximum risk per trade (%)", min_value=0.1, max_value=2.0, value=1.0, step=0.1)
    st.caption("For learning and planning only. This does not calculate a broker-accurate lot size.")
    st.divider()
    st.caption(f"Model: {DEFAULT_MODEL}")
    st.caption("The app does not execute trades or connect to MT5.")

api_key = get_api_key()
if not api_key:
    st.error("OpenAI API key not found. Add OPENAI_API_KEY to your .env file or Streamlit secrets.")
    st.code('OPENAI_API_KEY = "your_api_key_here"', language="toml")
    st.stop()

st.info(
    "Upload clear screenshots from MT5 or TradingView. For the best result, include separate "
    "D1, H4, H1 and M15 charts. The app reads only what is visible in the images."
)

uploaded_files = st.file_uploader(
    "Upload XAUUSD chart screenshots",
    type=["png", "jpg", "jpeg", "webp"],
    accept_multiple_files=True,
    help=f"Up to {MAX_IMAGES} images; each image should be no larger than {MAX_IMAGE_MB} MB.",
)

chart_items = []
if uploaded_files:
    if len(uploaded_files) > MAX_IMAGES:
        st.warning(f"Please upload no more than {MAX_IMAGES} images.")
    else:
        st.subheader("Label each screenshot")
        for idx, uploaded in enumerate(uploaded_files):
            if uploaded.size > MAX_IMAGE_MB * 1024 * 1024:
                st.error(f"{uploaded.name} is larger than {MAX_IMAGE_MB} MB and will be skipped.")
                continue
            col_img, col_meta = st.columns([1, 1.4])
            try:
                raw_bytes, dimensions = resize_image(uploaded)
                with col_img:
                    st.image(raw_bytes, caption=uploaded.name, use_container_width=True)
                with col_meta:
                    tf = st.selectbox(
                        f"Timeframe — {uploaded.name}",
                        ["Unknown", "M5", "M15", "M30", "H1", "H4", "D1", "W1", "MN"],
                        index=0,
                        key=f"tf_{idx}",
                    )
                    platform = st.selectbox(
                        f"Platform — {uploaded.name}",
                        ["MT5", "TradingView", "Other"],
                        key=f"platform_{idx}",
                    )
                chart_items.append({
                    "name": uploaded.name,
                    "timeframe": tf,
                    "platform": platform,
                    "dimensions": f"{dimensions[0]}x{dimensions[1]}",
                    "bytes": raw_bytes,
                })
            except Exception as exc:
                st.error(f"Could not read {uploaded.name}: {exc}")

st.subheader("Additional market context")
current_price = st.text_input(
    "Current XAUUSD price (optional)",
    placeholder="Enter only if you have checked it on your broker; e.g. 2650.50",
)
notes = st.text_area(
    "What would you like the analyst to pay special attention to?",
    placeholder="Example: D1 looks like support; check whether H4 confirms a reversal.",
    height=90,
)

analyse = st.button("🔍 ANALYSE MY CHARTS", type="primary", use_container_width=True)

if analyse:
    if not chart_items:
        st.warning("Upload at least one valid chart screenshot first.")
    elif len(chart_items) > MAX_IMAGES:
        st.warning(f"Maximum {MAX_IMAGES} screenshots per analysis.")
    else:
        try:
            client = OpenAI(api_key=api_key)
            prompt = build_prompt(
                chart_items, style, ", ".join(focus) or "General technical analysis",
                current_price, notes, account_size, risk_pct
            )
            content = [{"type": "input_text", "text": prompt}]
            for item in chart_items:
                data = base64.b64encode(item["bytes"]).decode("utf-8")
                content.append({
                    "type": "input_image",
                    "image_url": f"data:image/jpeg;base64,{data}",
                    "detail": "high",
                })

            with st.spinner("Reading chart structure and comparing timeframes..."):
                response = client.responses.create(
                    model=DEFAULT_MODEL,
                    instructions=SYSTEM_INSTRUCTIONS,
                    input=[{"role": "user", "content": content}],
                    max_output_tokens=5000,
                )
            report = response.output_text or "The model returned no text. Please try again."
            st.session_state["latest_report"] = report
            st.session_state["latest_time"] = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
            st.session_state["latest_files"] = [x["name"] for x in chart_items]
        except Exception as exc:
            st.error(f"Analysis failed: {exc}")
            st.info("Check your API key, internet connection, model access and API billing/limits.")

if st.session_state.get("latest_report"):
    st.divider()
    st.subheader("Your analysis report")
    st.caption(
        f"Generated: {st.session_state.get('latest_time', '')} • "
        f"Images: {', '.join(st.session_state.get('latest_files', []))}"
    )
    st.markdown(st.session_state["latest_report"])
    report_text = (
        f"AI GOLD ANALYST — XAUUSD\n"
        f"Generated: {st.session_state.get('latest_time', '')}\n\n"
        f"{st.session_state['latest_report']}"
    )
    st.download_button(
        "⬇️ Download analysis report",
        data=report_text.encode("utf-8"),
        file_name="xauusd_analysis_report.md",
        mime="text/markdown",
        use_container_width=True,
    )

with st.expander("How to get better analysis"):
    st.markdown("""
    - Upload screenshots with the symbol and timeframe visible.
    - Include price scale and enough candles to show recent structure.
    - Use separate screenshots for D1, H4, H1 and M15 rather than one crowded image.
    - Keep indicators visible only when you want them analysed.
    - Avoid cropped screenshots that hide price labels, timeframe or recent candles.
    - Re-run analysis when the market changes; an old screenshot is not a live signal.
    """)

st.divider()
st.markdown(
    '<p class="small-note">Educational decision-support only. Markets are risky and AI can misread '
    'screenshots. Verify all levels on your broker platform. No trade execution, live feed, '
    'guaranteed forecasts or personalised financial advice.</p>',
    unsafe_allow_html=True,
)
