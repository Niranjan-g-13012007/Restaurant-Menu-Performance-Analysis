import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import os
from datetime import datetime, timedelta

# Set page configuration for professional look
st.set_page_config(page_title="Menu Performance", page_icon="🍔", layout="wide")

# Apply custom CSS styling for coloring and typography
st.markdown("""
    <style>
    .main {
        background-color: #0e1117;
    }
    .stMetric > div > div > div {
        color: #fca311;
        font-weight: bold;
    }
    h1, h2, h3, h4 {
        color: #fca311 !important;
        font-family: 'Arial', sans-serif;
    }
    .block-container {
        padding-top: 2rem;
    }
    </style>
    """, unsafe_allow_html=True)

DATA_PATH = "data.csv"

def generate_dataset():
    """Generates synthetic dataset if CSV not found."""
    np.random.seed(42)
    categories = {
        'Fast Food': [('Burger', 8.5, 3.0), ('Pizza', 12.0, 4.0), ('Fries', 4.0, 1.0), ('Hot Dog', 5.5, 2.0)],
        'Beverages': [('Cola', 2.0, 0.5), ('Coffee', 3.5, 0.8), ('Tea', 2.5, 0.5), ('Milkshake', 5.0, 1.5)],
        'Desserts': [('Ice Cream', 4.5, 1.2), ('Cake', 6.0, 2.0), ('Brownie', 5.0, 1.5)],
        'Main Course': [('Steak', 25.0, 12.0), ('Pasta', 14.0, 4.5), ('Salad', 9.0, 3.0), ('Grilled Chicken', 16.0, 6.0)]
    }
    
    data = []
    start_date = datetime.now() - timedelta(days=365)
    
    # generate robust 500 rows 
    for _ in range(500): 
        cat = np.random.choice(list(categories.keys()))
        item = categories[cat][np.random.choice(len(categories[cat]))]
        item_name, price, cost = item
        qty = np.random.randint(1, 20)
        date = start_date + timedelta(days=np.random.randint(0, 365))
        data.append([item_name, cat, price, cost, qty, date.strftime('%Y-%m-%d')])
        
    df = pd.DataFrame(data, columns=['item_name', 'category', 'price', 'cost', 'quantity_sold', 'date'])
    df.to_csv(DATA_PATH, index=False)
    return df

@st.cache_data
def load_data():
    """Loads and processes data, calculates revenue and profit."""
    if not os.path.exists(DATA_PATH):
        generate_dataset()
    df = pd.read_csv(DATA_PATH)
    
    # Data Cleaning (drop missing values if any)
    df = df.dropna()
    
    # Formatting
    df['date'] = pd.to_datetime(df['date'])
    
    # Calculate key metrics
    df['revenue'] = df['price'] * df['quantity_sold']
    df['profit'] = (df['price'] - df['cost']) * df['quantity_sold']
    return df

def classify_menu(df):
    """Classifies items into Star, Plowhorse, Puzzle, and Dog."""
    # Group by item to summarize aggregate totals
    item_df = df.groupby(['item_name', 'category']).agg(
        total_quantity=('quantity_sold', 'sum'),
        total_revenue=('revenue', 'sum'),
        total_profit=('profit', 'sum')
    ).reset_index()

    # Calculate thresholds
    avg_qty = item_df['total_quantity'].mean()
    avg_profit = item_df['total_profit'].mean()

    def apply_classification(row):
        if row['total_profit'] >= avg_profit and row['total_quantity'] >= avg_qty:
            return 'Star'
        elif row['total_profit'] < avg_profit and row['total_quantity'] >= avg_qty:
            return 'Plowhorse'
        elif row['total_profit'] >= avg_profit and row['total_quantity'] < avg_qty:
            return 'Puzzle'
        else:
            return 'Dog'

    item_df['classification'] = item_df.apply(apply_classification, axis=1)
    return item_df, avg_qty, avg_profit

