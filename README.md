# 🍔 Restaurant Menu Performance Analysis

## 📖 Project Description
This project is an end-to-end data analysis and visualization system designed to evaluate restaurant menu performance using **Menu Engineering** principles. The application is built entirely using Python and Streamlit, offering dynamic visualizations, actionable insights, and an intuitive dashboard to help restaurant operators maximize their profitability.

## 🎯 Problem Statement
Restaurant owners typically struggle to identify which menu items are genuinely driving profit versus those that are just popular but costly to produce. Without visual tools and strategic frameworks like Menu Engineering, items that waste resources remain on the menu, whilst high-potential items fail to get the visibility they deserve.

## 🧠 Methodology
1. **Data Generation**: A dynamic component auto-generates a dataset of 500+ records containing menu transactions (Date, Item Name, Category, Price, Cost, Quantity Sold) if no existing `data.csv` is found.
2. **Data Processing**: 
   - Uses `pandas` to calculate key performance variables: `revenue = price * quantity_sold` and `profit = (price - cost) * quantity_sold`.
3. **Menu Engineering Matrix**: Matches average item popularity (quantity sold) against profitability, placing menu items into four key quadrants:
   - **Stars**: High sales volume, high profit.
   - **Plowhorses**: High sales volume, low profit.
   - **Puzzles**: Low sales volume, high profit.
   - **Dogs**: Low sales volume, low profit.
4. **Visualization Layer**: Plotly charts render dynamic KPI bar charts, pie charts, scatter matrices, and line trends.

## 📁 Project Structure & Output Explanation
- `app.py`: The core Streamlit web application. Contains frontend logic, sidebar filtering, chart drafting, and business intelligence suggestions.
- `requirements.txt`: Outlines the exact Python library dependencies to deploy or run the pipeline perfectly.
- `data.csv`: A realistic CSV transaction dataset (auto-generated locally).
- `README.md`: Formal documentation for setup and explanation.

The app uses an elegant dark mode setup with accent stylizations for professional visual delivery.

## 🚀 How to Run
1. Ensure your Python environment is active.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the application:
   ```bash
   streamlit run app.py
   ```

## 📈 Conclusion
This interactive Streamlit dashboard transforms raw transactional data into immediate, data-driven decisions. By implementing Menu Engineering dynamically, it shifts menu management from purely instinct-based approaches to an optimized, analytical framework—helping restaurants isolate loss leaders, reward crowd-favorites, and confidently refine their menu offerings.