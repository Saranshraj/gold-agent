import streamlit as st
import plotly.graph_objects as go
from data_fetcher import get_all_data
from analyst import run_analysis
import csv, os
from datetime import datetime
from dotenv import load_dotenv
load_dotenv()

st.set_page_config(
    page_title="Gold & Silver Advisor",
    page_icon="🥇",
    layout="centered",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
.stApp { background: #0d0d1a; color: #e0e0f0; }
#MainMenu, footer, header, .stDeployButton { visibility: hidden; }

.hero { text-align:center; padding:30px 10px 20px; }
.hero h1 { font-size:2.2em; font-weight:800;
    background:linear-gradient(90deg,#FFD700,#FFA500,#C0C0C0);
    -webkit-background-clip:text; -webkit-text-fill-color:transparent; margin:0; }
.hero p { color:#666; font-size:0.9em; margin:8px 0 0; }

/* Input section */
.input-box { background:#161626; border:1px solid #2a2a40;
    border-radius:16px; padding:24px; margin:20px 0; }
.input-label { color:#888; font-size:0.8em; text-transform:uppercase;
    letter-spacing:1px; margin-bottom:8px; }

/* Verdict */
.verdict-wrap { border-radius:16px; padding:24px; margin:16px 0; text-align:center; }
.verdict-buy   { background:linear-gradient(135deg,#002a14,#003d1f); border:2px solid #00c853; }
.verdict-wait  { background:linear-gradient(135deg,#2a2000,#3d2e00); border:2px solid #ffd600; }
.verdict-avoid { background:linear-gradient(135deg,#2a0000,#3d0000); border:2px solid #ff1744; }
.verdict-big { font-size:2.4em; font-weight:800; letter-spacing:3px; }
.buy-c { color:#00e676; } .wait-c { color:#ffd600; } .avoid-c { color:#ff5252; }
.verdict-sub { color:#aaa; font-size:0.9em; margin-top:8px; }

/* Plan card */
.plan-card { background:#161626; border:1px solid #2a2a40;
    border-radius:14px; padding:22px; margin:12px 0; }
.plan-title { color:#FFD700; font-weight:700; font-size:0.8em;
    text-transform:uppercase; letter-spacing:1.5px; margin-bottom:14px; }

/* Amount row */
.amount-row { display:flex; justify-content:space-between;
    align-items:center; padding:12px 0;
    border-bottom:1px solid #1e1e30; }
.amount-label { color:#888; font-size:0.85em; }
.amount-val { font-size:1.2em; font-weight:700; }
.gold-c { color:#FFD700; } .silver-c { color:#C0C0C0; }
.green-c { color:#00e676; }

/* Allocation bar */
.bar-wrap { background:#1a1a2e; border-radius:8px;
    overflow:hidden; height:32px; display:flex; margin:14px 0; }
.bar-gold { background:linear-gradient(90deg,#FFD700,#FFA500);
    display:flex; align-items:center; justify-content:center;
    font-weight:700; font-size:0.8em; color:#000; }
.bar-silver { background:linear-gradient(90deg,#666,#C0C0C0);
    display:flex; align-items:center; justify-content:center;
    font-weight:700; font-size:0.8em; color:#000; }

/* Scenario pills */
.pill { border-radius:10px; padding:12px 16px; margin:6px 0; }
.pill-bull { background:#0a2015; border-left:3px solid #00c853; }
.pill-base { background:#1a1a08; border-left:3px solid #ffd600; }
.pill-bear { background:#200a0a; border-left:3px solid #ff5252; }
.pill-icon { font-size:1em; margin-right:6px; }
.pill-text { color:#bbb; font-size:0.85em; }

/* Bottom line */
.bottom-line { background:linear-gradient(135deg,#0d1a0d,#0a1a2e);
    border:1px solid rgba(0,200,83,0.2); border-radius:14px;
    padding:20px; margin:16px 0; }
.bottom-title { color:#00e676; font-size:0.8em; text-transform:uppercase;
    letter-spacing:1.5px; margin-bottom:10px; font-weight:700; }
.bottom-text { color:#ddd; font-size:0.95em; line-height:1.7; }

/* Risk */
.risk { background:#160a1a; border-left:3px solid #9c27b0;
    border-radius:0 8px 8px 0; padding:10px 14px;
    color:#bbb; font-size:0.84em; margin:6px 0; }

/* Where to buy */
.buy-tip { background:#0a1020; border-radius:10px;
    padding:12px 16px; margin:6px 0; font-size:0.84em; }

.disclaimer { background:rgba(255,82,82,0.06);
    border:1px solid rgba(255,82,82,0.15); border-radius:10px;
    padding:10px 16px; color:#ff8a80; font-size:0.76em;
    text-align:center; margin-top:16px; }

/* Streamlit overrides */
.stSlider > div > div > div { background:#FFD700 !important; }
.stButton > button {
    background:linear-gradient(135deg,#FFD700,#FFA500) !important;
    color:#0d0d1a !important; font-weight:800 !important;
    border:none !important; border-radius:12px !important;
    padding:14px !important; font-size:1.05em !important; }
div[data-baseweb="select"] > div { background:#161626 !important;
    border-color:#2a2a40 !important; color:#fff !important; }
.stNumberInput input { background:#161626 !important;
    border-color:#2a2a40 !important; color:#fff !important; }
</style>
""", unsafe_allow_html=True)

# ── HERO ─────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
  <h1>🥇 Gold & Silver Advisor</h1>
  <p>Tell me your budget → I'll tell you exactly what to do</p>
</div>
""", unsafe_allow_html=True)

# ── INPUT SECTION ─────────────────────────────────────────────────────────────
st.markdown('<div class="input-box">', unsafe_allow_html=True)

col1, col2 = st.columns(2)
with col1:
    st.markdown('<div class="input-label">💰 Your Investment Budget</div>', unsafe_allow_html=True)
    budget = st.number_input(
        "Budget in ₹",
        min_value=1000,
        max_value=10000000,
        value=50000,
        step=1000,
        label_visibility="collapsed",
        format="%d"
    )
    st.caption(f"= ₹{budget:,}")

with col2:
    st.markdown('<div class="input-label">📅 How Long Can You Stay Invested?</div>', unsafe_allow_html=True)
    horizon = st.selectbox(
        "Horizon",
        ["Less than 6 months", "6 months – 1 year", "1 – 3 years", "3+ years"],
        index=2,
        label_visibility="collapsed"
    )

st.markdown('</div>', unsafe_allow_html=True)

run = st.button("⚡ Get My Personal Plan", type="primary", use_container_width=True)

# Store inputs so they survive reruns
if run:
    st.session_state["last_budget"]  = budget
    st.session_state["last_horizon"] = horizon
    st.session_state["analysis_done"] = False   # reset so it re-runs

if run or st.session_state.get("analysis_done"):
    # ── FETCH DATA (only on fresh run, not on reruns) ─────────────────────
    if run or not st.session_state.get("analysis_done"):
        with st.spinner("📡 Getting live gold & silver prices..."):
            try:
                data = get_all_data()
                st.session_state["cached_data"] = data
            except Exception as e:
                st.error(f"Could not fetch market data: {e}")
                st.stop()
    else:
        data = st.session_state.get("cached_data", {})

    # ── LIVE PRICES STRIP ─────────────────────────────────────────────────
    c1, c2, c3 = st.columns(3)
    c1.metric("🟡 Gold", f"₹{data.get('gold_inr_per_10g','N/A'):,}/10g" if isinstance(data.get('gold_inr_per_10g'), int) else f"₹{data.get('gold_inr_per_10g','N/A')}/10g")
    c2.metric("⚪ Silver", f"₹{data.get('silver_inr_per_kg','N/A'):,}/kg" if isinstance(data.get('silver_inr_per_kg'), int) else f"₹{data.get('silver_inr_per_kg','N/A')}/kg")
    c3.metric("⚖️ G/S Ratio", str(data.get('gold_silver_ratio','N/A')))

    # ── RETURN STATS ──────────────────────────────────────────────────────
    gr = data.get("gold_returns",   {})
    sr = data.get("silver_returns", {})

    if gr and sr:
        st.markdown('<div style="color:#FFD700;font-weight:700;font-size:0.8em;text-transform:uppercase;letter-spacing:1.5px;margin:20px 0 10px;">📊 Past Performance (INR Returns)</div>', unsafe_allow_html=True)

        def ret_badge(val):
            if val == "N/A": return '<span style="color:#666">N/A</span>'
            color = "#00e676" if float(val) >= 0 else "#ff5252"
            arrow = "▲" if float(val) >= 0 else "▼"
            return f'<span style="color:{color};font-weight:700">{arrow} {val}%</span>'

        st.markdown(f"""
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:16px;">
          <div style="background:#161626;border:1px solid #2a2a40;border-radius:12px;padding:16px;">
            <div style="color:#FFD700;font-weight:700;margin-bottom:10px;">🟡 Gold</div>
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;font-size:0.85em;">
              <div style="color:#666">1 Month</div>  <div>{ret_badge(gr.get('1M','N/A'))}</div>
              <div style="color:#666">3 Months</div> <div>{ret_badge(gr.get('3M','N/A'))}</div>
              <div style="color:#666">6 Months</div> <div>{ret_badge(gr.get('6M','N/A'))}</div>
              <div style="color:#666">1 Year</div>   <div>{ret_badge(gr.get('1Y','N/A'))}</div>
            </div>
          </div>
          <div style="background:#161626;border:1px solid #2a2a40;border-radius:12px;padding:16px;">
            <div style="color:#C0C0C0;font-weight:700;margin-bottom:10px;">⚪ Silver</div>
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;font-size:0.85em;">
              <div style="color:#666">1 Month</div>  <div>{ret_badge(sr.get('1M','N/A'))}</div>
              <div style="color:#666">3 Months</div> <div>{ret_badge(sr.get('3M','N/A'))}</div>
              <div style="color:#666">6 Months</div> <div>{ret_badge(sr.get('6M','N/A'))}</div>
              <div style="color:#666">1 Year</div>   <div>{ret_badge(sr.get('1Y','N/A'))}</div>
            </div>
          </div>
        </div>
        """, unsafe_allow_html=True)

    # ── PRICE CHART ───────────────────────────────────────────────────────
    dates     = data.get("gold_dates", [])
    gold_hist = data.get("gold_inr_hist", [])
    silv_hist = data.get("silver_inr_hist", [])

    if dates and gold_hist:
        st.markdown('<div style="color:#FFD700;font-weight:700;font-size:0.8em;text-transform:uppercase;letter-spacing:1.5px;margin:4px 0 10px;">📈 1-Year Price Chart (INR)</div>', unsafe_allow_html=True)

        tab1, tab2 = st.tabs(["🟡 Gold (₹/10g)", "⚪ Silver (₹/kg)"])

        fill_colors = {"#FFD700": "rgba(255,215,0,0.08)", "#C0C0C0": "rgba(192,192,192,0.08)"}

        def make_chart(dates, values, color, label, ylabel):
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=dates, y=values,
                mode="lines",
                line=dict(color=color, width=2),
                fill="tozeroy",
                fillcolor=fill_colors.get(color, "rgba(255,215,0,0.08)"),
                hovertemplate=f"<b>{ylabel}</b>: ₹%{{y:,.0f}}<br>Date: %{{x}}<extra></extra>"
            ))
            fig.update_layout(
                plot_bgcolor="#0d0d1a",
                paper_bgcolor="#0d0d1a",
                font=dict(color="#888", size=11),
                margin=dict(l=10, r=10, t=10, b=10),
                height=260,
                xaxis=dict(showgrid=False, color="#444", tickformat="%b '%y"),
                yaxis=dict(showgrid=True, gridcolor="#1e1e30", color="#888",
                           tickformat="₹,.0f"),
                hovermode="x unified",
            )
            return fig

        with tab1:
            st.plotly_chart(
                make_chart(dates, gold_hist, "#FFD700", "Gold", "Gold ₹/10g"),
                use_container_width=True, config={"displayModeBar": False}
            )
        with tab2:
            st.plotly_chart(
                make_chart(dates, silv_hist, "#C0C0C0", "Silver", "Silver ₹/kg"),
                use_container_width=True, config={"displayModeBar": False}
            )

    st.divider()

    # ── AI ANALYSIS (only on fresh run) ──────────────────────────────────
    if run or not st.session_state.get("analysis_done"):
        with st.spinner("🤖 Building your personal plan..."):
            try:
                budget_used  = st.session_state.get("last_budget", budget)
                horizon_used = st.session_state.get("last_horizon", horizon)
                r = run_analysis(data, budget_used, horizon_used)
                st.session_state["cached_result"]  = r
                st.session_state["analysis_done"]  = True
                st.session_state["analysis_budget"] = budget_used
                st.session_state["analysis_horizon"] = horizon_used
            except Exception as e:
                st.error(f"Analysis failed: {e}")
                st.stop()
    else:
        r            = st.session_state.get("cached_result", {})
        budget       = st.session_state.get("analysis_budget", budget)
        horizon      = st.session_state.get("analysis_horizon", horizon)

    v = r.get("verdict", {})
    plan = r.get("plan", {})
    outlook = r.get("simple_outlook", {})

    # ── VERDICT ───────────────────────────────────────────────────────────
    gv = v.get("gold", "WAIT").upper()
    sv = v.get("silver", "WAIT").upper()
    icons = {"BUY": "✅", "WAIT": "⏳", "AVOID": "🚫"}
    css   = {"BUY": "verdict-buy buy-c", "WAIT": "verdict-wait wait-c", "AVOID": "verdict-avoid avoid-c"}

    col_g, col_s = st.columns(2)
    with col_g:
        gc, gtext = css.get(gv,"verdict-wait wait-c").split()
        st.markdown(f"""<div class="verdict-wrap {gc}">
            <div style="color:#888;font-size:0.75em;text-transform:uppercase;letter-spacing:2px;">GOLD</div>
            <div class="verdict-big {gtext}">{icons.get(gv,'')} {gv}</div>
        </div>""", unsafe_allow_html=True)
    with col_s:
        sc, stext = css.get(sv,"verdict-wait wait-c").split()
        st.markdown(f"""<div class="verdict-wrap {sc}">
            <div style="color:#888;font-size:0.75em;text-transform:uppercase;letter-spacing:2px;">SILVER</div>
            <div class="verdict-big {stext}">{icons.get(sv,'')} {sv}</div>
        </div>""", unsafe_allow_html=True)

    st.markdown(f'<div style="text-align:center;color:#888;font-size:0.88em;margin:-8px 0 16px;">💬 {v.get("summary","")}</div>', unsafe_allow_html=True)

    # ── YOUR PLAN ─────────────────────────────────────────────────────────
    method   = plan.get("method", "SPLIT").upper()
    amt      = r.get("amounts", {})
    lump_g   = amt.get("lumpsum_gold",   0)
    lump_s   = amt.get("lumpsum_silver", 0)
    sip_g    = amt.get("sip_gold",       0)
    sip_s    = amt.get("sip_silver",     0)
    t_lump   = amt.get("total_lumpsum",  0)
    t_sip    = amt.get("monthly_sip",    0)
    months   = amt.get("months",         12)
    verified = amt.get("verify_total",   0)

    st.markdown("---")
    st.markdown(f"### 📋 Your Plan — ₹{budget:,} via **{method}**")
    st.caption(plan.get("method_reason", ""))

    if t_lump > 0:
        st.markdown("**💰 Invest Today (One-time Lumpsum)**")
        cg, cs, ct = st.columns(3)
        cg.metric("🟡 Gold", f"₹{lump_g:,}")
        cs.metric("⚪ Silver", f"₹{lump_s:,}")
        ct.metric("Total Today", f"₹{t_lump:,}")

    if t_sip > 0:
        st.markdown(f"**📅 Then Every Month for {months} months (SIP)**")
        sg, ss, st2 = st.columns(3)
        sg.metric("🟡 Gold SIP", f"₹{sip_g:,}/mo")
        ss.metric("⚪ Silver SIP", f"₹{sip_s:,}/mo")
        st2.metric("Total/month", f"₹{t_sip:,}/mo")

    # Math verification line
    gold_pct   = round(plan.get("gold_allocation_pct", 70))
    silver_pct = 100 - gold_pct
    st.caption(f"Allocation: 🟡 Gold {gold_pct}%  |  ⚪ Silver {silver_pct}%  |  ✅ Total deployed: ₹{verified:,} over {months} months")
    st.progress(gold_pct / 100)

    # ── WHERE TO BUY ──────────────────────────────────────────────────────
    st.markdown("---")
    st.markdown("### 🛒 Where to Buy")
    col_b1, col_b2 = st.columns(2)
    with col_b1:
        st.success(f"🟡 **Gold**\n\n{plan.get('where_to_buy_gold','')}")
    with col_b2:
        st.success(f"⚪ **Silver**\n\n{plan.get('where_to_buy_silver','')}")

    st.info(f"👉 **Do this today:** {plan.get('first_step','')}")

    # ── SCENARIOS ─────────────────────────────────────────────────────────
    st.markdown("---")
    st.markdown("### 📈 3 Possible Outcomes")
    col_bull, col_base, col_bear = st.columns(3)
    with col_bull:
        st.success(f"🐂 **Best Case**\n\n{outlook.get('good_scenario','')}")
    with col_base:
        st.warning(f"📊 **Most Likely**\n\n{outlook.get('normal_scenario','')}")
    with col_bear:
        st.error(f"🐻 **Worst Case**\n\n{outlook.get('bad_scenario','')}")

    # ── BOTTOM LINE ───────────────────────────────────────────────────────
    st.markdown("---")
    st.markdown("### 💬 Bottom Line")
    st.success(r.get("bottom_line", ""))

    # ── RISKS ─────────────────────────────────────────────────────────────
    st.markdown("### ⚠️ Watch Out For")
    for risk in r.get("risks", []):
        st.warning(f"⚠️ {risk}")

    # ── DATA-BACKED REASONING ─────────────────────────────────────────────
    reasoning = r.get("data_reasoning", [])
    if reasoning:
        st.markdown("---")
        st.markdown("### 🔍 Why We Said This — Data Behind the Advice")
        st.caption("Every recommendation above is based on these live data points:")

        signal_icon  = {"BULLISH": "🟢", "BEARISH": "🔴", "NEUTRAL": "🟡"}
        signal_color = {"BULLISH": "#00e676", "BEARISH": "#ff5252", "NEUTRAL": "#ffd600"}

        for item in reasoning:
            sig   = item.get("signal", "NEUTRAL").upper()
            icon  = signal_icon.get(sig, "🟡")
            color = signal_color.get(sig, "#ffd600")
            ind   = item.get("indicator", "")
            val   = item.get("value", "")
            why   = item.get("what_it_means", "")

            col_i, col_v, col_s, col_w = st.columns([2, 1.5, 1, 3.5])
            with col_i:
                st.markdown(f"**{ind}**")
            with col_v:
                st.markdown(f"`{val}`")
            with col_s:
                st.markdown(f'<span style="color:{color};font-weight:700">{icon} {sig}</span>', unsafe_allow_html=True)
            with col_w:
                st.markdown(f"<span style='color:#aaa;font-size:0.88em'>{why}</span>", unsafe_allow_html=True)
            st.divider()

    # ── LEAD CAPTURE ──────────────────────────────────────────────────────
    st.markdown("---")

    st.markdown("""
    <div style="background:linear-gradient(135deg,#0d1a2e,#1a0d2e);border:1px solid rgba(255,215,0,0.2);
    border-radius:16px;padding:28px;text-align:center;margin:8px 0 20px;">
        <div style="font-size:2em;margin-bottom:10px;">💬</div>
        <div style="color:#FFD700;font-weight:800;font-size:1.3em;margin-bottom:8px;">
            Want a Personalised AI Advisor?
        </div>
        <div style="color:#aaa;font-size:0.9em;line-height:1.7;">
            Ask follow-up questions like <em>"Should I buy SGB or Gold ETF?"</em><br>
            or <em>"Gold kitna aur gir sakta hai?"</em> — get instant answers.<br><br>
            <span style="color:#888;font-size:0.85em;">Leave your details below and we'll reach out with early access.</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    if st.session_state.get("lead_submitted"):
        st.success("✅ **Thank you!** We've received your details and will get back to you soon. 🙏")
    else:
        lead_name       = st.text_input("Your Name *", placeholder="Rahul Sharma",       key="lead_name")
        lead_email      = st.text_input("Email ID *",  placeholder="rahul@gmail.com",    key="lead_email")
        lead_profession = st.selectbox("Profession (optional)", key="lead_profession",
            options=["Prefer not to say","Salaried Employee","Business Owner",
                     "Freelancer / Consultant","Student","Retired","Investor / Trader","Other"])

        if st.button("🚀 Get Early Access", use_container_width=True, key="lead_btn"):
            if not lead_name.strip() or not lead_email.strip():
                st.error("Please fill in your Name and Email.")
            elif "@" not in lead_email or "." not in lead_email:
                st.error("Please enter a valid email address.")
            else:
                leads_file  = os.path.join(os.path.dirname(os.path.abspath(__file__)), "leads.csv")
                file_exists = os.path.exists(leads_file)
                try:
                    with open(leads_file, "a", newline="", encoding="utf-8") as f:
                        writer = csv.writer(f)
                        if not file_exists:
                            writer.writerow(["Timestamp", "Name", "Email", "Profession"])
                        writer.writerow([
                            datetime.now().strftime("%Y-%m-%d %H:%M"),
                            lead_name.strip(), lead_email.strip(), lead_profession
                        ])
                    st.session_state["lead_submitted"] = True
                    st.success("✅ **Thank you!** We've received your details and will get back to you soon. 🙏")
                except Exception as e:
                    st.error(f"Could not save details: {e}")

    st.markdown("---")
    st.caption("Not financial advice. Consult a SEBI-registered advisor before investing. This is AI-generated analysis for educational purposes only.")
