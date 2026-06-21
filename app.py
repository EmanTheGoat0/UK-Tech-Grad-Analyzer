import streamlit as st
import pandas as pd
import plotly.express as px

# --- PAGE CONFIG ---
st.set_page_config(page_title="UK Tech Grad Market Analyzer", layout="wide")
st.title("🇬🇧 UK Tech Grad Market Analyzer")
st.markdown("Automated Multi-Source ETL pipeline tracking entry-level roles across **Gradcracker, LinkedIn, and Bright Network**.")

# --- LOAD DATA ---
try:
    df = pd.read_csv("uk_grad_market_data.csv")
except FileNotFoundError:
    st.error("Data not found. Please run scraper.py first!")
    st.stop()

# --- TRANSFORM DATA ---
# Split the skills and associate them with their platform
all_skills = df.assign(Skill=df['Skills_Found'].str.split(', ')).explode('Skill')
all_skills = all_skills[all_skills['Skill'] != 'None']

# Count skills grouped by Platform
skill_counts = all_skills.groupby(['Platform', 'Skill']).size().reset_index(name='Count')

# --- UI LAYOUT ---
col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("🔥 High-Demand Skills by Platform")
    if not skill_counts.empty:
        # Create a visually striking stacked bar chart
        fig = px.bar(skill_counts, x='Skill', y='Count', color='Platform', 
                     barmode='stack', color_discrete_sequence=px.colors.qualitative.Pastel)
        fig.update_layout(xaxis={'categoryorder':'total descending'}) # Sort tallest to shortest
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning("No target skills found in the current job postings.")

with col2:
    st.subheader("🗄️ Aggregated Job Board")
    
    # Add a dropdown to filter the table by platform
    platform_filter = st.selectbox("Filter by Platform:", ["All"] + list(df['Platform'].unique()))
    
    if platform_filter != "All":
        display_df = df[df['Platform'] == platform_filter]
    else:
        display_df = df
        
    st.dataframe(display_df[['Role', 'Company', 'Platform', 'Skills_Found']], height=400, hide_index=True)