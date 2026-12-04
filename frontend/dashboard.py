from pathlib import Path
import pandas as pd
import streamlit as st
import plotly.express as px

st.set_page_config(page_title="Construction Safety Intelligence", layout="wide")
st.title("Industrial Construction Safety Intelligence")
st.caption("Research prototype • synthetic telemetry • not a certified safety system")
telemetry_path = Path("data/sample/telemetry.csv")
events_path = Path("results/events/video_events.csv")
if not telemetry_path.exists():
    st.info("Generate demo telemetry first: python scripts/generate_demo_data.py")
else:
    df = pd.read_csv(telemetry_path)
    c1,c2,c3 = st.columns(3)
    c1.metric("Telemetry samples", len(df))
    c2.metric("Equipment ACTIVE samples", int((df.equipment_state=="ACTIVE").sum()))
    c3.metric("Data source", "SYNTHETIC")
    st.subheader("Illustrative telemetry trends")
    for col in ["pressure_kpa","temperature_c","gas_ppm","vibration_mm_s"]:
        st.plotly_chart(px.line(df, x="sample_id", y=col, title=col.replace("_"," ").title()),
                        use_container_width=True)
if events_path.exists():
    st.subheader("Video-derived zone events")
    events = pd.read_csv(events_path)
    st.dataframe(events, use_container_width=True)
else:
    st.info("No video event log yet. Run the video monitor on a permitted sample clip.")
