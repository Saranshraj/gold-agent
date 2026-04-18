import anthropic
import os
import json
import re
from dotenv import load_dotenv

load_dotenv()

HORIZON_MONTHS = {
    "Less than 6 months": 4,
    "6 months – 1 year": 9,
    "1 – 3 years": 24,
    "3+ years": 36,
}


def calculate_amounts(budget, gold_pct, lumpsum_pct, months):
    """
    Python does ALL the math. Claude only gives percentages.
    budget = total_lumpsum + (monthly_sip × months)  ← guaranteed
    """
    total_lumpsum  = round(budget * lumpsum_pct / 100 / 500) * 500   # round to ₹500
    total_sip_pool = budget - total_lumpsum                            # remaining goes into SIP
    monthly_sip    = round(total_sip_pool / months / 100) * 100 if months > 0 else 0

    # Recalculate lumpsum to absorb any rounding remainder
    actual_sip_total = monthly_sip * months
    total_lumpsum    = budget - actual_sip_total

    lump_gold   = round(total_lumpsum * gold_pct / 100 / 500) * 500
    lump_silver = total_lumpsum - lump_gold

    sip_gold    = round(monthly_sip * gold_pct / 100 / 100) * 100
    sip_silver  = monthly_sip - sip_gold

    return {
        "lumpsum_gold":   max(0, lump_gold),
        "lumpsum_silver": max(0, lump_silver),
        "sip_gold":       max(0, sip_gold),
        "sip_silver":     max(0, sip_silver),
        "total_lumpsum":  max(0, total_lumpsum),
        "monthly_sip":    monthly_sip,
        "months":         months,
        "verify_total":   total_lumpsum + monthly_sip * months,  # should equal budget
    }


def build_prompt(data, budget, horizon):
    news_text = "\n".join(f"- {h}" for h in data.get("news_headlines", []))
    months    = HORIZON_MONTHS.get(horizon, 12)

    return f"""You are a friendly Indian investment advisor. Talk like a knowledgeable friend.

USER'S SITUATION:
- Budget: ₹{budget:,} | Horizon: {horizon} ({months} months)

LIVE DATA:
- Gold: ₹{data.get('gold_inr_per_10g','N/A')}/10g | Silver: ₹{data.get('silver_inr_per_kg','N/A')}/kg
- Gold/Silver Ratio: {data.get('gold_silver_ratio','N/A')} (>80 = silver cheap)
- CPI Inflation: {data.get('cpi_inflation','N/A')}% | 10Y Yield: {data.get('treasury_10y_yield','N/A')}%
- USD Index: {data.get('usd_index','N/A')} | VIX Fear: {data.get('vix','N/A')}
- News: {news_text}

RULES FOR METHOD CHOICE:
- Horizon < 6 months → prefer LUMPSUM (not enough time for SIP to compound)
- Horizon 6m–1yr → SPLIT (some lumpsum + some SIP)
- Horizon 1–3 years → SPLIT or SIP
- Horizon 3+ years → SIP (best for averaging)
- Budget < ₹5,000 → avoid SGB, use Gold ETF only

Return ONLY valid JSON. No text outside JSON.
Do NOT calculate any rupee amounts — only return percentages.

{{
  "verdict": {{
    "gold": "BUY or WAIT or AVOID",
    "silver": "BUY or WAIT or AVOID",
    "summary": "1 sentence — market situation for Indian investor right now"
  }},
  "plan": {{
    "method": "SIP or LUMPSUM or SPLIT",
    "method_reason": "1 crisp line why this method suits budget ₹{budget:,} and {horizon} horizon",
    "gold_allocation_pct": <integer 0-100, what % of total money should go to gold vs silver>,
    "lumpsum_pct_of_budget": <integer 0-100: if LUMPSUM=100, if SIP=0, if SPLIT=40 to 60>,
    "where_to_buy_gold": "specific platform and instrument e.g. SGB via RBI on Groww if budget > ₹5000",
    "where_to_buy_silver": "specific platform e.g. Silver ETF (Mirae/ICICI) on Zerodha or Groww",
    "first_step": "1 sentence — exactly what to open/click/do today"
  }},
  "simple_outlook": {{
    "good_scenario": "What happens to their money in best case — mention approx return %",
    "normal_scenario": "Most likely outcome — mention approx return %",
    "bad_scenario": "Worst case — be honest about downside risk %"
  }},
  "risks": [
    "Risk 1 — plain Hinglish, 1 line",
    "Risk 2 — plain language, 1 line"
  ],
  "bottom_line": "2-3 sentences. Direct. What to do with ₹{budget:,} over {horizon}.",
  "data_reasoning": [
    {{"indicator": "Gold Price (INR)", "value": "₹{data.get('gold_inr_per_10g','N/A')}/10g", "signal": "BULLISH or BEARISH or NEUTRAL", "what_it_means": "1 plain line"}},
    {{"indicator": "Silver Price (INR)", "value": "₹{data.get('silver_inr_per_kg','N/A')}/kg", "signal": "BULLISH or BEARISH or NEUTRAL", "what_it_means": "1 plain line"}},
    {{"indicator": "Gold/Silver Ratio", "value": "{data.get('gold_silver_ratio','N/A')}", "signal": "BULLISH or BEARISH or NEUTRAL", "what_it_means": "Is silver cheap or expensive vs gold"}},
    {{"indicator": "US Inflation (CPI)", "value": "{data.get('cpi_inflation','N/A')}%", "signal": "BULLISH or BEARISH or NEUTRAL", "what_it_means": "How inflation affects gold/silver demand"}},
    {{"indicator": "10Y Bond Yield", "value": "{data.get('treasury_10y_yield','N/A')}%", "signal": "BULLISH or BEARISH or NEUTRAL", "what_it_means": "High yield = bonds attractive = gold loses appeal"}},
    {{"indicator": "USD Strength (DXY)", "value": "{data.get('usd_index','N/A')}", "signal": "BULLISH or BEARISH or NEUTRAL", "what_it_means": "Strong dollar = gold prices fall globally"}},
    {{"indicator": "VIX Fear Index", "value": "{data.get('vix','N/A')}", "signal": "BULLISH or BEARISH or NEUTRAL", "what_it_means": "High VIX = fear = people rush to gold"}}
  ]
}}"""


def run_analysis(data, budget, horizon):
    client  = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
    months  = HORIZON_MONTHS.get(horizon, 12)

    response = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=2500,
        messages=[{"role": "user", "content": build_prompt(data, budget, horizon)}],
    )
    raw   = response.content[0].text.strip()
    match = re.search(r'\{[\s\S]*\}', raw)
    r     = json.loads(match.group() if match else raw)

    # ── Python does ALL the math ──────────────────────────────────────────
    gold_pct    = int(r.get("plan", {}).get("gold_allocation_pct", 70))
    lump_pct    = int(r.get("plan", {}).get("lumpsum_pct_of_budget", 50))
    method      = r.get("plan", {}).get("method", "SPLIT").upper()

    # Override lump_pct based on method to be safe
    if method == "LUMPSUM": lump_pct = 100
    if method == "SIP":     lump_pct = 0

    amounts = calculate_amounts(budget, gold_pct, lump_pct, months)
    r["amounts"] = amounts
    return r
