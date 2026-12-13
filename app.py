import os
import sqlite3
from datetime import date, timedelta
import pandas as pd
import streamlit as st
from groq import Groq
from tavily import TavilyClient

from config import (
    TRUSTED_DOMAINS,
    GROQ_PRIMARY_MODEL,
    GROQ_FALLBACK_MODEL,
    PUNJAB_DISTRICTS,
    FEED_RULES,
    TEMP_RULES,
    TEXT,
)

# ---------------------------------------------------------
# 1. PAGE CONFIG & RTL SUPPORT FOR URDU
# ---------------------------------------------------------
st.set_page_config(
    page_title="LiveStock AI — Punjab Cattle MVP",
    page_icon="🐂",
    layout="wide",
)

if "lang" not in st.session_state:
    st.session_state.lang = "en"

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# Inject clean styling & Urdu RTL support when Urdu is active
rtl_css = """
    .stMarkdown, .stTextInput, .stTextArea, .stSelectbox, .stAlert, p, h1, h2, h3, label {
        direction: rtl;
        text-align: right;
        font-family: 'Noto Nastaliq Urdu', 'Segoe UI', sans-serif;
    }
""" if st.session_state.lang == "ur" else ""

st.markdown(f"""
<style>
    .safety-box {{
        background-color: #FFF3CD;
        color: #664D03;
        padding: 12px 16px;
        border-radius: 8px;
        border-left: 6px solid #FFCA2C;
        font-weight: 600;
        margin-bottom: 16px;
    }}
    {rtl_css}
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# 2. SQLITE STORAGE & AUTO-SEEDED DEMO DATA (PRD Section 7)
# ---------------------------------------------------------
DB_PATH = "livestock_demo.db"

def get_conn():
    return sqlite3.connect(DB_PATH, check_same_thread=False)

def init_db(force_reset=False):
    conn = get_conn()
    cur = conn.cursor()
    if force_reset:
        cur.execute("DROP TABLE IF EXISTS logs")
        cur.execute("DROP TABLE IF EXISTS batches")

    cur.execute("""
        CREATE TABLE IF NOT EXISTS batches (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            district TEXT NOT NULL,
            head_count INTEGER NOT NULL,
            avg_age_months INTEGER NOT NULL,
            avg_weight_kg REAL NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            batch_id INTEGER NOT NULL,
            log_date TEXT NOT NULL,
            feed_given_kg REAL NOT NULL,
            target_feed_kg REAL NOT NULL,
            temp_inside_c REAL NOT NULL,
            temp_outside_c REAL NOT NULL,
            weather TEXT NOT NULL,
            humidity_pct REAL,
            health_notes TEXT,
            FOREIGN KEY (batch_id) REFERENCES batches(id)
        )
    """)
    conn.commit()

    # Auto-load sample data if empty (handles cloud container restarts)
    cur.execute("SELECT COUNT(*) FROM batches")
    if cur.fetchone()[0] == 0:
        seed_demo_data(conn)
    conn.close()

def seed_demo_data(conn):
    cur = conn.cursor()
    today = date.today()
    cur.execute(
        "INSERT INTO batches (name, district, head_count, avg_age_months, avg_weight_kg, created_at) VALUES (?, ?, ?, ?, ?, ?)",
        ("Batch A - Sahiwal Cross Fattening", "Faisalabad", 12, 14, 280.0, str(today - timedelta(days=6)))
    )
    batch_id = cur.lastrowid
    target = round(12 * 280.0 * FEED_RULES["dry_matter_pct"], 1)  # 84.0 kg DM

    sample_logs = [
        (batch_id, str(today - timedelta(days=5)), 83.0, target, 16.0, 14.0, "Clear / Sunny", 55.0, "Active feeding, normal water intake"),
        (batch_id, str(today - timedelta(days=4)), 84.5, target, 14.5, 11.0, "Cold / Foggy", 78.0, "Morning fog, curtains closed at night"),
        (batch_id, str(today - timedelta(days=3)), 82.0, target, 13.0, 9.5, "Cold / Foggy", 82.0, "All animals ruminating well"),
        (batch_id, str(today - timedelta(days=2)), 78.0, target, 10.0, 6.5, "Cold / Foggy", 85.0, "Slightly slower morning intake"),
        (batch_id, str(today - timedelta(days=1)), 66.0, target, 6.5, 4.0, "Cold / Foggy", 88.0, "Cold draft in north corner; two calves shivering"),
    ]
    cur.executemany(
        """INSERT INTO logs (batch_id, log_date, feed_given_kg, target_feed_kg, temp_inside_c, temp_outside_c, weather, humidity_pct, health_notes)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        sample_logs
    )
    conn.commit()

