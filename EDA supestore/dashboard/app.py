import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np

# Set page config
st.set_page_config(page_title="Superstore Analytics", page_icon="📊", layout="wide")

# Custom CSS
st.markdown("""
<style>
    .main {
        background-color: #f5f5f5;
    }
    .stMetric {
        background-color: white;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 2px 2px 10px rgba(0,0,0,0.1);
    }
</style>
""", unsafe_allow_html=True)

import os

st.write("🔄 System initializing...")

# Load Data
@st.cache_data
def load_data():
    # Construct robust path regardless of CWD
    script_dir = os.path.dirname(os.path.abspath(__file__))
    data_path = os.path.join(script_dir, '../data/superstore_data.csv')
    
    if not os.path.exists(data_path):
        st.error(f"Data file not found at: {data_path}")
        return pd.DataFrame()

    df = pd.read_csv(data_path)
    
    # Fix dates
    def excel_date_to_datetime(serial):
        try:
            return pd.to_datetime(pd.to_datetime('1899-12-30') + pd.to_timedelta(serial, unit='D'))
        except:
            return pd.to_datetime(serial)
    
    df['Order Date'] = df['Order Date'].apply(excel_date_to_datetime)
    df['Ship Date'] = df['Ship Date'].apply(excel_date_to_datetime)
    df['Year'] = df['Order Date'].dt.year
    df['Month'] = df['Order Date'].dt.month_name()
    return df

try:
    df = load_data()
except Exception as e:
    st.error(f"Error loading data: {e}")
    st.stop()

# Sidebar
st.sidebar.header("Navigation")
page = st.sidebar.radio("Go to", ["Overview", "Expert Insights"])

st.sidebar.header("Filter Data")
selected_year = st.sidebar.multiselect("Select Year", df['Year'].unique(), default=df['Year'].unique())
selected_region = st.sidebar.multiselect("Select Region", df['Region'].unique(), default=df['Region'].unique())
selected_category = st.sidebar.multiselect("Select Category", df['Category'].unique(), default=df['Category'].unique())

# Filter logic
filtered_df = df[
    (df['Year'].isin(selected_year)) &
    (df['Region'].isin(selected_region)) &
    (df['Category'].isin(selected_category))
]

if page == "Overview":
    # Title
    st.title("🚀 Superstore Business Performance Dashboard")
    st.markdown("### Interactive Overview of Sales & Profitability")

    # KPIs
    col1, col2, col3, col4 = st.columns(4)
    total_sales = filtered_df['Sales'].sum()
    total_profit = filtered_df['Profit'].sum()
    avg_discount = filtered_df['Discount'].mean() * 100
    profit_margin = (total_profit / total_sales) * 100 if total_sales > 0 else 0

    col1.metric("Total Sales", f"${total_sales:,.0f}")
    col2.metric("Total Profit", f"${total_profit:,.0f}")
    col3.metric("Avg Discount", f"{avg_discount:.2f}%")
    col4.metric("Profit Margin", f"{profit_margin:.2f}%", delta_color="normal" if profit_margin > 10 else "inverse")

    st.markdown("---")

    # Charts
    col_chart1, col_chart2 = st.columns(2)

    with col_chart1:
        st.subheader("Sales vs Profit Over Time")
        monthly_data = filtered_df.groupby(pd.Grouper(key='Order Date', freq='M'))[['Sales', 'Profit']].sum().reset_index()
        fig1 = go.Figure()
        fig1.add_trace(go.Scatter(x=monthly_data['Order Date'], y=monthly_data['Sales'], name='Sales', line=dict(color='blue')))
        fig1.add_trace(go.Scatter(x=monthly_data['Order Date'], y=monthly_data['Profit'], name='Profit', line=dict(color='green')))
        fig1.update_layout(template="plotly_white", hovermode="x unified")
        st.plotly_chart(fig1, use_container_width=True)

    with col_chart2:
        st.subheader("Category Performance")
        cat_df = filtered_df.groupby('Sub-Category')[['Sales', 'Profit']].sum().reset_index().sort_values('Sales', ascending=False)
        fig2 = px.bar(cat_df, x='Sub-Category', y=['Sales', 'Profit'], barmode='group', template="plotly_white")
        st.plotly_chart(fig2, use_container_width=True)

    # Map
    st.subheader("Geographic Sales Distribution")
    state_sales = filtered_df.groupby('State')['Sales'].sum().reset_index()
    fig3 = px.choropleth(state_sales, 
                        locations='State', 
                        locationmode="USA-states", 
                        scope="usa",
                        color='Sales',
                        color_continuous_scale="Viridis",
                        title='Sales by State')
    fig3.update_layout(template="plotly_white")
    st.plotly_chart(fig3, use_container_width=True)

    # Data Table
    with st.expander("View Raw Data"):
        st.dataframe(filtered_df)

