# Superstore Data Science Project

This project contains a comprehensive analysis of the Superstore dataset, including Exploratory Data Analysis (EDA), Time Series Forecasting, and an interactive Business Dashboard.

## 📂 Project Structure

- `data/`: Contains the processed `superstore_data.csv` (converted from XLS).
- `notebooks/`:
    - `1_eda_and_insights.ipynb`: Deep dive into sales trends, profitability, and customer segments.
    - `2_sales_forecasting.ipynb`: Time series modeling (Holt-Winters) to predict future sales.
- `dashboard/`:
    - `app.py`: Interactive Streamlit dashboard for real-time business monitoring.
- `reports/`: Folder for saving generated figures or insights.

## 🚀 How to Run

### 1. Install Dependencies
Make sure you have Python installed. Then run:
```bash
pip install -r requirements.txt
```

### 2. Interactive Dashboard
Launch the web-based dashboard to explore the data interactively:
```bash
streamlit run dashboard/app.py
```

### 3. Jupyter Notebooks
Start Jupyter to run the analysis notebooks:
```bash
jupyter notebook notebooks/
```

## 📊 Key Features

- **Automated Data Processing**: Converts legacy Excel files to clean CSVs.
- **Advanced Visualizations**: Uses Plotly for interactive charts.
- **Machine Learning**: Implements Exponential Smoothing for sales forecasting.
- **Business Insights**: Identifies key drivers of profit and sales.
# superstore-eda