init_db()

# ---------------------------------------------------------
# 3. HELPER LOGIC: FEED FORMULA & FIXED ALERTS
# ---------------------------------------------------------
def calculate_feed_estimate(head_count: int, avg_weight_kg: float):
    total_weight = head_count * avg_weight_kg
    dm_kg = round(total_weight * FEED_RULES["dry_matter_pct"], 1)
    fresh_kg = round(dm_kg * FEED_RULES["fresh_fodder_multiplier"], 1)
    return dm_kg, fresh_kg

def evaluate_alerts(feed_given: float, target_feed: float, temp_inside: float, lang: str):
    t = TEXT[lang]
    alerts = []
    if temp_inside > TEMP_RULES["heat_stress_c"]:
        alerts.append(("error", t["alert_heat"]))
    elif temp_inside < TEMP_RULES["cold_stress_c"]:
        alerts.append(("warning", t["alert_cold"]))

    if target_feed > 0:
        ratio = feed_given / target_feed
        if ratio < FEED_RULES["underfeed_threshold"]:
            alerts.append(("warning", t["alert_underfeed"]))
        elif ratio > FEED_RULES["overfeed_threshold"]:
            alerts.append(("warning", t["alert_overfeed"]))
    return alerts

# ---------------------------------------------------------
# 4. AI & TRUSTED SEARCH (TAVILY + GROQ WITH FALLBACK)
# ---------------------------------------------------------
def get_api_key(key_name: str):
    if key_name in st.secrets:
        return st.secrets[key_name]
    return os.environ.get(key_name, "")

def search_trusted_sources(query: str, district: str):
    api_key = get_api_key("TAVILY_API_KEY")
    if not api_key:
        return []
    try:
        client = TavilyClient(api_key=api_key)
        search_query = f"cattle beef farming {district} Punjab Pakistan {query}"
        resp = client.search(
            query=search_query,
            search_depth="basic",
            include_domains=TRUSTED_DOMAINS,
            max_results=4,
        )
        return resp.get("results", [])
    except Exception:
        return []

def ask_groq_advisor(user_question: str, context_summary: str, search_results: list, lang: str):
    api_key = get_api_key("GROQ_API_KEY")
    if not api_key:
        return "⚠️ Missing `GROQ_API_KEY` in `.streamlit/secrets.toml`."

    client = Groq(api_key=api_key)
    lang_instruction = (
        "Respond in clear, simple, practical Urdu (اردو) suitable for a Pakistani cattle farmer. Keep technical terms simple."
        if lang == "ur"
        else "Respond in clear, practical English suitable for a cattle farm owner in Punjab, Pakistan."
    )

    sources_context = "\n".join(
        [f"- {r.get('title', 'Source')} ({r.get('url', '')}): {r.get('content', '')[:350]}" for r in search_results]
    ) or "No trusted web snippets retrieved for this specific query."

    system_prompt = f"""You are LiveStock AI, an agricultural decision-support assistant for beef and growing cattle in Punjab, Pakistan.
{lang_instruction}

STRICT SAFETY RULES:
1. Never give a confirmed medical diagnosis, prescribe antibiotics/medications, or recommend medicated feeds.
2. Always remind the user to consult a qualified veterinarian or animal nutritionist (such as UVAS or CUVAS extension experts) for health symptoms or ration changes.
3. Base your advice on the farmer's batch context, active alerts, and the verified sources provided below. If verified local information is missing, state that clearly instead of guessing.
4. Keep the response concise, structured with bullet points, and directly actionable for daily shed and feeding management.

FARMER BATCH & LOG CONTEXT:
{context_summary}

VERIFIED TRUSTED SOURCES (UVAS, CUVAS, Punjab Govt, FAO):
{sources_context}
"""

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_question},
    ]

    for model_name in [GROQ_PRIMARY_MODEL, GROQ_FALLBACK_MODEL]:
        try:
            completion = client.chat.completions.create(
                model=model_name,
                messages=messages,
                temperature=0.3,
                max_tokens=650,
            )
            return completion.choices[0].message.content
        except Exception as e:
            last_error = str(e)
            continue

    return f"⚠️ AI service temporarily unavailable ({last_error}). Please retry or rely on the fixed alerts above."

