"""
Agent-Based Energy Demand and Supply Management System
Capstone Project 12
"""

import pandas as pd
import warnings
warnings.filterwarnings('ignore')

print("\n" + "="*70)
print("⚡ AGENT-BASED ENERGY MANAGEMENT SYSTEM")
print("="*70 + "\n")

# ============================================================
# LOAD DATA
# ============================================================

print("📂 Loading datasets...")

try:
    df_consumption = pd.read_csv('data/consumption.csv')
    df_outages = pd.read_csv('data/outages.csv')
    print("✅ Data loaded successfully!\n")
except FileNotFoundError:
    print("❌ Error: Data files not found. Please create data/ folder with CSV files.")
    exit()

# Calculate gap
df_consumption['Gap_MW'] = df_consumption['Supply_MW'] - df_consumption['Demand_MW']

# ============================================================
# DATA AGENT TOOLS
# ============================================================

def get_peak_demand(query=""):
    """Find peak demand"""
    peak = df_consumption.loc[df_consumption['Demand_MW'].idxmax()]
    return f"✅ Peak demand: {peak['Demand_MW']} MW on {peak['Date']} in {peak['Region']} region"

def get_consumption_stats(query=""):
    """Get consumption statistics"""
    stats = df_consumption.groupby('Region').agg({
        'Demand_MW': ['mean', 'max', 'min'],
        'Supply_MW': ['mean', 'max', 'min']
    }).round(2)
    return f"📊 Regional Statistics:\n{stats.to_string()}"

def get_supply_demand_gap(query=""):
    """Calculate supply-demand gap"""
    result = df_consumption[['Date', 'Region', 'Demand_MW', 'Supply_MW', 'Gap_MW']].copy()
    result['Status'] = result['Gap_MW'].apply(lambda x: '⚠️ Deficit' if x < 0 else '✅ Surplus')
    return f"⚖️ Supply-Demand Analysis:\n{result.to_string(index=False)}"

# ============================================================
# ANALYSIS AGENT TOOLS
# ============================================================

def analyze_outages_by_region(query=""):
    """Summarize outages by region"""
    import re
    
    def extract_hours(text):
        match = re.search(r'(\d+)\s*hour', str(text).lower())
        return int(match.group(1)) if match else 0
    
    df_outages['Hours'] = df_outages['Report_Text'].apply(extract_hours)
    summary = df_outages.groupby('Region').agg({
        'Report_Text': 'count',
        'Hours': 'sum'
    }).rename(columns={'Report_Text': 'Count', 'Hours': 'Total_Hours'})
    
    output = "⚠️ Outage Summary by Region:\n"
    for region, row in summary.iterrows():
        output += f"  • {region}: {row['Count']} outages, {row['Total_Hours']} hours\n"
    
    return output

def identify_critical_regions(query=""):
    """Identify regions with deficits"""
    critical = df_consumption[df_consumption['Gap_MW'] < 0]
    
    if critical.empty:
        return "✅ All regions have adequate supply!"
    
    output = "🚨 Critical Regions (Demand > Supply):\n"
    for _, row in critical.iterrows():
        output += f"  • {row['Date']} - {row['Region']}: {abs(row['Gap_MW'])} MW deficit\n"
    
    return output

# ============================================================
# REPORT AGENT TOOLS
# ============================================================

def generate_recommendations(query=""):
    """Generate recommendations"""
    peak = df_consumption.loc[df_consumption['Demand_MW'].idxmax()]
    total_deficit = (df_consumption['Demand_MW'] - df_consumption['Supply_MW']).sum()
    
    import re
    def extract_hours(text):
        match = re.search(r'(\d+)\s*hour', str(text).lower())
        return int(match.group(1)) if match else 0
    
    df_outages['Hours'] = df_outages['Report_Text'].apply(extract_hours)
    outage_count = df_outages.groupby('Region').size()
    most_outages = outage_count.idxmax() if not outage_count.empty else "N/A"
    
    report = f"""
📋 POWER MANAGEMENT RECOMMENDATIONS
{'='*60}

1. CAPACITY PLANNING
   • Peak demand: {peak['Demand_MW']} MW in {peak['Region']} on {peak['Date']}
   • Recommended reserve: {int(peak['Demand_MW'] * 0.15)} MW (15% buffer)
   • Total system deficit: {total_deficit} MW

2. INFRASTRUCTURE PRIORITY
   • Focus on {most_outages} region (highest outage frequency)
   • Upgrade transformer capacity at critical substations
   • Strengthen transmission lines for weather resilience

3. OPERATIONAL IMPROVEMENTS
   • Implement predictive maintenance schedule
   • Deploy real-time monitoring systems
   • Establish load balancing protocols during peak hours

4. RISK MITIGATION
   • Weather-proof critical infrastructure
   • Maintain emergency backup capacity
   • Regular equipment health assessments
"""
    return report

def search_outage_reports(query=""):
    """Search outage reports"""
    output = "📄 Outage Reports:\n"
    for _, row in df_outages.iterrows():
        output += f"  • {row['Date']} - {row['Region']}: {row['Report_Text']}\n"
    return output

# ============================================================
# SIMPLE QUERY ROUTER
# ============================================================

def query_system(user_query):
    """Route queries to appropriate tools"""
    query_lower = user_query.lower()
    
    # Route based on keywords
    if 'peak' in query_lower and 'demand' in query_lower:
        return get_peak_demand()
    
    elif 'outage' in query_lower and 'region' in query_lower:
        return analyze_outages_by_region()
    
    elif ('supply' in query_lower and 'demand' in query_lower) or 'gap' in query_lower:
        return get_supply_demand_gap()
    
    elif 'critical' in query_lower or 'deficit' in query_lower:
        return identify_critical_regions()
    
    elif 'recommend' in query_lower:
        return generate_recommendations()
    
    elif 'outage' in query_lower and 'report' in query_lower:
        return search_outage_reports()
    
    elif 'stat' in query_lower or 'summary' in query_lower:
        return get_consumption_stats()
    
    else:
        return """
❓ Available queries:
  1. What was peak demand?
  2. Summarize outages by region
  3. Show supply-demand gap
  4. Which regions are critical?
  5. Give me recommendations
  6. Show outage reports
  7. Show consumption statistics
"""

# ============================================================
# RUN SAMPLE QUERIES
# ============================================================

print("\n" + "="*70)
print("🧪 RUNNING SAMPLE QUERIES")
print("="*70 + "\n")

sample_queries = [
    "What was peak demand?",
    "Summarize outages by region",
    "Show supply-demand gap",
    "Which regions are critical?",
    "Give me recommendations"
]

for i, query in enumerate(sample_queries, 1):
    print(f"\n{'─'*70}")
    print(f"Query {i}: {query}")
    print('─'*70)
    result = query_system(query)
    print(result)

print("\n" + "="*70)
print("✅ SYSTEM TEST COMPLETE")
print("="*70 + "\n")

# ============================================================
# INTERACTIVE MODE
# ============================================================

def interactive_mode():
    """Interactive query mode"""
    print("\n💬 INTERACTIVE MODE")
    print("Type your questions (or 'exit' to quit)\n")
    
    while True:
        user_input = input("🔌 Your query: ").strip()
        
        if user_input.lower() in ['exit', 'quit', 'q']:
            print("\n👋 Goodbye!")
            break
        
        if user_input:
            print("\n" + query_system(user_input) + "\n")
        else:
            print("Please enter a query.\n")

# Uncomment to enable interactive mode
# interactive_mode()