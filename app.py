import streamlit as st 
import pandas as pd 
import plotly.express as px 
from sqlalchemy import create_engine, text 
from sqlalchemy.engine import URL 
 
st.set_page_config(page_title="Earthquake Monitoring", page_icon="🌍", layout="wide") 
st.title("🌍 Global Earthquake Monitoring Dashboard") 
st.caption("Pipeline: USGS API → PySpark (Google Colab) → Supabase PostgreSQL → Streamlit Cloud") 
 
@st.cache_resource 
def get_engine(): 
    cfg = st.secrets["database"] 
    url = URL.create( 
        drivername="postgresql+psycopg2", 
        username=cfg["user"], 
        password=cfg["password"], 
        host=cfg["host"], 
        port=int(cfg["port"]), 
        database=cfg["dbname"], 
        query={"sslmode": "require"}, 
    ) 
    return create_engine(url, pool_pre_ping=True) 
 
@st.cache_data(ttl=60) 
def load_data(): 
    engine = get_engine() 
    with engine.connect() as conn: 
        df_clean = pd.read_sql( 
            text("SELECT * FROM public.earthquakes_clean ORDER BY event_time DESC"), 
            conn, 
        ) 
        df_summary = pd.read_sql( 
            text("SELECT * FROM public.earthquakes_summary ORDER BY total_events DESC"), 
            conn, 
        ) 
    return df_clean, df_summary 
 
if st.button("🔄 Refresh Data from Supabase"): 
    st.cache_data.clear() 
 
df_clean, df_summary = load_data() 
 
# Filter sidebar 