# ---------------------------------------------------------
# 5. SIDEBAR: LANGUAGE, DISTRICT & DEMO RESET
# ---------------------------------------------------------
with st.sidebar:
    lang_choice = st.radio(
        "Language / زبان",
        options=["en", "ur"],
        format_func=lambda x: "English" if x == "en" else "اردو (Urdu)",
        index=0 if st.session_state.lang == "en" else 1,
        horizontal=True,
    )
    if lang_choice != st.session_state.lang:
        st.session_state.lang = lang_choice
        st.rerun()

    t = TEXT[st.session_state.lang]
    st.header(t["sidebar_settings"])

    selected_district = st.selectbox(
        t["select_district"],
        options=PUNJAB_DISTRICTS,
        index=PUNJAB_DISTRICTS.index("Faisalabad"),
    )

    st.divider()
    if st.button(t["reset_demo"], use_container_width=True):
        init_db(force_reset=True)
        st.session_state.chat_history = []
        st.rerun()

# ---------------------------------------------------------
# 6. HEADER & MANDATORY SAFETY NOTICE
# ---------------------------------------------------------
st.title(f"🐂 {t['app_title']}")
st.markdown(f"<div class='safety-box'>{t['safety_banner']}</div>", unsafe_allow_html=True)

# Load batches from SQLite
conn = get_conn()
batches_df = pd.read_sql_query("SELECT * FROM batches ORDER BY id DESC", conn)

# ---------------------------------------------------------
# 7. MAIN WORKFLOW TABS (MATCHES PRD DEMO FLOW)
# ---------------------------------------------------------
tab1, tab2, tab3, tab4 = st.tabs([
    t["nav_batch"],
    t["nav_log"],
    t["nav_ai"],
    t["nav_trends"],
])

# === TAB 1: CATTLE BATCH & FEED ESTIMATE ===
with tab1:
    col_form, col_est = st.columns([1.1, 1])

    with col_form:
        st.subheader(t["batch_header"])
        with st.form("batch_form"):
            b_name = st.text_input(t["batch_name"], value="Batch B - Cholistani Growing")
            b_count = st.number_input(t["head_count"], min_value=1, max_value=500, value=10, step=1)
            b_age = st.number_input(t["avg_age"], min_value=1, max_value=120, value=12, step=1)
            b_weight = st.number_input(t["avg_weight"], min_value=30.0, max_value=1000.0, value=250.0, step=5.0)
            submitted_batch = st.form_submit_button(t["save_batch"], type="primary")

            if submitted_batch and b_name.strip():
                cur = conn.cursor()
                cur.execute(
                    "INSERT INTO batches (name, district, head_count, avg_age_months, avg_weight_kg, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                    (b_name.strip(), selected_district, int(b_count), int(b_age), float(b_weight), str(date.today()))
                )
                conn.commit()
                st.success(t["batch_saved"])
                st.rerun()

    # Active batch selector for live feed preview
    batches_df = pd.read_sql_query("SELECT * FROM batches ORDER BY id DESC", conn)
    active_batch = batches_df.iloc[0]
    dm_est, fresh_est = calculate_feed_estimate(int(active_batch["head_count"]), float(active_batch["avg_weight_kg"]))

    with col_est:
        st.subheader(t["feed_card_title"])
        st.info(f"**{active_batch['name']}** ({active_batch['district']} · {active_batch['head_count']} head · {active_batch['avg_weight_kg']} kg avg)")
        m1, m2 = st.columns(2)
        m1.metric(t["dm_label"], f"{dm_est} kg")
        m2.metric(t["fresh_label"], f"{fresh_est} kg")
        st.caption(t["feed_note"])

