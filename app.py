import streamlit as st
import plotly.express as px
import pandas as pd
from loader import get_snowflake_connection

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="Sanofi Bio-Process Monitor",
    page_icon="🧬",
    layout="wide"
)

# --- HEADER ---
st.title("🧬 Bio-Reactor Process Control Tower")
st.markdown("""
**Objective:** Real-time monitoring of Critical Process Parameters (CPP) for vaccine production.
*Data Source: Snowflake Data Cloud (Sanofi_DB)*
""")
st.markdown("---")

# --- DATA LOADING FUNCTION ---
@st.cache_data(ttl=600) # Cache data for 10 mins to optimize performance
def load_data():
    conn = get_snowflake_connection()
    query = "SELECT * FROM SANOFI_DB.RAW_DATA.GOLD_BATCH_QUALITY ORDER BY PROCESS_HOUR"
    cur = conn.cursor()
    cur.execute(query)
    # Fetch all results and get column names
    data = cur.fetchall()
    cols = [desc[0] for desc in cur.description]
    conn.close()
    return pd.DataFrame(data, columns=cols)

# --- MAIN APP LOGIC ---
try:
    with st.spinner('Fetching data from Snowflake...'):
        df = load_data()

    # Sidebar: Batch Selection
    batch_list = df['BATCH_ID'].unique()
    selected_batch = st.sidebar.selectbox("Select Batch ID", batch_list)

    # Filter data for selected batch
    batch_data = df[df['BATCH_ID'] == selected_batch]

    # --- KPI METRICS ROW ---
    st.subheader(f"📊 Batch Status: {selected_batch}")
    
    # Get latest status for this batch
    latest_status = batch_data.iloc[-1]['QUALITY_STATUS']
    avg_ph = batch_data['AVG_PH'].mean()
    max_temp = batch_data['MAX_TEMP_REACHED'].max()

    col1, col2, col3 = st.columns(3)
    col1.metric("Quality Status", latest_status, delta_color="inverse" if latest_status != 'OPTIMAL' else "normal")
    col2.metric("Average pH", f"{avg_ph:.2f}", "Target: 7.2")
    col3.metric("Max Temp Reached", f"{max_temp:.2f} °C", "Limit: 38.0 °C")

    # --- CHARTS ROW ---
    st.subheader("📈 Process Trends (Hourly)")
    
    # Temperature Chart
    fig_temp = px.line(
        batch_data, 
        x='PROCESS_HOUR', 
        y='AVG_TEMP', 
        title='Temperature Evolution (°C)',
        markers=True,
        template="plotly_white"
    )
    # Add a red line for the limit
    fig_temp.add_hline(y=37.5, line_dash="dash", line_color="orange", annotation_text="Warning Limit")
    fig_temp.add_hline(y=38.0, line_dash="dash", line_color="red", annotation_text="Critical Limit")
    
    st.plotly_chart(fig_temp, use_container_width=True)

    # pH Chart
    fig_ph = px.line(
        batch_data, 
        x='PROCESS_HOUR', 
        y='AVG_PH', 
        title='pH Evolution',
        markers=True,
        color_discrete_sequence=['green'],
        template="plotly_white"
    )
    st.plotly_chart(fig_ph, use_container_width=True)

    # --- RAW DATA TABLE ---
    with st.expander("📂 View Raw Aggregated Data"):
        st.dataframe(batch_data)

except Exception as e:
    st.error(f"Error connecting to Snowflake: {e}")