"""
Streamlit UI for Agent-Based Energy Management System
Run with: streamlit run app.py
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

# Page config
st.set_page_config(
    page_title="Energy Management Assistant",
    page_icon="⚡",
    layout="wide"
)

# ============================================================
# DATA LOADING
# ============================================================

@st.cache_data
def load_data():
    # Consumption data
    consumption_data = {
        'Date': ['2025-08-01', '2025-08-01', '2025-08-02', '2025-08-02'],
        'Region': ['North', 'South', 'North', 'South'],
        'Demand_MW': [1200, 950, 1300, 980],
        'Supply_MW': [1180, 930, 1290, 950]
    }
    df_consumption = pd.DataFrame(consumption_data)
    df_consumption['Gap_MW'] = df_consumption['Supply_MW'] - df_consumption['Demand_MW']
    
    # Outage data
    outage_data = {
        'Date': ['2025-08-01', '2025-08-01', '2025-08-02'],
        'Region': ['North', 'South', 'North'],
        'Report_Text': [
            'Transformer failure at substation-3, 2 hours',
            'Power cut due to heavy rain, 1 hour',
            'Line maintenance caused 3-hour disruption'
        ]
    }
    df_outages = pd.DataFrame(outage_data)
    
    return df_consumption, df_outages

df_consumption, df_outages = load_data()

# ============================================================
# ANALYSIS FUNCTIONS
# ============================================================

def get_peak_demand():
    peak_row = df_consumption.loc[df_consumption['Demand_MW'].idxmax()]
    return peak_row

def analyze_outages():
    import re
    def extract_hours(text):
        match = re.search(r'(\d+)\s*hour', text.lower())
        return int(match.group(1)) if match else 0
    
    df_outages['Hours'] = df_outages['Report_Text'].apply(extract_hours)
    summary = df_outages.groupby('Region').agg({
        'Report_Text': 'count',
        'Hours': 'sum'
    }).rename(columns={'Report_Text': 'Outage_Count', 'Hours': 'Total_Hours'})
    return summary

def get_recommendations():
    peak_row = get_peak_demand()
    total_deficit = (df_consumption['Demand_MW'] - df_consumption['Supply_MW']).sum()
    
    recs = f"""
**1. CAPACITY PLANNING**
- Peak demand: **{peak_row['Demand_MW']} MW** in {peak_row['Region']} on {peak_row['Date']}
- Recommended reserve: **{int(peak_row['Demand_MW'] * 0.15)} MW** (15% buffer)

**2. INFRASTRUCTURE PRIORITY**
- Total system deficit: **{total_deficit} MW**
- Focus on regions with consistent deficits