# === TAB 2: DAILY LOG & FIXED RULE ALERTS ===
with tab2:
    st.subheader(t["log_header"])

    batch_options = {f"{row['name']} ({row['district']})": row["id"] for _, row in batches_df.iterrows()}
    selected_batch_label = st.selectbox(t["active_batch"], options=list(batch_options.keys()))
    selected_batch_id = batch_options[selected_batch_label]
    batch_row = batches_df[batches_df["id"] == selected_batch_id].iloc[0]
    target_dm, _ = calculate_feed_estimate(int(batch_row["head_count"]), float(batch_row["avg_weight_kg"]))

    with st.form("daily_log_form"):
        c1, c2, c3 = st.columns(3)
        l_date = c1.date_input(t["log_date"], value=date.today())
        l_feed = c2.number_input(t["feed_given"], min_value=0.0, max_value=5000.0, value=float(target_dm), step=1.0)
        l_weather = c3.selectbox(t["weather"], options=t["weather_opts"])

        c4, c5, c6 = st.columns(3)
        l_temp_in = c4.number_input(t["temp_in"], min_value=-10.0, max_value=55.0, value=15.0, step=0.5)
        l_temp_out = c5.number_input(t["temp_out"], min_value=-10.0, max_value=55.0, value=12.0, step=0.5)
        l_humidity = c6.number_input(t["humidity"], min_value=0.0, max_value=100.0, value=60.0, step=1.0)

        l_notes = st.text_input(t["health_notes"], placeholder="e.g., Normal appetite, clean water refilled")
        submitted_log = st.form_submit_button(t["submit_log"], type="primary")

        if submitted_log:
            cur = conn.cursor()
            cur.execute(
                """INSERT INTO logs (batch_id, log_date, feed_given_kg, target_feed_kg, temp_inside_c, temp_outside_c, weather, humidity_pct, health_notes)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (int(selected_batch_id), str(l_date), float(l_feed), float(target_dm), float(l_temp_in), float(l_temp_out), l_weather, float(l_humidity), l_notes)
            )
            conn.commit()
            st.success(t["log_saved"])

    # Evaluate alerts on the latest entry for this batch
    logs_df = pd.read_sql_query(
        "SELECT * FROM logs WHERE batch_id = ? ORDER BY log_date DESC, id DESC",
        conn,
        params=(int(selected_batch_id),)
    )

    st.divider()
    st.subheader(t["alerts_title"])
    latest_alerts = []
    if not logs_df.empty:
        latest = logs_df.iloc[0]
        latest_alerts = evaluate_alerts(
            latest["feed_given_kg"],
            latest["target_feed_kg"],
            latest["temp_inside_c"],
            st.session_state.lang
        )
        if not latest_alerts:
            st.success(t["no_alerts"])
        else:
            for level, msg in latest_alerts:
                if level == "error":
                    st.error(msg)
                else:
                    st.warning(msg)

# === TAB 3: AREA-SPECIFIC AI ADVISOR ===
with tab3:
    st.subheader(t["ai_header"])
    st.caption(t["ai_sub"])

    # Build context from selected batch + latest log + active alerts
    logs_df = pd.read_sql_query(
        "SELECT * FROM logs WHERE batch_id = ? ORDER BY log_date DESC, id DESC",
        conn,
        params=(int(selected_batch_id),)
    )
    if not logs_df.empty:
        latest = logs_df.iloc[0]
        active_alert_texts = [m for _, m in evaluate_alerts(latest["feed_given_kg"], latest["target_feed_kg"], latest["temp_inside_c"], "en")]
        context_summary = (
            f"District: {selected_district}, Punjab, Pakistan. "
            f"Batch: {batch_row['name']} ({batch_row['head_count']} cattle, avg age {batch_row['avg_age_months']} months, avg weight {batch_row['avg_weight_kg']} kg). "
            f"Latest Log ({latest['log_date']}): Feed given {latest['feed_given_kg']} kg DM vs target {latest['target_feed_kg']} kg DM; "
            f"Inside shed temp {latest['temp_inside_c']}°C, Outside temp {latest['temp_outside_c']}°C, Weather: {latest['weather']}, Notes: {latest['health_notes']}. "
            f"Triggered Alerts: {active_alert_texts if active_alert_texts else 'None'}."
        )
    else:
        context_summary = f"District: {selected_district}, Punjab. Batch: {batch_row['name']} ({batch_row['head_count']} cattle)."

    # One-click demo button to explain current alert
    if st.button(f"✨ {t['quick_prompt_btn']}"):
        prompt_text = (
            "میرے حالیہ ریکارڈ اور الرٹ کی وضاحت کریں اور بتائیں کہ آج فارم پر کیا احتیاطی اقدامات کرنے چاہئیں؟"
            if st.session_state.lang == "ur"
            else "Explain my latest log alerts for this district and what preventive steps I should take today."
        )
        st.session_state.pending_prompt = prompt_text

    user_input = st.chat_input(t["chat_placeholder"])
    if "pending_prompt" in st.session_state:
        user_input = st.session_state.pop("pending_prompt")

    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg.get("sources"):
                st.markdown(f"**{t['sources_label']}**")
                for s in msg["sources"]:
                    st.markdown(f"- [{s['title']}]({s['url']})")

    if user_input:
        st.session_state.chat_history.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.markdown(user_input)

        with st.chat_message("assistant"):
            with st.spinner("Searching UVAS / CUVAS / Punjab Livestock & analyzing..."):
                results = search_trusted_sources(user_input, selected_district)
                reply = ask_groq_advisor(user_input, context_summary, results, st.session_state.lang)
                full_reply = f"{reply}\n\n---\n{t['expert_notice']}"
                st.markdown(full_reply)

                clean_sources = [{"title": r.get("title", r.get("url")), "url": r.get("url")} for r in results if r.get("url")]
                if clean_sources:
                    st.markdown(f"**{t['sources_label']}**")
                    for s in clean_sources:
                        st.markdown(f"- [{s['title']}]({s['url']})")
                else:
                    st.caption(t["no_sources"])

        st.session_state.chat_history.append({
            "role": "assistant",
            "content": full_reply,
            "sources": clean_sources,
        })

# === TAB 4: SAVED DATA & SIMPLE CHARTS ===
with tab4:
    st.subheader(t["trends_header"])
    chart_df = pd.read_sql_query(
        "SELECT log_date, feed_given_kg, target_feed_kg, temp_inside_c, temp_outside_c, weather, humidity_pct, health_notes FROM logs WHERE batch_id = ? ORDER BY log_date ASC, id ASC",
        conn,
        params=(int(selected_batch_id),)
    )

    if chart_df.empty:
        st.info("No logs recorded for this batch yet.")
    else:
        c_left, c_right = st.columns(2)
        with c_left:
            st.markdown(f"**{t['chart_feed']}**")
            feed_plot = chart_df.set_index("log_date")[["feed_given_kg", "target_feed_kg"]]
            st.line_chart(feed_plot)

        with c_right:
            st.markdown(f"**{t['chart_temp']}**")
            temp_plot = chart_df.set_index("log_date")[["temp_inside_c", "temp_outside_c"]]
            st.line_chart(temp_plot)

        st.dataframe(chart_df.sort_values(by="log_date", ascending=False), use_container_width=True)

conn.close()