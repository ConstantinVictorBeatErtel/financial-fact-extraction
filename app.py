import streamlit as st
import json, string, random, time as _time
from datetime import datetime
import pandas as pd
from companies_data import COMPANIES_DATA

st.set_page_config(page_title="DataAnnotation · Financial Fact Extraction", page_icon="📊", layout="wide")

# ─── CSS ──────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html,body,.stApp{font-family:'Inter',sans-serif}
.block-container{padding-top:1rem}
header[data-testid="stHeader"]{display:none}
.step-bar{display:flex;gap:0.5rem;margin-bottom:1.4rem}
.step-pill{flex:1;text-align:center;padding:0.85rem 0.4rem;border-radius:12px;font-size:0.82rem;font-weight:600;background:#1e1e2f;color:#8888aa;border:1px solid #2d2d44;letter-spacing:0.01em;white-space:nowrap;transition:all .2s ease}
.step-pill.active{background:linear-gradient(135deg,#5b5fc7,#7c6fe0);color:#fff;border-color:#7c6fe0;box-shadow:0 0 18px rgba(91,95,199,.35)}
.step-pill.done{background:#252547;color:#7c6fe0;border-color:#5b5fc7}
/* SEC Filing Viewer — realistic PDF look */
.sec-filing{background:#fff;border:1px solid #ccc;border-radius:4px;padding:2rem 2.5rem;font-family:'Times New Roman',Times,serif;font-size:0.92rem;color:#111;max-height:1200px;overflow-y:auto;line-height:1.5;box-shadow:0 2px 8px rgba(0,0,0,.08)}
.sec-filing .sec-header{text-align:center;margin-bottom:1.2rem;padding-bottom:0.8rem;border-bottom:2px solid #111}
.sec-filing .sec-header .sec-agency{font-size:0.9rem;font-weight:700;text-transform:uppercase;letter-spacing:0.03em;margin-bottom:2px}
.sec-filing .sec-header .sec-location{font-size:0.82rem;color:#444}
.sec-filing .sec-header .sec-form{font-size:1.1rem;font-weight:700;margin-top:6px}
.sec-filing .sec-company{text-align:center;font-size:1.15rem;font-weight:700;margin:1rem 0 0.4rem 0}
.sec-filing .sec-subtitle{text-align:center;font-size:0.82rem;color:#555;margin-bottom:1rem}
.sec-filing .sec-section-title{font-weight:700;font-size:0.95rem;text-align:center;text-transform:uppercase;border-top:2px solid #111;border-bottom:2px solid #111;padding:6px 0;margin:1.2rem 0 0.6rem 0}
.sec-filing .sec-period{text-align:center;font-size:0.82rem;color:#555;font-style:italic;margin-bottom:0.8rem}
.sec-table{width:100%;border-collapse:collapse;font-size:0.88rem}
.sec-table th{text-align:right;font-weight:700;font-size:0.78rem;padding:4px 8px;border-bottom:2px solid #111;color:#333}
.sec-table th:first-child{text-align:left}
.sec-table td{padding:3px 8px;border-bottom:1px solid #ddd}
.sec-table td:first-child{text-align:left;color:#111}
.sec-table td:nth-child(n+2){text-align:right;font-weight:400;color:#111}
.sec-table tr.sec-subtotal td{border-top:1px solid #888;font-weight:700}
.sec-table tr.sec-total td{border-top:2px solid #111;border-bottom:3px double #111;font-weight:700}
.sec-table tr.sec-indent td:first-child{padding-left:24px}
.sec-table tr.sec-section td:first-child{font-weight:700;font-style:italic;padding-top:10px}
.sec-filing .sec-link{text-align:center;margin-top:1rem;padding-top:0.6rem;border-top:1px solid #ccc}
.sec-filing .sec-link a{color:#1a5276;font-size:0.85rem;text-decoration:underline}
.filing-header{background:linear-gradient(135deg,#0a1628,#0f1f3a);border:2px solid #1a3a5a;border-radius:12px;padding:1.2rem;margin-bottom:1rem}
.filing-header .fh-company{color:#fff;font-size:1.15rem;font-weight:700}
.filing-header .fh-meta{color:#6a8ab0;font-size:0.82rem;margin-top:4px}
.filing-header .fh-badge{display:inline-block;background:#1a3a5a;color:#5b8def;padding:3px 10px;border-radius:6px;font-weight:600;font-size:0.78rem;margin-right:6px}
/* Sidebar readability */
section[data-testid="stSidebar"]{background:#0e0e1a}
section[data-testid="stSidebar"] .stMarkdown h1{font-size:1.25rem}
section[data-testid="stSidebar"] .stMarkdown p{color:#e0e0f0 !important}
section[data-testid="stSidebar"] .stMarkdown strong{color:#fff !important}
section[data-testid="stSidebar"] .stCaption p{color:#b0b0cc !important}
section[data-testid="stSidebar"] label{color:#c0c0d8 !important}
section[data-testid="stSidebar"] .stTextInput label{color:#b0b0cc !important}
.earnings-box{background:linear-gradient(135deg,#1c1c3a,#2e2e5a);border:1px solid #5b5fc7;border-radius:12px;padding:0.9rem;text-align:center;margin-top:0.5rem}
.earnings-box .label{color:#b0b0cc;font-size:0.78rem;letter-spacing:0.08em;text-transform:uppercase}
.earnings-box .amount{color:#7c6fe0;font-size:1.8rem;font-weight:800}
.cat-badge{display:inline-block;padding:6px 16px;border-radius:8px;font-weight:700;font-size:0.95rem;margin:4px 0 8px 0}
.cat-badge.cat-a{background:#1a3a2a;color:#4ade80;border:1px solid #4ade80}
.cat-badge.cat-b{background:#3a2a1a;color:#f0c060;border:1px solid #f0c060}
.cat-badge.cat-c{background:#2a1a3a;color:#c084fc;border:1px solid #c084fc}
.json-preview{background:#0d0d1a;border:1px solid #2d2d44;border-radius:12px;padding:1rem;font-family:'Courier New',monospace;font-size:0.82rem;color:#c0c0d8;max-height:400px;overflow-y:auto;white-space:pre-wrap}
.da-brand{display:flex;align-items:center;gap:0.5rem;margin-bottom:0.3rem}
.da-brand .da-logo{font-weight:800;font-size:1.3rem;color:#fff;letter-spacing:-0.02em}
.da-brand .da-sub{font-size:0.72rem;color:#b0b0cc;text-transform:uppercase;letter-spacing:0.08em}
.evidence-item{background:#1a1a2e;border:1px solid #2d2d44;border-radius:10px;padding:0.8rem 1rem;margin-bottom:0.6rem;font-size:0.85rem;color:#d0d0e0}
.evidence-item .ev-source{color:#7c9ff0;font-weight:600;font-size:0.8rem;margin-bottom:4px}
.evidence-item .ev-citation{color:#f0c060;font-size:0.78rem}
/* Unified guidelines box */
.guidelines-box{background:linear-gradient(135deg,#151528,#1a1a3a);border:2px solid #7c6fe0;border-radius:14px;padding:1.2rem 1.4rem;margin-bottom:1.2rem;color:#d0d0e8;font-size:0.9rem;line-height:1.8;box-shadow:0 0 16px rgba(124,111,224,.15)}
.guidelines-box .gb-title{color:#a28ff0;font-weight:800;font-size:1.05rem;margin-bottom:0.6rem;letter-spacing:0.02em}
.guidelines-box ul{margin:0.3rem 0 0 0.5rem;padding:0;list-style:none}
.guidelines-box li{margin-bottom:5px;padding-left:1.2rem;position:relative}
.guidelines-box li::before{content:'▸';position:absolute;left:0;color:#7c6fe0;font-weight:700}
</style>
""", unsafe_allow_html=True)

# ─── Category Configs ─────────────────────────────────────────────────────────
CATEGORIES = {
    "A": {"short": "A", "label": "Simple Questions", "desc": "Questions answerable from a single section of one document.", "goal": "simple, factual questions and answers.", "time": "7-12 min", "min_docs": 1, "max_docs": 1, "badge_class": "cat-a"},
    "B": {"short": "B", "label": "Complex Single-Document Questions", "desc": "Questions requiring multiple sections, calculations, or inference from one document.", "goal": "complex questions requiring calculation or synthesis.", "time": "20-30 min", "min_docs": 1, "max_docs": 1, "badge_class": "cat-b"},
    "C": {"short": "C", "label": "Multi-Document Questions", "desc": "Questions requiring comparison across 2-40 documents.", "goal": "comparative questions across files/documents.", "time": "40-60 min", "min_docs": 2, "max_docs": 40, "badge_class": "cat-c"},
}

# ─── Examples ─────────────────────────────────────────────────────────────────
# NOTE: We escape $ as \$ to prevent Streamlit LaTeX rendering.

EXAMPLE_A = r"""
**Question:** What was Moody's Corporation's diluted earnings per share attributable to common shareholders for the three months ended September 30, 2025?

**Answer:** Moody's Corporation's diluted earnings per share attributable to common shareholders for the three months ended September 30, 2025 was **\$3.60**.

---

**How this was built:**

**Step 1 — Fact Sourcing:** Diluted EPS for Q3 2025 is a single-row lookup.
*Location:* Consolidated Statements of Operations, Page 7, Moody's Corporation 10-Q filed for the period ended September 30, 2025.

**Step 2 — Extraction:**
> [Moody's Corporation — 10-Q (Sept 30, 2025) — Page 7]
> "Diluted: \$3.60" — Earnings per share attributable to Moody's common shareholders, Consolidated Statements of Operations, Page 7, three months ended September 30, 2025. (Amounts in millions, except per share data.)

**Step 3 — Question:** Written from the snippet alone, blind to the filing. Specifies company, metric, and exact period. One correct answer.

**Step 4 — Reasoning:** Direct lookup. "Diluted" row under "Earnings per share attributable to Moody's common shareholders," three months ended September 30, 2025 column = \$3.60. Answer stated as a complete sentence with units.
"""

EXAMPLE_B = r"""
**Question:** What share of Moody's Analytics' year-over-year revenue growth in Q3 2025 was driven by Decision Solutions, and which Decision Solutions sub-segment was the largest individual contributor to that growth?

**Answer:** Moody's Analytics grew revenue by \$78M year-over-year in Q3 2025 (from \$831M to \$909M). Decision Solutions contributed \$41M (from \$383M to \$424M), representing **52.6%** of total MA revenue growth. Within Decision Solutions, Insurance was the largest contributor, growing \$23M (from \$148M to \$171M) — 56.1% of DS growth and 29.5% of overall MA growth.

**Calculations:**
- MA growth: \$909M − \$831M = \$78M
- DS growth: \$424M − \$383M = \$41M
- DS share: \$41M / \$78M = 52.6%
- Sub-segment: Banking \$0M, Insurance \$23M, KYC \$18M
- Insurance share of DS: \$23M / \$41M = 56.1%

---

**How this was built:**

**Step 1 — Fact Sourcing:** The MA segment total and Decision Solutions sub-segment breakdown appear in Note 3, not on the main income statement. Both Q3 2025 and Q3 2024 columns needed — 10 numbers across a single section.

**Step 2 — Extraction:**
> [Moody's Corporation — 10-Q (Sept 30, 2025) — Page 17]
> Revenue by LOB table: "Total MA: \$909/\$831" "Total DS: \$424/\$383" "Banking: \$140/\$140" "Insurance: \$171/\$148" "KYC: \$113/\$95"

**Step 3 — Question:** Requires three layers of calculation: total MA growth, DS share, sub-segment ranking. No single answer visible in snippet.

**Step 4 — Reasoning:** MA growth = \$78M. DS growth = \$41M. DS share = 52.6%. Insurance largest at \$23M. All inputs from snippet.
"""

EXAMPLE_C = r"""
**Question:** Comparing Moody's Corporation and S&P Global Inc. for Q3 2025, which company showed greater year-over-year improvement in its total expense ratio, and by how many percentage points did the improvement differ?

**Answer:** Moody's showed greater improvement. Moody's expense ratio improved by **5.0pp** (from 59.3% to 54.3%), while S&P Global's improved by 3.7pp (from 60.8% to 57.1%). The difference was **1.3pp** in Moody's favor.

**Calculations:**
- MCO: \$1,090M / \$2,007M = 54.3%, \$1,075M / \$1,813M = 59.3%, improvement 5.0pp
- SPGI: \$2,220M / \$3,888M = 57.1%, \$2,173M / \$3,575M = 60.8%, improvement 3.7pp
- Difference: 5.0pp − 3.7pp = 1.3pp

---

**How this was built:**

**Step 1 — Fact Sourcing:** Revenue + total expenses from both filings. Four numbers from each document (Q3 2025 and Q3 2024 × revenue and expenses).

**Step 2 — Extraction:**
> [MCO — Page 7] "Revenue: \$2,007/\$1,813" "Total expenses: \$1,090/\$1,075"
> [SPGI — Page 4] "Revenue: \$3,888/\$3,575" "Total expenses: \$2,220/\$2,173"

**Step 3 — Question:** Requires four ratios, two YoY changes, and a comparison. Answer not obvious from raw numbers.

**Step 4 — Reasoning:** All six calculation steps derived from snippet. Fully self-contained.
"""

# ─── Company Data (hardcoded from CSV) ────────────────────────────────────────
# Columns in the same order as the sample CSV for download
COMPANY_CSV_DOWNLOAD_COLUMNS = [
    "Ticker", "Name", "Sector", "Asset Class", "Market Value", "Weight (%)",
    "Notional Value", "Quantity", "Price", "Location", "Exchange", "Currency",
    "FX Rate", "Market Currency", "Accrual Date", "MarketCap", "Broad_Sector", "Tier", "CIK",
]

def load_company_csv():
    """Load company list from hardcoded data; returns (DataFrame, None)."""
    df = pd.DataFrame(COMPANIES_DATA)
    # Normalize column names (strip spaces)
    df.columns = df.columns.str.strip()
    return df, None

# ─── Company / Filing List with REAL financial data ───────────────────────────
COMPANY_FILINGS = [
    {"document_id": "DOC_AAPL_10K_20240928", "ticker": "AAPL", "company_name": "Apple Inc.", "filing_type": "10-K", "filing_date": "2024-10-31", "sec_url": "https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=AAPL&type=10-K",
     "financials": {"period": "Years ended", "col_headers": ["September 28, 2024", "September 30, 2023"], "rows": [
         {"label": "Net sales:", "values": ["", ""], "style": "section"},
         {"label": "Products", "values": ["294,866", "298,085"], "style": "indent"},
         {"label": "Services", "values": ["96,169", "85,200"], "style": "indent"},
         {"label": "Total net sales", "values": ["391,035", "383,285"], "style": "subtotal"},
         {"label": "Cost of sales:", "values": ["", ""], "style": "section"},
         {"label": "Products", "values": ["185,233", "189,282"], "style": "indent"},
         {"label": "Services", "values": ["25,119", "24,855"], "style": "indent"},
         {"label": "Total cost of sales", "values": ["210,352", "214,137"], "style": "subtotal"},
         {"label": "Gross margin", "values": ["180,683", "169,148"], "style": "subtotal"},
         {"label": "Operating expenses:", "values": ["", ""], "style": "section"},
         {"label": "Research and development", "values": ["31,370", "29,915"], "style": "indent"},
         {"label": "Selling, general and administrative", "values": ["26,097", "24,932"], "style": "indent"},
         {"label": "Total operating expenses", "values": ["57,467", "54,847"], "style": "subtotal"},
         {"label": "Operating income", "values": ["123,216", "114,301"], "style": ""},
         {"label": "Other income/(expense), net", "values": ["269", "(565)"], "style": ""},
         {"label": "Income before provision for income taxes", "values": ["123,485", "113,736"], "style": ""},
         {"label": "Provision for income taxes", "values": ["29,749", "16,741"], "style": ""},
         {"label": "Net income", "values": ["93,736", "96,995"], "style": "total"},
     ], "unit_note": "(In millions, except number of shares, which are reflected in thousands, and per-share amounts)"}},
    {"document_id": "DOC_MSFT_10Q_20240930", "ticker": "MSFT", "company_name": "Microsoft Corporation", "filing_type": "10-Q", "filing_date": "2024-10-22", "sec_url": "https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=MSFT&type=10-Q",
     "financials": {"period": "Three Months Ended", "col_headers": ["September 30, 2024", "September 30, 2023"], "rows": [
         {"label": "Revenue", "values": ["65,585", "56,517"], "style": ""},
         {"label": "Cost of revenue", "values": ["20,749", "17,804"], "style": ""},
         {"label": "Gross profit", "values": ["44,836", "38,713"], "style": "subtotal"},
         {"label": "Research and development", "values": ["7,544", "6,659"], "style": "indent"},
         {"label": "Sales and marketing", "values": ["5,718", "5,289"], "style": "indent"},
         {"label": "General and administrative", "values": ["1,981", "1,654"], "style": "indent"},
         {"label": "Operating income", "values": ["30,552", "26,895"], "style": "subtotal"},
         {"label": "Net income", "values": ["24,667", "22,291"], "style": "total"},
         {"label": "Earnings per share — diluted", "values": ["3.30", "2.99"], "style": ""},
     ], "unit_note": "(In millions, except per share amounts)"}},
    {"document_id": "DOC_NVDA_10Q_20240728", "ticker": "NVDA", "company_name": "NVIDIA Corporation", "filing_type": "10-Q", "filing_date": "2024-08-28", "sec_url": "https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=NVDA&type=10-Q",
     "financials": {"period": "Three Months Ended", "col_headers": ["July 28, 2024", "July 30, 2023"], "rows": [
         {"label": "Revenue", "values": ["30,040", "13,507"], "style": ""},
         {"label": "Cost of revenue", "values": ["7,466", "4,045"], "style": ""},
         {"label": "Gross profit", "values": ["22,574", "9,462"], "style": "subtotal"},
         {"label": "Operating expenses", "values": ["3,932", "2,662"], "style": ""},
         {"label": "Operating income", "values": ["18,642", "6,800"], "style": "subtotal"},
         {"label": "Net income", "values": ["16,599", "6,188"], "style": "total"},
         {"label": "Earnings per share — diluted", "values": ["0.67", "0.25"], "style": ""},
     ], "unit_note": "(In millions, except per share amounts)"}},
    {"document_id": "DOC_JPM_10K_20241231", "ticker": "JPM", "company_name": "JPMorgan Chase & Co.", "filing_type": "10-K", "filing_date": "2025-02-18", "sec_url": "https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=JPM&type=10-K",
     "financials": {"period": "Year Ended December 31,", "col_headers": ["2024", "2023"], "rows": [
         {"label": "Net interest income", "values": ["92,600", "89,267"], "style": ""},
         {"label": "Noninterest revenue", "values": ["84,956", "68,263"], "style": ""},
         {"label": "Net revenue", "values": ["177,556", "157,530"], "style": "subtotal"},
         {"label": "Provision for credit losses", "values": ["11,183", "9,800"], "style": ""},
         {"label": "Total noninterest expense", "values": ["89,371", "83,838"], "style": ""},
         {"label": "Income before income tax", "values": ["77,002", "63,892"], "style": "subtotal"},
         {"label": "Net income", "values": ["58,471", "49,552"], "style": "total"},
         {"label": "Earnings per share — diluted", "values": ["19.75", "16.23"], "style": ""},
     ], "unit_note": "(In millions, except per share data)"}},
    {"document_id": "DOC_MCO_10Q_20250930", "ticker": "MCO", "company_name": "Moody's Corporation", "filing_type": "10-Q", "filing_date": "2025-10-31", "sec_url": "https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=MCO&type=10-Q",
     "financials": {"period": "Three Months Ended", "col_headers": ["September 30, 2025", "September 30, 2024"], "rows": [
         {"label": "Revenue", "values": ["2,007", "1,813"], "style": ""},
         {"label": "Operating expenses", "values": ["1,090", "1,075"], "style": ""},
         {"label": "Operating income", "values": ["917", "738"], "style": "subtotal"},
         {"label": "Net income", "values": ["646", "534"], "style": "total"},
         {"label": "Earnings per share — diluted", "values": ["3.60", "2.93"], "style": ""},
     ], "unit_note": "(In millions, except per share data)"}},
    {"document_id": "DOC_SPGI_10Q_20250930", "ticker": "SPGI", "company_name": "S&P Global Inc.", "filing_type": "10-Q", "filing_date": "2025-10-29", "sec_url": "https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=SPGI&type=10-Q",
     "financials": {"period": "Three Months Ended", "col_headers": ["September 30, 2025", "September 30, 2024"], "rows": [
         {"label": "Revenue", "values": ["3,888", "3,575"], "style": ""},
         {"label": "Operating expenses", "values": ["2,220", "2,173"], "style": ""},
         {"label": "Operating income", "values": ["1,668", "1,402"], "style": "subtotal"},
         {"label": "Net income", "values": ["1,176", "971"], "style": "total"},
         {"label": "Earnings per share — diluted", "values": ["3.86", "3.12"], "style": ""},
     ], "unit_note": "(In millions, except per share data)"}},
]

# Group filings by company; merge with CSV when available for Tier/Sector
def get_companies():
    companies = {}
    for f in COMPANY_FILINGS:
        t = f["ticker"]
        if t not in companies:
            companies[t] = {"ticker": t, "company_name": f["company_name"], "sector": None, "tier": None, "filings": []}
        companies[t]["filings"].append(f)
    csv_df, _ = load_company_csv()
    if csv_df is not None:
        # Normalize CSV columns (sample uses Name, Sector, Tier)
        name_col = "Name" if "Name" in csv_df.columns else "Company Name"
        for _, row in csv_df.iterrows():
            ticker = str(row.get("Ticker", "")).strip()
            if not ticker:
                continue
            if ticker not in companies:
                companies[ticker] = {
                    "ticker": ticker,
                    "company_name": row.get(name_col, ticker),
                    "sector": row.get("Sector"),
                    "tier": row.get("Tier"),
                    "filings": [],
                }
            else:
                companies[ticker]["sector"] = companies[ticker]["sector"] or row.get("Sector")
                companies[ticker]["tier"] = companies[ticker]["tier"] or row.get("Tier")
    return companies

# ─── Filing HTML — realistic SEC PDF look ─────────────────────────────────────
def make_filing_html(doc):
    fin = doc.get("financials", {})
    period = fin.get("period", "")
    unit_note = fin.get("unit_note", "")
    col_headers = fin.get("col_headers", [])
    rows = fin.get("rows", [])
    # Build column headers
    th = '<th></th>'
    for h in col_headers:
        th += f'<th>{h}</th>'
    # Build table rows
    tbody = ''
    for r in rows:
        style = r.get('style', '')
        tr_class = ''
        if style == 'subtotal': tr_class = ' class="sec-subtotal"'
        elif style == 'total': tr_class = ' class="sec-total"'
        elif style == 'indent': tr_class = ' class="sec-indent"'
        elif style == 'section': tr_class = ' class="sec-section"'
        td_label = f'<td>{r["label"]}</td>'
        td_vals = ''
        for v in r.get('values', []):
            if v == '':
                td_vals += '<td></td>'
            else:
                td_vals += f'<td>{v}</td>'
        tbody += f'<tr{tr_class}>{td_label}{td_vals}</tr>\n'
    return f"""<div class="filing-header">
<span class="fh-company">{doc['company_name']}</span>
<div class="fh-meta">
<span class="fh-badge">{doc['filing_type']}</span>
<span class="fh-badge">Filed: {doc['filing_date']}</span>
<span class="fh-badge">{doc['ticker']}</span>
</div></div>
<div class="sec-filing">
<div class="sec-header">
<div class="sec-agency">United States Securities and Exchange Commission</div>
<div class="sec-location">Washington, D.C. 20549</div>
<div class="sec-form">Form {doc['filing_type']}</div>
</div>
<div class="sec-company">{doc['company_name']}</div>
<div class="sec-section-title">CONSOLIDATED STATEMENTS OF OPERATIONS</div>
<div class="sec-period">{unit_note}</div>
<table class="sec-table">
<thead><tr><th></th><th colspan="{len(col_headers)}" style="text-align:center">{period}</th></tr>
<tr>{th}</tr></thead>
<tbody>
{tbody}
</tbody>
</table>
<div class="sec-link">
<a href="{doc['sec_url']}" target="_blank">View full filing on SEC EDGAR &rarr;</a>
&nbsp;&nbsp;|&nbsp;&nbsp;
<a href="{doc['sec_url']}" target="_blank">Download Filing (PDF) &darr;</a>
</div>
</div>"""


# ─── Session State ────────────────────────────────────────────────────────────
DEFAULTS = {
    "step": 0, "worker_id": "W-" + "".join(random.choices(string.digits, k=4)),
    "earnings": 0.0, "category": None, "selected_docs": [], "evidence_cart": [],
    "question": "", "reasoning": "", "final_answer": "",
    "submitted_records": [], "show_success": False, "last_record": None, "start_time": None,
}
for k, v in DEFAULTS.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ─── Helpers ──────────────────────────────────────────────────────────────────
def guidelines_box(items, cat):
    """Render a unified Guidelines box. Items with [Cat X] tags are shown
    only when cat matches. Items without a tag are always shown."""
    filtered = []
    for item in items:
        if item.startswith("[Cat "):
            # Extract tag like [Cat B] or [Cat B/C]
            tag_end = item.index("]")
            tag_cats = item[5:tag_end].replace(" ", "").split("/")
            if cat in tag_cats:
                label = item[tag_end+2:]  # Skip "] "
                filtered.append(f'<li>{label}</li>')
        else:
            filtered.append(f"<li>{item}</li>")
    items_html = "\n".join(filtered)
    st.markdown(f"""<div class="guidelines-box">
<div class="gb-title">Guidelines</div>
<ul>{items_html}</ul>
</div>""", unsafe_allow_html=True)

def show_example():
    cat_key = st.session_state.category
    examples = {"A": EXAMPLE_A, "B": EXAMPLE_B, "C": EXAMPLE_C}
    with st.expander(f"Category {cat_key} Example", expanded=False):
        st.markdown(examples.get(cat_key, ""))

def go_back():
    st.session_state.step = max(0, st.session_state.step - 1)
    st.rerun()

cat_cfg = lambda: CATEGORIES.get(st.session_state.category, CATEGORIES["A"])

# ─── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="da-brand"><span class="da-logo">DA</span><span class="da-sub">Data Annotation</span></div>', unsafe_allow_html=True)
    st.markdown("#### Financial Fact Extraction")
    st.divider()
    st.markdown("**Pay Rate:** `$20.00/hr`")
    st.markdown(f'<div class="earnings-box"><div class="label">Session Earnings</div><div class="amount">${st.session_state.earnings:.2f}</div></div>', unsafe_allow_html=True)
    st.divider()
    st.text_input("Worker ID", value=st.session_state.worker_id, disabled=True)
    if st.session_state.category:
        c = cat_cfg()
        st.markdown(f'<div class="cat-badge {c["badge_class"]}">Category {c["short"]} - {c["label"]}</div>', unsafe_allow_html=True)
        st.caption(c["desc"])
        st.markdown(f"**Expected Time:** {c['time']}")
    st.divider()
    st.caption(f"Tasks completed: **{len(st.session_state.submitted_records)}**")
    if st.session_state.selected_docs:
        st.caption(f"Selected filings: **{len(st.session_state.selected_docs)}**")
    if st.session_state.evidence_cart:
        st.caption(f"Evidence items: **{len(st.session_state.evidence_cart)}**")

# ─── Step Indicator ───────────────────────────────────────────────────────────
step_labels = ["⓪ Category", "① Fact Sourcing", "② Extraction", "③ Question Gen", "④ Answer & Submit"]
def step_class(i):
    if i < st.session_state.step: return "done"
    if i == st.session_state.step: return "active"
    return ""
pills_html = "".join(f'<div class="step-pill {step_class(i)}">{lab}</div>' for i, lab in enumerate(step_labels))
st.markdown(f'<div class="step-bar">{pills_html}</div>', unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
#  STEP 0 — CATEGORY SELECTION
# ══════════════════════════════════════════════════════════════════════════════
if st.session_state.step == 0:
    st.header("Step 0 - Select Your Category")
    st.markdown("In production, your category is **assigned automatically** — you receive one task at a time and do not choose. This demo lets you explore all three categories.")

    sel = st.radio("Category", ["A - Simple Questions", "B - Complex Single-Document Questions", "C - Multi-Document Questions"], index=None, label_visibility="collapsed")

    if sel:
        key = sel[0]
        c = CATEGORIES[key]
        st.markdown(f'<div class="cat-badge {c["badge_class"]}">Category {c["short"]} - {c["label"]}</div>', unsafe_allow_html=True)
        st.markdown(c["desc"])
        st.markdown(f"**Expected Time:** {c['time']}  &middot;  **Goal:** Create {c['goal']}")
        if key == "C":
            st.info("You will need to select **2-40 documents** for comparison. Only use documents dated **October 2023 or later**.")
        examples = {"A": EXAMPLE_A, "B": EXAMPLE_B, "C": EXAMPLE_C}
        with st.expander(f"Category {key} Example", expanded=False):
            st.markdown(examples[key])

        if st.button("Begin Workflow →", type="primary", use_container_width=True):
            st.session_state.category = key
            st.session_state.step = 1
            st.session_state.start_time = _time.time()
            st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
#  STEP 1 — FACT SOURCING (company-first search)
# ══════════════════════════════════════════════════════════════════════════════
elif st.session_state.step == 1:
    c = cat_cfg()
    st.header("Step 1 - Filing Selection")
    if st.button("← Back to Category Selection"): go_back()

    with st.expander("Instructions", expanded=True):
        if c["short"] in ("A", "B"):
            st.markdown(f"**What You'll Do:** Locate the financial document containing your {'fact' if c['short']=='A' else 'related facts that require analysis'}.")
        else:
            st.markdown("**What You'll Do:** Locate 2-40 financial documents with comparable information.")
        st.markdown("""
1. **Search** — Look up a company by ticker or name below
2. **Select Filing** — Choose a 10-K (Annual) or 10-Q (Quarterly) for that company
3. **Review Filing** — Preview the filing content; download the PDF for a full read
4. **Document Location** — Note page number & section name""")

    guidelines_box([
        "Select only from the pre-approved ticker list in the platform. All filings must be 10-K or 10-Q dated October 2023 or later.",
        "Do not reuse the same ticker or section type across your submissions — vary both companies and parts of the report.",
        "Note the exact section name and page number before advancing — you won't have a reliable chance to retrieve this later.",
        "[Cat B] Confirm the filing contains at least two data points in different sections usable together for a calculation before committing.",
        "[Cat C] Select 2–40 filings, all dated October 2023 or later, with the same metric extractable across companies and comparable time periods (e.g., all FY 2024). Only select filings you will actually use.",
        "All work must be human-written. No AI tools.",
        "No PII anywhere in your submission.",
    ], c["short"])

    show_example()
    st.markdown("---")

    # Company List with download — use full list from CSV (sample format)
    companies = get_companies()
    full_df, csv_err = load_company_csv()
    with st.expander("Document Check - View Full Company List", expanded=False):
        if full_df is not None:
            display_cols = [c for c in ["Ticker", "Name", "Sector", "Tier"] if c in full_df.columns]
            display_df = full_df[display_cols].copy()
            if "Name" in display_df.columns:
                display_df = display_df.rename(columns={"Name": "Company Name"})
            st.dataframe(display_df, use_container_width=True, hide_index=True)
            # Download in exact sample format (all columns in order)
            download_cols = [c for c in COMPANY_CSV_DOWNLOAD_COLUMNS if c in full_df.columns]
            download_df = full_df[download_cols] if download_cols else full_df
            csv = download_df.to_csv(index=False)
        else:
            df = pd.DataFrame(COMPANY_FILINGS)[["ticker", "company_name", "filing_type", "filing_date", "document_id"]]
            st.dataframe(df, use_container_width=True, hide_index=True)
            csv = df.to_csv(index=False)
        st.download_button("Download Company List (CSV)", csv, "company_list.csv", "text/csv")

    # Step 1: Company search - only show companies with filings
    st.markdown("#### Search Company")
    # Filter to only companies that have filings
    companies_with_filings = {t: d for t, d in companies.items() if d.get("filings")}
    # Get unique Tier/Sector values from companies with filings
    unique_tiers = sorted({d.get("tier") for d in companies_with_filings.values() if d.get("tier") is not None})
    unique_sectors = sorted({d.get("sector") for d in companies_with_filings.values() if d.get("sector") is not None})
    # Add Tier/Sector filters above the selectbox
    if unique_tiers or unique_sectors:
        col_t, col_s = st.columns(2)
        with col_t:
            selected_tiers = st.multiselect("Filter by Tier", options=unique_tiers, default=None, key="filter_tier", placeholder="All tiers")
        with col_s:
            selected_sectors = st.multiselect("Filter by Sector", options=unique_sectors, default=None, key="filter_sector", placeholder="All sectors")
    else:
        selected_tiers = []
        selected_sectors = []
    # Apply Tier/Sector filters
    filtered = companies_with_filings.copy()
    if selected_tiers:
        filtered = {t: d for t, d in filtered.items() if d.get("tier") in selected_tiers}
    if selected_sectors:
        filtered = {t: d for t, d in filtered.items() if d.get("sector") in selected_sectors}
    company_options = [f"{t} - {d['company_name']}" for t, d in filtered.items()]
    if c["short"] in ("A", "B"):
        company_sel = st.selectbox("Look up by ticker or company name", options=company_options, index=None, placeholder="Type a ticker or name (e.g. AAPL or Apple)...")
        if company_sel:
            ticker = company_sel.split(" - ")[0]
            comp = companies[ticker]
            st.markdown(f"**{comp['company_name']}** ({ticker})")
            st.markdown("##### Available Filings")
            filing_opts = [f"{f['filing_type']} - Filed: {f['filing_date']} ({f['document_id']})" for f in comp["filings"]]
            filing_sel = st.radio("Select a filing:", filing_opts, index=None, key="filing_radio")
            if filing_sel:
                idx = filing_opts.index(filing_sel)
                doc = comp["filings"][idx]
                st.markdown(make_filing_html(doc), unsafe_allow_html=True)
                if st.button("✅ Select This Filing & Proceed", type="primary", use_container_width=True):
                    st.session_state.selected_docs = [doc]
                    st.session_state.step = 2
                    st.rerun()
    else:
        st.info("For Category C, select **2-40 filings** for comparison. You may select multiple filings from the same or different companies.")
        # Initialize Cat C filing list in session state
        if "catc_filings" not in st.session_state:
            st.session_state.catc_filings = []

        # Show already-added filings
        if st.session_state.catc_filings:
            st.markdown(f"##### Selected Filings ({len(st.session_state.catc_filings)})")
            to_remove = None
            for i, sf in enumerate(st.session_state.catc_filings):
                col1, col2 = st.columns([6, 1])
                with col1:
                    with st.expander(f"{sf['ticker']} — {sf['filing_type']} ({sf['filing_date']})", expanded=False):
                        st.markdown(make_filing_html(sf), unsafe_allow_html=True)
                with col2:
                    if st.button("✕", key=f"remove_{i}", help="Remove this filing"):
                        to_remove = i
            if to_remove is not None:
                st.session_state.catc_filings.pop(to_remove)
                st.rerun()
            st.markdown("---")

        # Add another filing — company-first, then filing selection
        st.markdown("##### Add a Filing")
        company_sel = st.selectbox("Look up by ticker or company name", options=company_options, index=None, placeholder="Type a ticker or name (e.g. AAPL or Apple)...", key="catc_company")
        if company_sel:
            ticker = company_sel.split(" - ")[0]
            comp = companies[ticker]
            st.markdown(f"**{comp['company_name']}** ({ticker})")
            st.markdown("##### Available Filings")
            filing_opts = [f"{f['filing_type']} - Filed: {f['filing_date']} ({f['document_id']})" for f in comp["filings"]]
            filing_sel = st.radio("Select a filing:", filing_opts, index=None, key="catc_filing_radio")
            if filing_sel:
                idx = filing_opts.index(filing_sel)
                doc = comp["filings"][idx]
                st.markdown(make_filing_html(doc), unsafe_allow_html=True)
                if st.button("➕ Add This Filing", type="secondary", use_container_width=True):
                    st.session_state.catc_filings.append(doc)
                    st.rerun()

        # Proceed button
        if len(st.session_state.catc_filings) >= 2:
            if st.button(f"✅ Proceed with {len(st.session_state.catc_filings)} Filings", type="primary", use_container_width=True):
                st.session_state.selected_docs = st.session_state.catc_filings
                st.session_state.step = 2
                st.rerun()
        elif len(st.session_state.catc_filings) == 1:
            st.warning("Add at least 1 more filing to proceed (minimum 2 for Category C).")
        else:
            st.caption("Add at least 2 filings to proceed.")


# ══════════════════════════════════════════════════════════════════════════════
#  STEP 2 — EXTRACTION (Evidence Cart)
# ══════════════════════════════════════════════════════════════════════════════
elif st.session_state.step == 2:
    c = cat_cfg()
    st.header("Step 2 - Evidence Extraction")
    if st.button("← Back to Filing Selection"): go_back()

    with st.expander("Instructions", expanded=True):
        if c["short"] == "A":
            st.markdown("**What You'll Do:** Highlight the exact text or table that contains your fact.")
        elif c["short"] == "B":
            st.markdown("**What You'll Do:** Highlight and add each piece of text or table needed to answer your complex question, one by one.")
        else:
            st.markdown("**What You'll Do:** Extract the comparable data from **each** selected document separately. You must have evidence from **every** filing before proceeding.")
        st.markdown("""
> **CRITICAL:** Future reviewers will NOT see the full document — only what you extract here. Make it complete and standalone.

1. **Navigate** to the page/section from Step 1
2. **Highlight** text, table rows, or data points. Include row labels, column headers, values, units, and time periods.
3. **Add to Evidence** — source tags are auto-appended
4. **Repeat** as needed
5. **Review and Proceed** when your Evidence Cart is complete""")

    guidelines_box([
        "Copy all text verbatim — exact words, punctuation, and number formatting. Do not paraphrase, round, or reword anything. Future evaluators cannot confirm a paraphrase without the filing.",
        "For any table value, include the row label, column header, unit, and time period. A number without a label is unverifiable.",
        'Use specific section names: "Condensed Consolidated Statements of Operations," not "Financial Statements."',
        "Extract only what your question will require — do not pull everything from a section as a shortcut. Do not extract a calculated result that isn't explicitly printed; include the inputs instead so the calculation can be shown in Step 4.",
        "After adding all facts, review your Evidence Cart to confirm every entry has an accurate section name and page number and the compiled snippet reads cleanly. The filing is inaccessible after you advance — treat the Cart as the only record that exists.",
        "[Cat B] All inputs for your calculation must be in the Evidence Cart before you advance.",
        "[Cat C] Label each fact by company. Confirm the same metric is extracted from all selected companies.",
        "All work must be human-written. No AI tools.",
        "No PII anywhere in your submission.",
    ], c["short"])

    show_example()

    # Show selected filing(s) — foldable per filing
    st.markdown(f"#### Selected Filing(s) — {len(st.session_state.selected_docs)} document(s)")
    for doc in st.session_state.selected_docs:
        with st.expander(f"{doc['ticker']} — {doc['filing_type']} ({doc['filing_date']})", expanded=(len(st.session_state.selected_docs) == 1)):
            st.markdown(make_filing_html(doc), unsafe_allow_html=True)

    st.markdown("---")

    # Evidence input form
    st.markdown("#### Add Evidence to Cart")
    if len(st.session_state.selected_docs) > 1:
        src_options = [f"{d['ticker']} - {d['filing_type']} ({d['filing_date']})" for d in st.session_state.selected_docs]
        source_sel = st.selectbox("Source Document", src_options, key="ev_source")
        source_idx = src_options.index(source_sel) if source_sel else 0
    else:
        source_idx = 0
        d = st.session_state.selected_docs[0]
        st.caption(f"Source: {d['ticker']} - {d['filing_type']} ({d['filing_date']})")

    snippet = st.text_area("Paste Evidence Snippet (verbatim from filing)", height=120, placeholder="Copy the exact text from the filing. Include row labels, column headers, values, units.", key="ev_snippet")
    col_pg, col_sec = st.columns(2)
    with col_pg:
        page_num = st.text_input("Page Number", placeholder="e.g. 23", key="ev_page")
    with col_sec:
        section_nm = st.text_input("Section Name", placeholder="e.g. Consolidated Statements of Operations", key="ev_section")

    add_disabled = not snippet.strip() or not page_num.strip() or not section_nm.strip()

    if c["short"] == "A":
        if st.button("Extract & Proceed →", type="primary", disabled=add_disabled, use_container_width=True):
            doc = st.session_state.selected_docs[source_idx]
            st.session_state.evidence_cart = [{"document_id": doc["document_id"], "ticker": doc["ticker"], "company_name": doc["company_name"], "filing_type": doc["filing_type"], "filing_date": doc["filing_date"], "sec_url": doc["sec_url"], "snippet": snippet.strip(), "page": page_num.strip(), "section": section_nm.strip(), "citation": f"Page {page_num.strip()}, {section_nm.strip()}"}]
            st.session_state.step = 3
            st.rerun()
    else:
        if st.button("Add to Evidence Cart", type="secondary", disabled=add_disabled, use_container_width=True):
            doc = st.session_state.selected_docs[source_idx]
            st.session_state.evidence_cart.append({"document_id": doc["document_id"], "ticker": doc["ticker"], "company_name": doc["company_name"], "filing_type": doc["filing_type"], "filing_date": doc["filing_date"], "sec_url": doc["sec_url"], "snippet": snippet.strip(), "page": page_num.strip(), "section": section_nm.strip(), "citation": f"Page {page_num.strip()}, {section_nm.strip()}"})
            st.rerun()

        if st.session_state.evidence_cart:
            st.markdown(f"#### Evidence Cart ({len(st.session_state.evidence_cart)} items)")
            for i, ev in enumerate(st.session_state.evidence_cart):
                col_ev, col_rm = st.columns([9, 1])
                with col_ev:
                    tag = f"[{ev['company_name']} — {ev['filing_type']} ({ev['filing_date']}) — {ev['citation']}]"
                    st.markdown(f"""<div class="evidence-item">
<div class="ev-source">{tag}</div>
<div class="ev-citation">{ev['citation']}</div>
{ev['snippet'][:200]}{'...' if len(ev['snippet']) > 200 else ''}
</div>""", unsafe_allow_html=True)
                with col_rm:
                    if st.button("✕", key=f"rm_{i}"):
                        st.session_state.evidence_cart.pop(i)
                        st.rerun()

            # Cat C: check all selected docs have evidence
            can_proceed = True
            if c["short"] == "C":
                covered_ids = {ev["document_id"] for ev in st.session_state.evidence_cart}
                required_ids = {d["document_id"] for d in st.session_state.selected_docs}
                missing = required_ids - covered_ids
                if missing:
                    missing_labels = [d["ticker"] for d in st.session_state.selected_docs if d["document_id"] in missing]
                    st.warning(f"Missing evidence from: **{', '.join(missing_labels)}**. You must extract evidence from every selected filing before proceeding.")
                    can_proceed = False

            if can_proceed:
                if st.button("Proceed to Question Generation →", type="primary", use_container_width=True):
                    st.session_state.step = 3
                    st.rerun()
        else:
            st.info("Add at least one evidence item to proceed.")

    if add_disabled and c["short"] == "A":
        st.caption("Fill in all fields (snippet, page number, section name) to proceed.")


# ══════════════════════════════════════════════════════════════════════════════
#  STEP 3 — QUESTION GENERATION
# ══════════════════════════════════════════════════════════════════════════════
elif st.session_state.step == 3:
    c = cat_cfg()
    st.header("Step 3 - Question Writing")
    if st.button("← Back to Extraction"): go_back()

    st.warning("The original filing is now **hidden**. Your question must be answerable **only** from the Evidence Cart below. Future evaluators will use your facts + answer to judge an AI response — they will never read the filing.")

    with st.expander("Instructions", expanded=True):
        labels = {"A": "Write a clear question answerable using only your extracted snippet.",
                  "B": "Write a question requiring calculation, comparison, or synthesis from one document.",
                  "C": "Write a question comparing across the companies/documents."}
        st.markdown(f"**What You'll Do:** {labels[c['short']]}")
        st.markdown("""
You will see **ONLY** your compiled Evidence Cart from Step 2, not the full document(s).

1. **Review Evidence Cart** — Read the facts you extracted
2. **Write Your Question** — Include company name, time period, and specific metric. Do not reference the document itself.
3. **Verify** — Confirm the Evidence Cart contains everything needed to answer""")

    guidelines_box([
        "Write using only your snippet — not your memory of the filing. Your question must be answerable by someone who has never seen the original document.",
        'Include the company name, exact time period, and specific metric.<br><b>Good:</b> "What was Apple\'s total net sales for the three months ended September 28, 2024?"<br><b>Not Good:</b> "What were Apple\'s sales?"',
        "There must be exactly one correct answer derivable from the snippet. Do not write questions with multiple valid answers, and do not reference the filing (\"According to the 10-K...\") — evaluators will never see it.",
        "Questions must be factual. No opinions, predictions, or interpretations unless explicitly stated as such in the filing.",
        "[Cat B/C] Write a question that requires the multi-section or multi-document data you extracted. Do not default to a simple lookup when your evidence supports something harder.",
        "All work must be human-written. No AI tools.",
        "No PII anywhere in your submission.",
    ], c["short"])

    show_example()

    st.markdown("#### Your Evidence Cart")
    for ev in st.session_state.evidence_cart:
        tag = f"[{ev['company_name']} - {ev['filing_type']} - {ev['citation']}]"
        st.markdown(f"""<div class="evidence-item">
<div class="ev-source">{tag}</div>
{ev['snippet']}
</div>""", unsafe_allow_html=True)

    st.markdown("---")

    question = st.text_input("Write Question", placeholder="e.g. What was Moody's diluted EPS for Q3 2025?", key="q_input")
    question_disabled = len(question.strip()) == 0
    if st.button("Proceed to Answer →", type="primary", disabled=question_disabled, use_container_width=True):
        st.session_state.question = question.strip()
        st.session_state.step = 4
        st.rerun()
    if question_disabled:
        st.caption("Write a question to proceed.")


# ══════════════════════════════════════════════════════════════════════════════
#  STEP 4 — ANSWER & REASONING
# ══════════════════════════════════════════════════════════════════════════════
elif st.session_state.step == 4:
    c = cat_cfg()
    st.header("Step 4 - Answer & Reasoning")
    if st.button("← Back to Question Generation"): go_back()

    with st.expander("Instructions", expanded=True):
        labels = {"A": "Provide the answer and show where you found it.",
                  "B": "Provide the answer with explicit step-by-step calculations.",
                  "C": "Provide answer with calculations for each company and explicit comparison."}
        st.markdown(f"**What You'll Do:** {labels[c['short']]}")
        st.markdown("\n**Box 1 — Reasoning Path:**")
        if c["short"] == "A":
            st.markdown("Explain where to find the answer in the snippet. For simple lookups, just identify the location.")
        elif c["short"] == "B":
            st.markdown("Write out every calculation step with formulas. Show all intermediate results. Cite where each number came from.")
        else:
            st.markdown("Calculate the metric for EACH company separately. Show all formulas and steps. Compare results explicitly.")
        st.markdown("\n**Box 2 — Final Answer:**\nWrite the complete, specific answer with proper units and context.")

    guidelines_box([
        'Write your final answer as a complete sentence with units: "Apple\'s total net sales for the three months ended September 28, 2024 were \\$94,930 million." Never just a number. Never rounded or restated — match the snippet exactly.',
        "Re-read your question before submitting and confirm your answer addresses every part of it.",
        "Your reasoning must stand on your snippet alone — do not reference the original filing.",
        "[Cat A] Identify the specific row and column where the answer is found. Do not restate the answer as reasoning (\"Net sales were \\$94,930 million, so the answer is \\$94,930 million\") — that is circular.",
        '[Cat B/C] Show every step: each input value, its source in the snippet, the formula, and the result. A reviewer must be able to reproduce your answer using only your reasoning and snippet.<br><b>Good:</b> Step 1: Identify FY24 R&amp;D Expense (\\$32,251 million). Step 2: Identify FY24 Total Revenue (\\$216,842 million). Step 3: Calculate percentage (\\$32,251M ÷ \\$216,842M) = 14.87%.<br><b>Not Good:</b> R&amp;D was 32B and revenue was 216B, so it\'s 14.8%.',
        "[Cat C] Show calculations for all companies, not just the highest or lowest, and state the comparison explicitly.",
        "All work must be human-written. No AI tools.",
        "No PII anywhere in your submission.",
    ], c["short"])

    show_example()

    st.markdown("#### Your Question")
    st.info(st.session_state.question)

    st.markdown("#### Evidence Cart")
    for ev in st.session_state.evidence_cart:
        tag = f"[{ev['company_name']} - {ev['filing_type']} - {ev['citation']}]"
        st.markdown(f"""<div class="evidence-item">
<div class="ev-source">{tag}</div>
{ev['snippet']}
</div>""", unsafe_allow_html=True)

    st.markdown("---")

    reasoning = st.text_area("Reasoning Path", height=140, placeholder="Explain where the answer is located or show step-by-step calculations.", key="reasoning_input")
    final_answer = st.text_input("Final Answer (include units)", placeholder="e.g. $3.60 per diluted share", key="answer_input")

    submit_disabled = len(reasoning.strip()) == 0 or len(final_answer.strip()) == 0
    if st.button("Submit Task", type="primary", disabled=submit_disabled, use_container_width=True):
        # Build supporting_facts_snippet: clean markdown with source tags
        sfsnippet_parts = []
        for ev in st.session_state.evidence_cart:
            tag = f"[{ev['company_name']} - {ev['filing_type']} ({ev['filing_date']}) - {ev['citation']}]"
            sfsnippet_parts.append(f"{tag}\n{ev['snippet']}")
        sfsnippet = "\n\n".join(sfsnippet_parts)

        # Build submission_documents list with full metadata
        sub_docs = []
        for i, ev in enumerate(st.session_state.evidence_cart):
            sub_docs.append({
                "document_id": ev["document_id"],
                "ticker": ev["ticker"],
                "company_name": ev["company_name"],
                "filing_type": ev["filing_type"],
                "filing_date": ev["filing_date"],
                "sec_url": ev["sec_url"],
                "citation": ev["citation"],
                "document_order": i + 1,
            })

        elapsed = int(_time.time() - st.session_state.start_time) if st.session_state.start_time else 0
        sub_id = f"SUB-{datetime.now().strftime('%Y%m%d')}-{len(st.session_state.submitted_records)+1:03d}"

        record = {
            "submission_id": sub_id,
            "worker_id": st.session_state.worker_id,
            "category": c["short"],
            "supporting_facts_snippet": sfsnippet,
            "prompt_question": st.session_state.question,
            "reasoning_path": reasoning.strip(),
            "answer": final_answer.strip(),
            "submission_timestamp": datetime.now().isoformat(),
            "time_spent_seconds": elapsed,
            "submission_documents": sub_docs,
        }
        st.session_state.submitted_records.append(record)
        st.session_state.last_record = record
        st.session_state.show_success = True

        # Reset
        st.session_state.selected_docs = []
        st.session_state.evidence_cart = []
        st.session_state.question = ""
        st.session_state.category = None
        st.session_state.start_time = None
        st.session_state.step = 0
        st.rerun()

    if submit_disabled:
        st.caption("Fill in both fields to submit.")


# ─── Success Banner ───────────────────────────────────────────────────────────
if st.session_state.show_success and st.session_state.last_record:
    st.session_state.show_success = False
    st.success("✅ **Task submitted successfully!**")

    with st.expander("Final Submission Checklist", expanded=False):
        st.markdown("""
- [x] Citations include specific page numbers
- [x] Supporting facts snippet is complete and standalone
- [x] Question is answerable using only extracted facts
- [x] Answer is specific with proper units
- [x] No PII included
""")
        if st.session_state.last_record.get("category") in ("B", "C"):
            st.markdown("- [x] All calculations shown step-by-step")

    st.markdown("#### Submitted Record (JSON Preview)")
    st.markdown(
        f'<div class="json-preview">{json.dumps(st.session_state.last_record, indent=2)}</div>',
        unsafe_allow_html=True,
    )
