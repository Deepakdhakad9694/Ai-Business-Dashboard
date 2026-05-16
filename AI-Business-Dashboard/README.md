# 📊 AI Business Analytics Dashboard

An intelligent, plug-and-play sales and business analytics dashboard built with **Python** and **Streamlit**. 

Simply drop in any sales CSV (like Superstore, Amazon Sales, or standard Retail data), and the application will automatically detect your schema, compute key performance indicators, generate visualizations, and extract plain-English AI insights—no manual data mapping required.

### ✨ Features
* **Auto-Schema Detection:** Automatically identifies dates, revenue, profit, and product columns from over 40+ standard export formats.
* **Smart Analytics:** Calculates rolling trends, total revenue, average order value, and profit margins on the fly.
* **Interactive Visualizations:** Clean, interactive matplotlib charts for Monthly Revenue, Category Breakdowns, and Top Products.
* **Plain-English AI Insights:** Generates human-readable business insights highlighting growth trends and top-performing products.
* **Filtering & Export:** Slice your data by date range or category, and instantly download the filtered dataset.

### 🚀 Getting Started

1. Clone this repository:
```bash
git clone https://github.com/YourUsername/ai-business-dashboard.git
cd ai-business-dashboard/AI-Business-Dashboard
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the dashboard:
```bash
python -m streamlit run app.py
```

### 🛠️ Tech Stack
* **Frontend/Backend:** [Streamlit](https://streamlit.io/)
* **Data Processing:** Pandas, NumPy
* **Visualizations:** Matplotlib

---
*Built for analysts who refuse to babysit dashboards.*