**3. OPERATIONAL IMPROVEMENTS**
- Implement predictive maintenance
- Enhance weather resilience
- Load balancing during peak hours
"""
    return recs

# ============================================================
# UI LAYOUT
# ============================================================

# Header
st.title("⚡ Agent-Based Energy Management Assistant")
st.markdown("### AI-Powered Power Demand & Supply Analysis")
st.markdown("---")

# Sidebar
with st.sidebar:
    st.header("🎯 Quick Actions")
    
    analysis_type = st.radio(
        "Select Analysis",
        ["Overview", "Peak Analysis", "Outage Reports", "Supply-Demand Gap", "AI Chat"]
    )
    
    st.markdown("---")
    st.markdown("### 📊 Data Summary")
    st.metric("Total Records", len(df_consumption))
    st.metric("Regions", df_consumption['Region'].nunique())
    st.metric("Total Outages", len(df_outages))

# Main content area
if analysis_type == "Overview":
    st.header("📈 System Overview")
    
    col1, col2, col3, col4 = st.columns(4)
    
    peak = get_peak_demand()
    avg_demand = df_consumption['Demand_MW'].mean()
    total_deficit = (df_consumption['Demand_MW'] - df_consumption['Supply_MW']).sum()
    total_outages = len(df_outages)
    
    col1.metric("Peak Demand", f"{peak['Demand_MW']} MW", f"{peak['Region']}")
    col2.metric("Avg Demand", f"{avg_demand:.0f} MW")
    col3.metric("Total Deficit", f"{total_deficit} MW", delta_color="inverse")
    col4.metric("Total Outages", total_outages)
    
    st.markdown("---")
    
    # Visualizations
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Demand vs Supply Trend")
        fig = go.Figure()
        
        for region in df_consumption['Region'].unique():
            region_data = df_consumption[df_consumption['Region'] == region]
            fig.add_trace(go.Scatter(
                x=region_data['Date'],
                y=region_data['Demand_MW'],
                mode='lines+markers',
                name=f'{region} Demand',
                line=dict(width=2)
            ))
            fig.add_trace(go.Scatter(
                x=region_data['Date'],
                y=region_data['Supply_MW'],
                mode='lines+markers',
                name=f'{region} Supply',
                line=dict(dash='dash', width=2)
            ))
        
        fig.update_layout(
            xaxis_title="Date",
            yaxis_title="Power (MW)",
            hovermode='x unified',
            height=400
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Regional Demand Distribution")
        region_totals = df_consumption.groupby('Region')['Demand_MW'].sum()
        fig = px.pie(
            values=region_totals.values,
            names=region_totals.index,
            title="Total Demand by Region"
        )
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)

elif analysis_type == "Peak Analysis":
    st.header("🔝 Peak Demand Analysis")
    
    peak = get_peak_demand()
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.success(f"""
        **Peak Demand Identified:**
        - **Date:** {peak['Date']}
        - **Region:** {peak['Region']}
        - **Demand:** {peak['Demand_MW']} MW
        - **Supply:** {peak['Supply_MW']} MW
        - **Gap:** {peak['Gap_MW']} MW
        """)
        
        # Bar chart
        fig = px.bar(
            df_consumption,
            x='Date',
            y='Demand_MW',
            color='Region',
            barmode='group',
            title="Demand Comparison Across Dates and Regions"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.info("**Insights:**")
        st.write(f"- Peak occurred on {peak['Date']}")
        st.write(f"- {peak['Region']} region shows highest demand")
        st.write(f"- Recommend {int(peak['Demand_MW'] * 0.15)} MW reserve capacity")
        
        st.markdown("---")
        st.dataframe(df_consumption, use_container_width=True)

elif analysis_type == "Outage Reports":
    st.header("⚠️ Outage Analysis")
    
    outage_summary = analyze_outages()
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Outage Summary by Region")
        st.dataframe(outage_summary, use_container_width=True)
        
        # Outage count chart
        fig = px.bar(
            outage_summary.reset_index(),
            x='Region',
            y='Outage_Count',
            title="Number of Outages by Region",
            color='Region'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Total Outage Hours")
        fig = px.bar(
            outage_summary.reset_index(),
            x='Region',
            y='Total_Hours',
            title="Total Downtime Hours by Region",
            color='Region'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    st.subheader("Detailed Outage Reports")
    st.dataframe(df_outages, use_container_width=True)

elif analysis_type == "Supply-Demand Gap":
    st.header("⚖️ Supply-Demand Gap Analysis")
    
    gap_df = df_consumption.copy()
    gap_df['Status'] = gap_df['Gap_MW'].apply(lambda x: 'Surplus' if x > 0 else 'Deficit')
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Gap visualization
        fig = px.bar(
            gap_df,
            x='Date',
            y='Gap_MW',
            color='Region',
            barmode='group',
            title="Supply-Demand Gap (Negative = Deficit)",
            color_discrete_map={'North': '#ff4b4b', 'South': '#0068c9'}
        )
        fig.add_hline(y=0, line_dash="dash", line_color="gray")
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Gap Analysis Table")
        st.dataframe(
            gap_df[['Date', 'Region', 'Demand_MW', 'Supply_MW', 'Gap_MW', 'Status']],
            use_container_width=True
        )
    
    # Critical regions
    critical = gap_df[gap_df['Gap_MW'] < 0]
    if not critical.empty:
        st.error("**⚠️ Critical Regions with Deficit:**")
        for _, row in critical.iterrows():
            st.write(f"- {row['Date']} | {row['Region']}: **{abs(row['Gap_MW'])} MW deficit**")
    else:
        st.success("✅ All regions have adequate supply!")

elif analysis_type == "AI Chat":
    st.header("💬 AI Assistant Chat")
    
    st.info("""
    Ask questions about the power system data. Examples:
    - "What was the peak demand?"
    - "Summarize outages by region"
    - "Which regions have supply deficit?"
    - "Give me recommendations"
    """)
    
    # Predefined queries
    quick_query = st.selectbox(
        "Quick Questions:",
        [
            "Select a question...",
            "What was peak demand?",
            "Summarize outages by region",
            "Show supply-demand gap",
            "Which regions are critical?",
            "Give recommendations"
        ]
    )
    
    user_input = st.text_input("Or type your own question:")
    
    if st.button("Ask") or (quick_query != "Select a question..."):
        query = user_input if user_input else quick_query
        
        with st.spinner("Analyzing..."):
            # Simple rule-based responses
            if 'peak' in query.lower():
                peak = get_peak_demand()
                st.success(f"Peak demand observed on {peak['Date']} in {peak['Region']} region with {peak['Demand_MW']} MW")
            
            elif 'outage' in query.lower() and 'region' in query.lower():
                summary = analyze_outages()
                st.success("**Outage Summary:**")
                for region, data in summary.iterrows():
                    st.write(f"- **{region}:** {data['Outage_Count']} outages, {data['Total_Hours']} hours")
            
            elif 'gap' in query.lower() or 'deficit' in query.lower():
                st.success("**Supply-Demand Gap:**")
                for _, row in df_consumption.iterrows():
                    status = "Deficit" if row['Gap_MW'] < 0 else "Surplus"
                    st.write(f"- {row['Date']} | {row['Region']}: {row['Gap_MW']} MW ({status})")
            
            elif 'critical' in query.lower():
                critical = df_consumption[df_consumption['Gap_MW'] < 0]
                if not critical.empty:
                    st.warning("**Critical Regions:**")
                    for _, row in critical.iterrows():
                        st.write(f"- {row['Date']} | {row['Region']}: {abs(row['Gap_MW'])} MW deficit")
                else:
                    st.success("No critical regions found!")
            
            elif 'recommend' in query.lower():
                st.success(get_recommendations())
            
            else:
                st.warning("I can help with: peak demand, outages, supply-demand gap, critical regions, or recommendations")

# Footer
st.markdown("---")
st.markdown("**🎓 Capstone Project 12** | Agent-Based Energy Management System")