def main():
    st.title("🍔 Restaurant Menu Performance Analysis")
    st.markdown("Analyze your restaurant's performance using **Menu Engineering** principles.")

    # Load Data
    df = load_data()

    # Sidebar Options
    st.sidebar.header("⚙️ Settings & Filters")
    
    # Ensure button exists as requested (triggers rerender)
    run_analysis = st.sidebar.button("🚀 Run Analysis")
    
    # Category Filter
    all_categories = df['category'].unique().tolist()
    selected_categories = st.sidebar.multiselect("Select Categories", all_categories, default=all_categories)
    
    # Date Filter
    min_date = df['date'].min().date()
    max_date = df['date'].max().date()
    start_date, end_date = st.sidebar.date_input("Select Date Range", [min_date, max_date], min_value=min_date, max_value=max_date)

    # Analysis Type Selection
    analysis_type = st.sidebar.radio("View Selection", ["Overview Dashboard", "Menu Engineering", "Detailed Insights", "Raw Data View"])
    
    # Filter Original Dataset based on selection
    mask = (df['date'].dt.date >= start_date) & (df['date'].dt.date <= end_date) & (df['category'].isin(selected_categories))
    filtered_df = df.loc[mask]
    
    if filtered_df.empty:
        st.warning("No data available for the selected filters. Please adjust your criteria.")
        return

    # Engineer Menu classification
    item_df, avg_qty, avg_profit = classify_menu(filtered_df)

    if analysis_type == "Overview Dashboard":
        st.header("📊 Overview Dashboard")
        
        # KPI Cards (Extremely important as requested)
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("💰 Total Revenue", f"${filtered_df['revenue'].sum():,.2f}")
        with col2:
            st.metric("📈 Total Profit", f"${filtered_df['profit'].sum():,.2f}")
        with col3:
            st.metric("🛒 Total Items Sold", f"{filtered_df['quantity_sold'].sum():,}")
            
        st.divider()
        
        # Visualizations (Plotly)
        col1, col2 = st.columns(2)
        
        with col1:
            # Top 10 Selling Items (Bar Chart)
            top_selling = item_df.sort_values('total_quantity', ascending=False).head(10)
            fig_qty = px.bar(top_selling, x='total_quantity', y='item_name', orientation='h', 
                             title='Top 10 Selling Items', color='total_quantity', color_continuous_scale='Blues')
            fig_qty.update_layout(yaxis={'categoryorder':'total ascending'}, template='plotly_dark')
            st.plotly_chart(fig_qty, use_container_width=True)
            
        with col2:
            # Top 10 Most Profitable Items (Bar Chart)
            top_profit = item_df.sort_values('total_profit', ascending=False).head(10)
            fig_profit = px.bar(top_profit, x='total_profit', y='item_name', orientation='h', 
                                title='Top 10 Most Profitable Items', color='total_profit', color_continuous_scale='Greens')
            fig_profit.update_layout(yaxis={'categoryorder':'total ascending'}, template='plotly_dark')
            st.plotly_chart(fig_profit, use_container_width=True)
            
        col3, col4 = st.columns(2)
        
        with col3:
            # Category-wise Revenue (Pie Chart)
            cat_rev = filtered_df.groupby('category')['revenue'].sum().reset_index()
            fig_pie = px.pie(cat_rev, values='revenue', names='category', 
                             title='Category-wise Revenue', hole=0.4, color_discrete_sequence=px.colors.qualitative.Pastel)
            fig_pie.update_layout(template='plotly_dark')
            st.plotly_chart(fig_pie, use_container_width=True)
            
        with col4:
            # Monthly Sales Trend (Line Chart)
            monthly_sales = filtered_df.groupby(filtered_df['date'].dt.to_period('M'))['revenue'].sum().reset_index()
            monthly_sales['date'] = monthly_sales['date'].dt.to_timestamp()
            fig_trend = px.line(monthly_sales, x='date', y='revenue', 
                                title='Monthly Sales Trend', markers=True, line_shape='spline')
            fig_trend.update_traces(line_color='#fca311', line_width=3, marker_size=8)
            fig_trend.update_layout(template='plotly_dark')
            st.plotly_chart(fig_trend, use_container_width=True)

    elif analysis_type == "Menu Engineering":
        st.header("🧠 Menu Engineering Matrix")
        st.markdown('''
        * **Star**: High Profit, High Sales 
        * **Plowhorse**: Low Profit, High Sales 
        * **Puzzle**: High Profit, Low Sales 
        * **Dog**: Low Profit, Low Sales 
        ''')
        
        # Quadrant Scatter Plot
        fig_scatter = px.scatter(item_df, x='total_quantity', y='total_profit', color='classification', 
                                 hover_name='item_name', size='total_revenue', 
                                 title='Menu Engineering Matrix Mapping', 
                                 color_discrete_map={'Star': '#28a745', 'Plowhorse': '#007bff', 'Puzzle': '#fd7e14', 'Dog': '#dc3545'})
        
        fig_scatter.add_vline(x=avg_qty, line_width=2, line_dash='dash', line_color='gray')
        fig_scatter.add_hline(y=avg_profit, line_width=2, line_dash='dash', line_color='gray')
        fig_scatter.update_layout(template='plotly_dark')
        st.plotly_chart(fig_scatter, use_container_width=True)
        
        # Classification Count Visualization (Bar Chart)
        class_count = item_df['classification'].value_counts().reindex(['Star', 'Plowhorse', 'Puzzle', 'Dog']).fillna(0).reset_index()
        class_count.columns = ['Classification', 'Count']
        fig_class = px.bar(class_count, x='Classification', y='Count', color='Classification', 
                           title='Number of Items per Engineering Classification',
                           color_discrete_map={'Star': '#28a745', 'Plowhorse': '#007bff', 'Puzzle': '#fd7e14', 'Dog': '#dc3545'})
        fig_class.update_layout(template='plotly_dark')
        st.plotly_chart(fig_class, use_container_width=True)

    elif analysis_type == "Detailed Insights":
        st.header("💡 Business Insights & Actionable Recommendations")
        
        stars = item_df[item_df['classification'] == 'Star']['item_name'].tolist()
        plowhorses = item_df[item_df['classification'] == 'Plowhorse']['item_name'].tolist()
        puzzles = item_df[item_df['classification'] == 'Puzzle']['item_name'].tolist()
        dogs = item_df[item_df['classification'] == 'Dog']['item_name'].tolist()
        
        c1, c2 = st.columns(2)
        with c1:
            st.subheader("🌟 Stars (Best Performers)")
            st.success(f"**Items:** {', '.join(stars) if stars else 'None'}")
            st.write("**Recommendation:** Promote heavily! Maintain strict quality control, ensure highly visible placement on the menu, and push on social media.")
            
            st.subheader("🧩 Puzzles (High Profit, Low Sales)")
            st.info(f"**Items:** {', '.join(puzzles) if puzzles else 'None'}")
            st.write("**Recommendation:** Reposition on the physical menu, rename to sound more appealing, or have staff explicitly recommend them.")
            
        with c2:
            st.subheader("🐴 Plowhorses (High Sales, Low Profit)")
            st.warning(f"**Items:** {', '.join(plowhorses) if plowhorses else 'None'}")
            st.write("**Recommendation:** Try raising prices slightly, pair with high-margin items, or subtly reduce portion sizes / ingredient costs.")
            
            st.subheader("🐶 Dogs (Lowest Performers)")
            st.error(f"**Items:** {', '.join(dogs) if dogs else 'None'}")
            st.write("**Recommendation:** Target for removal. Re-evaluate their necessity. Consider dropping them from the menu completely unless they cater to a specific regular.")
        
        st.divider()
        st.subheader("📉 Least Performing Items (Lowest Absolute Revenue)")
        least_performing = item_df.sort_values('total_revenue').head(5)
        # Highlight in red via dataframe styling
        def highlight_dogs(s):
            return ['background-color: #5c1818' if v == 'Dog' else '' for v in s]
        
        st.dataframe(least_performing[['item_name', 'category', 'total_revenue', 'total_profit', 'classification']].style.apply(highlight_dogs, subset=['classification']), use_container_width=True)

    elif analysis_type == "Raw Data View":
        st.header("📋 Filtered Dataset Explorer")
        st.write("Browse the processed raw dataset. Click on column headers to sort.")
        
        # Display subset data
        st.dataframe(filtered_df, use_container_width=True)
        
        # CSV Exporter
        csv = filtered_df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Download Filtered Data as CSV",
            data=csv,
            file_name='menu_performance_data.csv',
            mime='text/csv',
        )

if __name__ == '__main__':
    main()
