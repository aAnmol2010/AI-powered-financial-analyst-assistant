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

gemini_model = None
if GEMINI_API_KEY:
    try:
        genai.configure(api_key=GEMINI_API_KEY)
        gemini_model = genai.GenerativeModel("gemini-2.0-flash")
    except Exception:
        traceback.print_exc()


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
        prompt = INSIGHT_PROMPT_TEMPLATE.format(ticker=ticker, raw_summary=raw_summary)

        if gemini_model:
            try:
                response = gemini_model.generate_content(prompt)
                return response.text.strip()
            except Exception:
                traceback.print_exc()

        # Fallback heuristic when API is unavailable
        heuristic_text = (
            f"Analysis for {ticker}:\n"
            f"Price: {stock_data.get('price')}\n"
            f"P/E Ratio: {stock_data.get('pe_ratio')}\n"
            f"Beta: {stock_data.get('beta')}\n\n"
            f"(Insight generation service unavailable. "
            f"Please verify your GEMINI_API_KEY.)"
        )
        return heuristic_text

    except Exception as e:
        traceback.print_exc()
        return f"Failed to generate insight: {e}"