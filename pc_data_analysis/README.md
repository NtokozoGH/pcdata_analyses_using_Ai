# PC Data Analysis

This folder contains an analysis summary and scripts for `pc_data.csv`.

## Dataset summary
- Total rows: 10,000
- Columns: 29
- Continents represented: Africa, North America
- Most frequent continent: Africa (5,087 rows)
- Second most frequent: North America (4,913 rows)
- Top 10 PC makes by frequency:
  1. Acer (1,033)
  2. Microsoft (1,030)
  3. HP (1,014)
  4. Apple (1,012)
  5. MSI (1,010)
  6. Asus (1,009)
  7. Samsung (1,000)
  8. Dell (977)
  9. Lenovo (970)
  10. Toshiba (945)

## Key numeric field summaries
- Shop Age: mean 5.49, median 5, min 1, max 10
- Cost Price: mean 16,172.15, median 16,097, min 2,502, max 29,998
- Sale Price: mean 19,678.16, median 19,651, min 4,633, max 34,938
- Discount Amount: mean 497.71, median 498, min 0, max 1,000
- Finance Amount: mean 8,348.15, median 0, min 0, max 49,979
- RAM: mean 7.49 GB, median 8 GB, min 2 GB, max 16 GB
- Credit Score: mean 624.97, median 626, min 400, max 850
- Cost of Repairs: mean 750.55, median 0, min 0, max 5,000
- Total Sales per Employee: mean 505.37, median 507, min 10, max 1,000
- PC Market Price: mean 17,936.22, median 17,910.5, min 2,604, max 34,604

## Purchase date range
- Minimum purchase date: 2021-03-12
- Maximum purchase date: 2024-03-11

## Files
- `analysis.py`: script to reproduce the dataset summary
- `dashboard.py`: generates `dashboard.html` using the current `pc_data.csv`
- `dashboard.html`: interactive dashboard generated from the dataset

## How to use
1. Run `python dashboard.py` to regenerate the static dashboard.
2. Open `dashboard.html` in a browser to view the chart-based summary.
3. Run `streamlit run streamlit_app.py` to launch the interactive Streamlit dashboard.

## Requirements
Install dependencies with:

```bash
pip install -r requirements.txt
```