elif page == "Expert Insights":
    st.title("🧠 Expert Insights")
    st.markdown("Advanced analytics powered by Machine Learning techniques.")
    
    st.subheader("1. Customer Segmentation (RFM)")
    st.info("We analyze customers based on Recency (Days since last order), Frequency (Total orders), and Monetary (Total spend).")
    
    # Calculate RFM on the fly
    if not filtered_df.empty:
        snapshot_date = filtered_df['Order Date'].max() + pd.Timedelta(days=1)
        rfm = filtered_df.groupby('Customer Name').agg({
            'Order Date': lambda x: (snapshot_date - x.max()).days,
            'Order ID': 'count',
            'Sales': 'sum'
        }).rename(columns={'Order Date': 'Recency', 'Order ID': 'Frequency', 'Sales': 'Monetary'})
        
        # Simple clustering (Quintiles)
        rfm['R_Score'] = pd.qcut(rfm['Recency'], 5, labels=[5, 4, 3, 2, 1])
        rfm['F_Score'] = pd.qcut(rfm['Frequency'].rank(method='first'), 5, labels=[1, 2, 3, 4, 5]) 
        rfm['M_Score'] = pd.qcut(rfm['Monetary'], 5, labels=[1, 2, 3, 4, 5])
        
        rfm['RFM_Segment'] = rfm['R_Score'].astype(str) + rfm['F_Score'].astype(str) + rfm['M_Score'].astype(str)
        rfm['Score'] = rfm[['R_Score', 'F_Score', 'M_Score']].sum(axis=1)
        
        def segment_customer(score):
            if score >= 13: return 'Gold'
            elif score >= 9: return 'Silver'
            else: return 'Bronze'
            
        rfm['Customer_Level'] = rfm['Score'].apply(segment_customer)
        
        col_rfm1, col_rfm2 = st.columns([2, 1])
        
        with col_rfm1:
            fig_rfm = px.scatter(rfm, x='Recency', y='Frequency', size='Monetary', color='Customer_Level',
                                hover_data=['Monetary'], title="Customer Segments Profile",
                                color_discrete_map={'Gold': 'gold', 'Silver': 'silver', 'Bronze': '#cd7f32'})
            st.plotly_chart(fig_rfm, use_container_width=True)
            
        with col_rfm2:
            st.write("### Segment Stats")
            st.dataframe(rfm['Customer_Level'].value_counts())
            
    else:
        st.warning("Not enough data for RFM Analysis.")

    st.subheader("2. Market Basket Insights")
    st.info("Top product associations based on purchase history.")
    
    # Simple Association (Counts of co-occurrence in Order ID)
    # This is a light version of Apriori for dashboard performance
    orders = filtered_df.groupby('Order ID')['Sub-Category'].unique()
    pairs = []
    for items in orders:
        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                pairs.append(tuple(sorted((items[i], items[j]))))
                
    if pairs:
        from collections import Counter
        pair_counts = Counter(pairs)
        common_pairs = pair_counts.most_common(10)
        
        pair_df = pd.DataFrame(common_pairs, columns=['Product Pair', 'Frequency'])
        pair_df['Product A'] = pair_df['Product Pair'].apply(lambda x: x[0])
        pair_df['Product B'] = pair_df['Product Pair'].apply(lambda x: x[1])
        
        fig_mba = px.bar(pair_df, y='Product Pair', x='Frequency', orientation='h', title="Top Co-Purchased Categories")
        st.plotly_chart(fig_mba, use_container_width=True)
    else:
        st.write("No associations found.")
