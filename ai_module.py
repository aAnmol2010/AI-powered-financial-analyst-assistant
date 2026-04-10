import os
import traceback
from typing import Dict
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

INSIGHT_PROMPT_TEMPLATE = """
You are a helpful financial analyst. Given the ticker {ticker} and the following data,
produce a concise investment analysis (3-6 short paragraphs) covering:
- recent price action summary
- key fundamental metrics (PE, beta)
- risk considerations
- investment thesis and recommended time horizon

Raw data:
{raw_summary}
"""


def dsp_financial_insight(ticker: str, stock_data: Dict) -> str:
    try:
        raw_data = {
            "company": stock_data.get("company"),
            "sector": stock_data.get("sector"),
            "price": stock_data.get("price"),
            "change_pct": stock_data.get("change_pct"),
            "pe_ratio": stock_data.get("pe_ratio"),
            "beta": stock_data.get("beta"),
        }

        raw_summary = "\n".join([f"{k}: {v}" for k, v in raw_data.items()])
        prompt = INSIGHT_PROMPT_TEMPLATE.format(
            ticker=ticker,
            raw_summary=raw_summary
        )

        # 🔥 Gemini call (may fail due to quota)
        from google import genai
        client = genai.Client(api_key=GEMINI_API_KEY)

        response = client.models.generate_content(
            model="gemini-1.5-flash",
            contents=prompt
        )

        return response.text

    except Exception as e:
        print("Gemini Error:", e)

        # ✅ FALLBACK LOGIC
        price = stock_data.get("price")
        change = stock_data.get("change_pct")
        pe = stock_data.get("pe_ratio")
        beta = stock_data.get("beta")
        sector = stock_data.get("sector")

        trend = "stable"
        if isinstance(change, (int, float)):
            if change > 1:
                trend = "upward momentum"
            elif change < -1:
                trend = "downward pressure"

        risk = "moderate"
        if isinstance(beta, (int, float)):
            if beta > 1.2:
                risk = "high volatility"
            elif beta < 0.8:
                risk = "low volatility"

        valuation = "fairly valued"
        if isinstance(pe, (int, float)):
            if pe > 30:
                valuation = "possibly overvalued"
            elif pe < 15:
                valuation = "possibly undervalued"

        return (
            f"Analysis for {ticker}:\n\n"
            f"The stock is currently trading at {price} with a daily change of {change}%, "
            f"indicating {trend}. It belongs to the {sector} sector.\n\n"
            f"From a fundamentals perspective, the P/E ratio of {pe} suggests the stock is {valuation}. "
            f"The beta value of {beta} indicates {risk}.\n\n"
            f"Overall, this stock may be suitable for a {'long-term' if valuation != 'overvalued' else 'short-term'} "
            f"investment horizon depending on market conditions.\n\n"
            f"(AI insight unavailable — using heuristic analysis)"
        )