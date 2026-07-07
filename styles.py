APP_CSS = """
<style>
:root {
    --primary: #1F7A5C;
    --primary-dark: #135C45;
    --accent: #E8F5EF;
    --background: #F6FAF7;
    --card: #FFFFFF;
    --text-main: #1F2D2A;
    --text-muted: #6B7C76;
    --border: #DDE8E2;
    --warning-bg: #EEF7FF;
    --shadow: 0 10px 30px rgba(31, 122, 92, 0.08);
}

.stApp {
    background:
        radial-gradient(circle at top left, rgba(31, 122, 92, 0.10), transparent 28rem),
        linear-gradient(180deg, var(--background) 0%, #F8FAF9 100%);
    color: var(--text-main);
}

.block-container {
    max-width: 1040px;
    padding-top: 1rem;
    padding-bottom: 2.5rem;
}

section[data-testid="stSidebar"] {
    width: 17rem !important;
    background: linear-gradient(180deg, #EEF7F2 0%, #F5FAF7 100%);
    border-right: 1px solid var(--border);
}

section[data-testid="stSidebar"] div[data-testid="stSidebarContent"] {
    padding: 1rem 1rem 1.25rem 1rem;
}

section[data-testid="stSidebar"] div[data-testid="stSidebarUserContent"] {
    background: rgba(255, 255, 255, 0.82);
    border: 1px solid rgba(221, 232, 226, 0.92);
    border-radius: 16px;
    box-shadow: 0 10px 24px rgba(31, 122, 92, 0.06);
    padding: 18px 24px 20px 24px;
    margin: 0 auto;
    max-width: 15.25rem;
}

section[data-testid="stSidebar"] div[data-testid="stVerticalBlock"] {
    gap: 0.58rem;
}

section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] p {
    color: var(--text-main);
}

section[data-testid="stSidebar"] label {
    font-size: 13.5px;
    font-weight: 750;
    line-height: 1.35;
    margin-bottom: 0.25rem;
}

section[data-testid="stSidebar"] label p {
    font-size: 13.5px;
    font-weight: 750;
    line-height: 1.35;
}

section[data-testid="stSidebar"] div[data-testid="stSelectbox"],
section[data-testid="stSidebar"] div[data-testid="stRadio"] {
    margin-bottom: 0.25rem;
}

section[data-testid="stSidebar"] div[data-baseweb="select"] > div {
    min-height: 38px;
    border-radius: 12px !important;
    background: #FBFDFB;
}

section[data-testid="stSidebar"] div[role="radiogroup"] {
    gap: 0.28rem;
}

section[data-testid="stSidebar"] div[role="radiogroup"] label {
    margin: 0;
    padding: 0.1rem 0;
    font-size: 14px;
    font-weight: 500;
}

section[data-testid="stSidebar"] hr {
    margin: 0.25rem 0 0.2rem 0;
    border-color: rgba(221, 232, 226, 0.78);
}

.sidebar-title {
    color: var(--text-main);
    font-size: 20px;
    line-height: 1.2;
    font-weight: 800;
    margin: 2px 0 14px 0;
}

h1, h2, h3, h4, p {
    letter-spacing: 0;
}

div[data-testid="stVerticalBlock"] {
    gap: 1.05rem;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(255, 255, 255, 0.96);
    border: 1px solid var(--border);
    border-radius: 16px;
    box-shadow: var(--shadow);
}

div[data-testid="stMetric"] {
    background: linear-gradient(180deg, #FFFFFF 0%, #FAFDFB 100%);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 16px 18px;
    box-shadow: 0 8px 20px rgba(31, 122, 92, 0.06);
}

div[data-testid="stMetricLabel"] {
    color: var(--text-muted);
}

div[data-testid="stMetricValue"] {
    color: var(--primary-dark);
    font-size: 1.75rem;
}

.stButton > button {
    border-radius: 12px;
    border: 1px solid var(--primary);
    font-weight: 700;
    padding: 0.55rem 1rem;
}

.stButton > button[kind="primary"] {
    background: var(--primary);
    border-color: var(--primary);
}

.stButton > button[kind="primary"]:hover {
    background: var(--primary-dark);
    border-color: var(--primary-dark);
}

textarea, input, div[data-baseweb="select"] > div {
    border-radius: 12px !important;
}

div[data-testid="stDataFrame"] {
    border: 1px solid var(--border);
    border-radius: 12px;
    overflow: hidden;
}

.hero {
    display: grid;
    grid-template-columns: minmax(0, 1fr) 260px;
    gap: 18px;
    align-items: stretch;
    background:
        linear-gradient(135deg, rgba(255, 255, 255, 0.96) 0%, rgba(232, 245, 239, 0.95) 100%);
    border: 1px solid var(--border);
    border-radius: 20px;
    padding: 24px;
    margin-bottom: 20px;
    box-shadow: var(--shadow);
}

.hero-copy {
    display: flex;
    flex-direction: column;
    justify-content: center;
}

.hero-badge {
    width: fit-content;
    color: var(--primary);
    background: rgba(31, 122, 92, 0.10);
    border: 1px solid rgba(31, 122, 92, 0.18);
    border-radius: 999px;
    padding: 5px 11px;
    font-size: 0.76rem;
    font-weight: 800;
    letter-spacing: 0.04em;
    margin-bottom: 10px;
}

.hero h1 {
    color: var(--text-main);
    font-size: 32px;
    line-height: 1.15;
    margin: 0 0 8px 0;
}

.hero p {
    color: var(--text-muted);
    font-size: 15.5px;
    line-height: 1.55;
    margin: 0;
}

.hero-sample {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 16px;
}

.sample-title {
    color: var(--text-muted);
    font-size: 0.78rem;
    font-weight: 700;
    margin-bottom: 10px;
}

.sample-row {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    padding: 8px 0;
    border-top: 1px solid #EDF3EF;
}

.sample-row:first-of-type {
    border-top: 0;
}

.sample-label {
    color: var(--text-muted);
    font-size: 0.86rem;
}

.sample-value {
    color: var(--primary-dark);
    font-size: 1.05rem;
    font-weight: 800;
}

.sample-hint {
    color: var(--text-muted);
    font-size: 12.5px;
    line-height: 1.45;
    margin-top: 8px;
    padding-top: 8px;
    border-top: 1px solid #EDF3EF;
}

.section-eyebrow {
    color: var(--primary);
    font-size: 0.75rem;
    font-weight: 800;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    margin-bottom: 4px;
}

.section-title {
    color: var(--text-main);
    font-size: 21px;
    line-height: 1.25;
    font-weight: 800;
    margin: 0 0 4px 0;
}

.section-subtitle {
    color: var(--text-muted);
    font-size: 15px;
    line-height: 1.5;
    margin: 0 0 14px 0;
}

.empty-block {
    background: #FBFDFB;
    border: 1px dashed var(--border);
    border-radius: 14px;
    padding: 16px;
    color: var(--text-muted);
    font-size: 15px;
}

.side-note {
    background: linear-gradient(180deg, rgba(251, 253, 251, 0.94) 0%, rgba(240, 248, 244, 0.94) 100%);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 11px 12px;
    color: var(--text-muted);
    line-height: 1.6;
    font-size: 14px;
    margin-top: 2px;
}

.side-note strong {
    display: inline-block;
    color: var(--primary-dark);
    font-size: 14px;
    line-height: 1.35;
    margin-bottom: 4px;
}

.step-row {
    display: flex;
    gap: 12px;
    align-items: center;
    padding: 8px 0;
}

.step-dot {
    width: 26px;
    height: 26px;
    border-radius: 999px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 0.78rem;
    font-weight: 800;
    color: var(--text-muted);
    background: #EEF2F0;
    border: 1px solid var(--border);
    flex: 0 0 auto;
}

.step-dot.done {
    color: #FFFFFF;
    background: var(--primary);
    border-color: var(--primary);
}

.step-label {
    color: var(--text-main);
    font-size: 15px;
    font-weight: 650;
}

.step-muted {
    color: var(--text-muted);
    font-size: 13px;
}

.metric-note {
    color: var(--text-muted);
    font-size: 13px;
    margin-top: -8px;
    margin-bottom: 8px;
}

.advice-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 12px;
}

.advice-card {
    background: #FBFDFB;
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 15px 16px;
}

.advice-card.reasoning {
    background: #FBFDFB;
}

.advice-card.suggestion {
    background: var(--primary-dark);
    border-color: var(--primary-dark);
}

.advice-card.suggestion h4,
.advice-card.suggestion p {
    color: #FFFFFF;
}

.advice-card h4 {
    color: var(--primary-dark);
    font-size: 15px;
    margin: 0 0 8px 0;
}

.advice-card p {
    color: var(--text-main);
    font-size: 15px;
    line-height: 1.58;
    margin: 0;
}

.disclaimer-card {
    background: var(--warning-bg);
    border: 1px solid #D5E8F5;
    border-radius: 14px;
    color: #31566A;
    padding: 15px 16px;
    margin-top: 12px;
    line-height: 1.58;
    font-size: 15px;
}

.history-hint {
    color: var(--text-muted);
    font-size: 14px;
    margin: -4px 0 10px 0;
}

@media (max-width: 900px) {
    .hero {
        grid-template-columns: 1fr;
    }

    .advice-grid {
        grid-template-columns: 1fr;
    }
}
</style>
"""
