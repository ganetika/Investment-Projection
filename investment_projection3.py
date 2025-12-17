import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import numpy as np

# --- 1. CONFIGURATION ---
st.set_page_config(page_title="Investment Projector", layout="wide")

# Theme Constants
THEME_GREEN = "#00bd7e"
THEME_DARK = "#1e1e1e"
THEME_TEXT = "#fafafa"

# Scenario Colors
COLOR_HIGH = "#29b6f6"   # Blue
COLOR_BASE = "#fbc02d"   # Yellow
COLOR_LOW = "#ef5350"    # Red

# --- 2. SESSION STATE INITIALIZATION ---
if 'rate_base' not in st.session_state: st.session_state.rate_base = 8.0
if 'rate_low' not in st.session_state: st.session_state.rate_low = 5.0
if 'rate_high' not in st.session_state: st.session_state.rate_high = 12.0
if 'years' not in st.session_state: st.session_state.years = 20
if 'num_years' not in st.session_state: st.session_state.num_years = 20

# --- 3. ADVANCED CSS STYLING ---
st.markdown(f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;900&display=swap');
    
    html, body, [class*="css"] {{
        font-family: 'Inter', sans-serif;
    }}

    /* --- SNAPSHOT / PRINT BUTTON --- */
    .print-button-container {{
        text-align: right;
        margin-bottom: 10px;
    }}
    .print-button {{
        background-color: {THEME_DARK};
        color: #e0e0e0;
        border: 1px solid #444;
        padding: 8px 16px;
        border-radius: 5px;
        cursor: pointer;
        font-family: 'Inter', sans-serif;
        font-weight: 600;
        font-size: 0.8rem;
        transition: all 0.2s ease;
    }}
    .print-button:hover {{
        border-color: {THEME_GREEN};
        color: {THEME_GREEN};
    }}
    /* Hide sidebar and button when printing/saving PDF */
    @media print {{
        .print-button-container, [data-testid="stSidebar"] {{
            display: none !important;
        }}
        [data-testid="stAppViewContainer"] {{
            padding: 0 !important;
        }}
    }}
    
    /* --- HEADER & CONNECTOR --- */
    .header-container {{
        text-align: center;
        margin-top: 1.5rem;
        margin-bottom: 0.5rem;
    }}
    
    .projected-title {{
        font-size: 1.5rem;
        font-weight: 900;
        color: #1e1e1e;
        letter-spacing: 1px;
        text-transform: uppercase;
        display: inline-block;
        background-color: #ffffff;
        padding: 12px 40px;
        border-radius: 50px;
        position: relative;
        z-index: 2;
        box-shadow: 0 4px 20px rgba(0,0,0,0.2);
    }}
    
    .bracket-container {{
        display: flex;
        justify-content: center;
        margin-bottom: 1.5rem;
        position: relative;
        height: 25px;
    }}
    
    .bracket-line {{
        width: 66%;
        border-top: 3px solid rgba(255, 255, 255, 0.6);
        border-left: 3px solid rgba(255, 255, 255, 0.6);
        border-right: 3px solid rgba(255, 255, 255, 0.6);
        height: 100%;
        margin-top: 0px; 
        border-top-left-radius: 15px;
        border-top-right-radius: 15px;
    }}

    /* --- HERO SCENARIO BOXES --- */
    .scenario-container {{
        display: flex;
        gap: 1.5rem;
        margin-bottom: 3rem;
    }}
    
    .scenario-box {{
        flex: 1;
        background-color: {THEME_DARK};
        padding: 1.5rem 1rem;
        text-align: center;
        border-radius: 8px;
        position: relative;
        box-shadow: 0 4px 15px rgba(0,0,0,0.3); 
        overflow: hidden;
    }}
    
    .scenario-box::before {{
        content: ""; position: absolute; top: 0; left: 0; right: 0; height: 5px;
    }}
    .scenario-box.low::before {{ background-color: {COLOR_LOW}; }}
    .scenario-box.base::before {{ background-color: {COLOR_BASE}; }}
    .scenario-box.high::before {{ background-color: {COLOR_HIGH}; }}
    
    .scenario-label {{
        font-size: 0.8rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 1.5px;
        margin-bottom: 0.8rem;
        opacity: 0.9;
    }}
    
    .scenario-value {{
        font-size: 2.2rem;
        font-weight: 700;
        color: #fff;
    }}
    
    .scenario-box.low .scenario-label {{ color: {COLOR_LOW}; }}
    .scenario-box.base .scenario-label {{ color: {COLOR_BASE}; }}
    .scenario-box.high .scenario-label {{ color: {COLOR_HIGH}; }}

    /* Single Mode Hero */
    .single-hero-container {{
        text-align: center;
        margin-bottom: 3rem;
        padding: 2rem;
        background-color: {THEME_DARK};
        border-radius: 15px;
        border: 1px solid #333;
    }}
    .single-hero-value {{
        font-size: 4.5rem;
        font-weight: 700;
        color: {THEME_TEXT};
        text-shadow: 0 0 25px rgba(0, 189, 126, 0.2);
        line-height: 1.1;
    }}

    /* --- METRIC CARDS (UNIFORM HEIGHT) --- */
    .metric-card {{
        background-color: {THEME_DARK};
        border: 1px solid #333; 
        border-radius: 12px;
        padding: 1.5rem;
        text-align: center;
        box-shadow: 0 2px 4px rgba(0,0,0,0.2);
        
        /* Force Equal Height Logic */
        height: 100%;
        min-height: 170px; /* <--- Forces shorter cards to match the tall one */
        display: flex;
        flex-direction: column;
        justify-content: center; /* Vertically center content */
        align-items: center;
    }}
    
    .metric-card.highlight {{
        border: 1px solid {THEME_GREEN};
        background-color: rgba(0, 189, 126, 0.03);
    }}
    
    .card-label {{
        font-size: 0.8rem;
        color: #999;
        font-weight: 600;
        text-transform: uppercase;
        margin-bottom: 0.8rem;
        letter-spacing: 0.5px;
    }}
    
    .card-value {{
        font-size: 1.8rem;
        font-weight: 700;
        color: #e0e0e0;
    }}
    .card-value.blue {{ color: #3498db; }}
    
    /* --- INTEREST SCENARIO LAYOUT --- */
    .interest-flex-container {{
        display: flex;
        flex-direction: row;
        justify-content: space-between;
        align-items: center;
        width: 100%;
        padding-top: 10px;
    }}
    
    .interest-item {{
        flex: 1;
        display: flex;
        flex-direction: column;
        align-items: center;
        padding: 0 5px;
    }}

    .interest-item:not(:last-child) {{
        border-right: 1px solid #444; 
    }}
    
    .interest-val {{
        font-size: 1.3rem;
        font-weight: 700;
        color: {THEME_GREEN};
        line-height: 1.2;
        white-space: nowrap;
    }}
    
    .interest-tag {{
        font-size: 0.7rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-top: 6px;
    }}
    
    .tag-low {{ color: {COLOR_LOW}; }}
    .tag-base {{ color: {COLOR_BASE}; }}
    .tag-high {{ color: {COLOR_HIGH}; }}

    .salary-badge {{
        background-color: rgba(0, 189, 126, 0.1);
        color: {THEME_GREEN};
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 600;
        border: 1px solid rgba(0, 189, 126, 0.3);
    }}
    
    /* Input Overrides */
    input:focus {{ border-color: {THEME_GREEN} !important; box-shadow: 0 0 0 1px {THEME_GREEN} !important; }}
    div[data-baseweb="slider"] div[class*="css-"] {{ background-color: {THEME_GREEN} !important; }}
    div[role="slider"] {{ background-color: {THEME_GREEN} !important; box-shadow: 0 0 10px rgba(0,189,126,0.5); }}
    
</style>
""", unsafe_allow_html=True)

# --- 4. HELPER FUNCTIONS ---
currency_options = {"USD": "$", "IDR": "Rp ", "EUR": "€", "GBP": "£"}

def fmt_money(amount, symbol):
    return f"{symbol}{amount:,.0f}"

def fmt_large(x, symbol):
    if x >= 1_000_000_000: return f"{symbol}{x/1_000_000_000:.2f}B"
    if x >= 1_000_000: return f"{symbol}{x/1_000_000:.1f}M"
    if x >= 1_000: return f"{symbol}{x/1_000:.0f}k"
    return f"{symbol}{x:,.0f}"

def human_format(num):
    magnitude = 0
    while abs(num) >= 1000 and magnitude < 4:
        magnitude += 1
        num /= 1000.0
    suffix = ['', 'K', 'M', 'B', 'T'][magnitude]
    return f"{num:.2f}{suffix}"

# --- 5. SIDEBAR INPUTS ---
st.sidebar.title("Configuration")
curr_code = st.sidebar.selectbox("Currency", list(currency_options.keys()), index=1)
curr_sym = currency_options[curr_code]

st.sidebar.markdown("### Contributions")
initial = st.sidebar.number_input(f"Initial Investment ({curr_code})", value=1_000_000_000, step=10_000_000, format="%d", key='init_inv')
st.sidebar.caption(f"Entered: {human_format(initial)} {curr_code}")

monthly = st.sidebar.number_input(f"Monthly Add ({curr_code})", value=10_000_000, step=1_000_000, format="%d", key='mon_add')
st.sidebar.caption(f"Entered: {human_format(monthly)} {curr_code}")

st.sidebar.markdown("### Projections")
def update_years_slider(): st.session_state.years = st.session_state.num_years
def update_years_num(): st.session_state.num_years = st.session_state.years

c1, c2 = st.sidebar.columns([1, 2])
with c1: st.number_input("Years", 1, 50, key='num_years', on_change=update_years_slider)
with c2: st.slider("Years", 1, 50, key='years', on_change=update_years_num, label_visibility="collapsed")

st.sidebar.markdown("---")

# --- SCENARIO LOGIC ---
use_scenarios = st.sidebar.checkbox("Compare Scenarios", value=True)

if use_scenarios:
    st.sidebar.subheader("Scenario Rates (%)")
    col_low, col_base, col_high = st.sidebar.columns(3)
    with col_low: st.number_input("Low", step=0.5, key='rate_low')
    with col_base: st.number_input("Base", step=0.5, key='rate_base')
    with col_high: st.number_input("High", step=0.5, key='rate_high')
else:
    st.sidebar.number_input("Annual Rate (%)", step=0.5, key='rate_base')

rate_base = st.session_state.rate_base
rate_low = st.session_state.rate_low if use_scenarios else rate_base
rate_high = st.session_state.rate_high if use_scenarios else rate_base

# --- 6. CALCULATIONS ---
def run_projection(inv_initial, inv_monthly, years, rate_annual):
    months = years * 12
    monthly_rate = (rate_annual / 100) / 12
    data = []
    curr_bal = inv_initial
    total_inv = inv_initial
    
    data.append({"Year": 0, "Principal": inv_initial, "Interest": 0, "Total": inv_initial})
    
    for m in range(1, months + 1):
        interest = curr_bal * monthly_rate
        curr_bal += interest + inv_monthly
        total_inv += inv_monthly
        if m % 12 == 0:
            data.append({
                "Year": int(m/12), 
                "Principal": total_inv, 
                "Interest": curr_bal - total_inv, 
                "Total": curr_bal
            })
    return pd.DataFrame(data)

df_base = run_projection(initial, monthly, st.session_state.years, rate_base)
final_base = df_base.iloc[-1]
passive_income_base = final_base['Interest'] / (st.session_state.years * 12)

if use_scenarios:
    df_low = run_projection(initial, monthly, st.session_state.years, rate_low)
    df_high = run_projection(initial, monthly, st.session_state.years, rate_high)
    final_low = df_low.iloc[-1]
    final_high = df_high.iloc[-1]

# --- 7. DISPLAY: PRINT BUTTON & HERO ---

# Print Button
st.markdown("""
<div class="print-button-container">
    <button class="print-button" onclick="window.print()">🖨️ Save Dashboard</button>
</div>
""", unsafe_allow_html=True)

if use_scenarios:
    st.markdown("""
<div class="header-container">
<div class="projected-title">Projected Final Value</div>
</div>
<div class="bracket-container">
<div class="bracket-line"></div>
</div>
""", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(f"""
<div class="scenario-box low">
<div class="scenario-label">Low Scenario</div>
<div class="scenario-value" style="color:{COLOR_LOW}">{fmt_large(final_low['Total'], curr_sym)}</div>
</div>
""", unsafe_allow_html=True)
        
    with col2:
        st.markdown(f"""
<div class="scenario-box base">
<div class="scenario-label">Base Scenario</div>
<div class="scenario-value" style="color:{COLOR_BASE}">{fmt_large(final_base['Total'], curr_sym)}</div>
</div>
""", unsafe_allow_html=True)
        
    with col3:
        st.markdown(f"""
<div class="scenario-box high">
<div class="scenario-label">High Scenario</div>
<div class="scenario-value" style="color:{COLOR_HIGH}">{fmt_large(final_high['Total'], curr_sym)}</div>
</div>
""", unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)

else:
    st.markdown(f"""
<div class="single-hero-container">
<div class="card-label" style="font-size:1rem;">Projected Portfolio Value</div>
<div class="single-hero-value">{fmt_money(final_base['Total'], curr_sym)}</div>
</div>
""", unsafe_allow_html=True)


# --- 8. DISPLAY: METRIC CARDS ---
col1, col2, col3 = st.columns(3)

with col1:
    st.markdown(f"""
<div class="metric-card">
<div class="card-label">Monthly Add</div>
<div class="card-value blue">{fmt_money(monthly, curr_sym)}</div>
</div>
""", unsafe_allow_html=True)

with col2:
    st.markdown(f"""
<div class="metric-card">
<div class="card-label">Principal Invested</div>
<div class="card-value">{fmt_money(final_base['Principal'], curr_sym)}</div>
</div>
""", unsafe_allow_html=True)

with col3:
    if use_scenarios:
        interest_content = f"""
<div class="interest-flex-container">
    <div class="interest-item">
        <div class="interest-val">+{fmt_large(final_low['Interest'], curr_sym)}</div>
        <div class="interest-tag tag-low">Low</div>
    </div>
    <div class="interest-item">
        <div class="interest-val">+{fmt_large(final_base['Interest'], curr_sym)}</div>
        <div class="interest-tag tag-base">Base</div>
    </div>
    <div class="interest-item">
        <div class="interest-val">+{fmt_large(final_high['Interest'], curr_sym)}</div>
        <div class="interest-tag tag-high">High</div>
    </div>
</div>
"""
    else:
        interest_content = f"""
<div class="interest-row">
<div class="card-value neon">+{fmt_money(final_base['Interest'], curr_sym)}</div>
<div class="salary-badge">
~{fmt_large(passive_income_base, curr_sym)} / mo
</div>
</div>
"""

    st.markdown(f"""
<div class="metric-card highlight">
<div class="card-label">Total Interest</div>
{interest_content}
</div>
""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)


# --- 9. DISPLAY: CHART ---
fig = go.Figure()

fig.add_trace(go.Bar(
    x=df_base['Year'], y=df_base['Principal'], 
    name='Principal', marker_color='#2c3e50', hoverinfo='none'
))

fig.add_trace(go.Bar(
    x=df_base['Year'], y=df_base['Interest'], 
    name='Interest (Base)', marker_color=THEME_GREEN,
    hovertemplate=f'<b>Base</b><br>{curr_sym}%{{y:,.0f}}<extra></extra>'
))

if use_scenarios:
    fig.add_trace(go.Scatter(
        x=df_low['Year'], y=df_low['Total'], 
        mode='lines', name=f'Low ({rate_low}%)',
        line=dict(color=COLOR_LOW, width=3, dash='dot'),
        hovertemplate=f'<b>Low</b><br>{curr_sym}%{{y:,.0f}}<extra></extra>'
    ))
    
    fig.add_trace(go.Scatter(
        x=df_high['Year'], y=df_high['Total'], 
        mode='lines', name=f'High ({rate_high}%)',
        line=dict(color=COLOR_HIGH, width=3),
        hovertemplate=f'<b>High</b><br>{curr_sym}%{{y:,.0f}}<extra></extra>'
    ))
    
    fig.add_trace(go.Scatter(
        x=[df_low['Year'].iloc[-1]], y=[df_low['Total'].iloc[-1]],
        text=[f"{fmt_large(final_low['Total'], curr_sym)}"],
        mode="text", textposition="middle right",
        textfont=dict(color=COLOR_LOW, size=12, family="Inter"),
        showlegend=False, hoverinfo='skip'
    ))
    
    fig.add_trace(go.Scatter(
        x=[df_high['Year'].iloc[-1]], y=[df_high['Total'].iloc[-1]],
        text=[f"{fmt_large(final_high['Total'], curr_sym)}"],
        mode="text", textposition="middle right",
        textfont=dict(color=COLOR_HIGH, size=12, family="Inter"),
        showlegend=False, hoverinfo='skip'
    ))
    
    fig.add_trace(go.Scatter(
        x=[df_base['Year'].iloc[-1]], y=[df_base['Total'].iloc[-1]],
        text=[f"{fmt_large(final_base['Total'], curr_sym)}"],
        mode="text", textposition="middle right",
        textfont=dict(color=THEME_GREEN, size=12, family="Inter"),
        showlegend=False, hoverinfo='skip'
    ))

else:
    fig.add_trace(go.Scatter(
        x=[df_base['Year'].iloc[-1]], y=[df_base['Total'].iloc[-1]],
        text=[f"{fmt_large(final_base['Total'], curr_sym)}"],
        mode="text", textposition="top center",
        textfont=dict(color=THEME_TEXT, size=14, family="Inter"),
        showlegend=False, hoverinfo='skip'
    ))

max_val = df_high['Total'].max() if use_scenarios else df_base['Total'].max()
tick_step = max_val / 5
custom_ticks = np.arange(0, max_val + tick_step, tick_step)
custom_labels = [fmt_large(x, curr_sym) for x in custom_ticks]
right_margin = 60 if use_scenarios else 20

fig.update_layout(
    barmode='stack',
    font=dict(family="Inter", size=12, color="#a0a0a0"),
    margin=dict(l=20, r=right_margin, t=40, b=20),
    height=550,
    bargap=0.2,
    paper_bgcolor='rgba(0,0,0,0)',
    plot_bgcolor='rgba(0,0,0,0)',
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, bgcolor="rgba(0,0,0,0)"),
    xaxis=dict(title="", showgrid=False, showline=False, tickmode='linear', dtick=1),
    yaxis=dict(
        title="", tickmode='array', tickvals=custom_ticks, ticktext=custom_labels,
        showgrid=True, gridcolor='#333333', gridwidth=1, griddash='dot',
        zeroline=False, showline=False
    ),
    hoverlabel=dict(bgcolor="rgba(30, 30, 30, 0.9)", bordercolor="#333"),
    hovermode="x unified"
)

st.plotly_chart(fig, use_container_width=True)