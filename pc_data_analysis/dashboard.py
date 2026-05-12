import csv
import statistics
from collections import Counter
from pathlib import Path

DATA_PATH = Path(__file__).resolve().parent.parent / 'pc_data.csv'
OUTPUT_PATH = Path(__file__).resolve().parent / 'dashboard.html'


def clean_numeric(value, field=None):
    value = value.strip()
    if value in ('', 'N/A'):
        return None
    if field == 'RAM' and value.endswith('GB'):
        value = value[:-2]
    try:
        return float(value)
    except ValueError:
        return None


def build_dashboard(rows):
    total_rows = len(rows)

    continent_counts = Counter(row['Continent'] for row in rows)
    payment_counts = Counter(row['Payment Method'] for row in rows)
    pc_make_counts = Counter(row['PC Make'] for row in rows)
    top_pc_makes = pc_make_counts.most_common(10)
    top_payment_methods = payment_counts.most_common(6)

    numeric_fields = [
        'Shop Age', 'Cost Price', 'Sale Price', 'Discount Amount',
        'Finance Amount', 'RAM', 'Credit Score', 'Cost of Repairs',
        'Total Sales per Employee', 'PC Market Price'
    ]

    numeric_summary = {}
    for field in numeric_fields:
        values = [clean_numeric(row[field], field) for row in rows]
        values = [v for v in values if v is not None]
        if values:
            numeric_summary[field] = {
                'count': len(values),
                'mean': statistics.mean(values),
                'median': statistics.median(values),
                'min': min(values),
                'max': max(values),
            }

    purchase_dates = [row['Purchase Date'] for row in rows if row['Purchase Date'].strip() and row['Purchase Date'] != 'N/A']
    purchase_dates.sort()
    purchase_range = (purchase_dates[0], purchase_dates[-1]) if purchase_dates else ('N/A', 'N/A')

    top_continent = continent_counts.most_common(1)[0] if continent_counts else ('N/A', 0)
    top_make = top_pc_makes[0] if top_pc_makes else ('N/A', 0)

    return {
        'total_rows': total_rows,
        'continent_counts': continent_counts,
        'top_continent': top_continent,
        'top_pc_makes': top_pc_makes,
        'top_payment_methods': top_payment_methods,
        'numeric_summary': numeric_summary,
        'purchase_range': purchase_range,
        'top_make': top_make,
    }


def to_js_array(items):
    labels = [item[0] for item in items]
    values = [item[1] for item in items]
    js_labels = '[' + ', '.join(repr(label) for label in labels) + ']'
    js_values = '[' + ', '.join(str(value) for value in values) + ']'
    return js_labels, js_values


def render_html(dashboard):
    continent_labels, continent_values = to_js_array(dashboard['continent_counts'].most_common())
    make_labels, make_values = to_js_array(dashboard['top_pc_makes'])
    payment_labels, payment_values = to_js_array(dashboard['top_payment_methods'])

    numeric_rows = ''.join(
        f"<tr><td>{field}</td><td>{summary['count']}</td><td>{summary['mean']:.2f}</td>"
        f"<td>{summary['median']:.2f}</td><td>{summary['min']:.2f}</td><td>{summary['max']:.2f}</td></tr>\n"
        for field, summary in dashboard['numeric_summary'].items()
    )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>PC Data Dashboard</title>
  <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
  <style>
    body {{ font-family: Arial, sans-serif; margin: 0; padding: 0; background: #f2f6fb; color: #222; }}
    .container {{ max-width: 1200px; margin: 0 auto; padding: 24px; }}
    h1, h2 {{ margin: 0 0 16px; }}
    .card-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 16px; margin-bottom: 24px; }}
    .card {{ background: #fff; border-radius: 12px; padding: 18px; box-shadow: 0 8px 24px rgba(32, 40, 75, 0.08); }}
    .chart-card {{ padding: 18px 12px 20px; }}
    table {{ width: 100%; border-collapse: collapse; background: #fff; border-radius: 12px; overflow: hidden; box-shadow: 0 8px 24px rgba(32, 40, 75, 0.08); }}
    th, td {{ padding: 12px 14px; text-align: left; border-bottom: 1px solid #edf1f7; }}
    th {{ background: #f7f9fc; }}
  </style>
</head>
<body>
  <div class="container">
    <h1>PC Data Dashboard</h1>
    <p>Interactive summary based on <strong>pc_data.csv</strong>.</p>

    <div class="card-grid">
      <div class="card">
        <h2>Total rows</h2>
        <p style="font-size: 2rem; margin: 0;">{dashboard['total_rows']}</p>
      </div>
      <div class="card">
        <h2>Top continent</h2>
        <p style="font-size: 1.5rem; margin: 0;">{dashboard['top_continent'][0]}</p>
        <p style="margin: .5rem 0 0;">{dashboard['top_continent'][1]} records</p>
      </div>
      <div class="card">
        <h2>Top PC make</h2>
        <p style="font-size: 1.5rem; margin: 0;">{dashboard['top_make'][0]}</p>
        <p style="margin: .5rem 0 0;">{dashboard['top_make'][1]} records</p>
      </div>
      <div class="card">
        <h2>Purchase date range</h2>
        <p style="margin: 0;">{dashboard['purchase_range'][0]} → {dashboard['purchase_range'][1]}</p>
      </div>
    </div>

    <div class="card chart-card">
      <h2>Records by Continent</h2>
      <canvas id="continentChart"></canvas>
    </div>

    <div class="card chart-card">
      <h2>Top 10 PC Makes</h2>
      <canvas id="makeChart"></canvas>
    </div>

    <div class="card chart-card">
      <h2>Top Payment Methods</h2>
      <canvas id="paymentChart"></canvas>
    </div>

    <h2>Numeric summary</h2>
    <table>
      <thead>
        <tr><th>Field</th><th>Count</th><th>Mean</th><th>Median</th><th>Min</th><th>Max</th></tr>
      </thead>
      <tbody>
        {numeric_rows}
      </tbody>
    </table>
  </div>

  <script>
    const continentConfig = {{
      type: 'bar',
      data: {{ labels: {continent_labels}, datasets: [{{ label: 'Records', data: {continent_values}, backgroundColor: '#4a7bf7' }}]}},
      options: {{ responsive: true, plugins: {{ legend: {{ display: false }} }}, scales: {{ y: {{ beginAtZero: true }} }} }}
    }};

    const makeConfig = {{
      type: 'bar',
      data: {{ labels: {make_labels}, datasets: [{{ label: 'Count', data: {make_values}, backgroundColor: '#2dbf84' }}]}},
      options: {{ responsive: true, plugins: {{ legend: {{ display: false }} }}, scales: {{ y: {{ beginAtZero: true }} }} }}
    }};

    const paymentConfig = {{
      type: 'doughnut',
      data: {{ labels: {payment_labels}, datasets: [{{ label: 'Count', data: {payment_values}, backgroundColor: ['#4a7bf7','#2dbf84','#f7b500','#f27069','#7a4bf7','#39a1f7'] }}]}},
      options: {{ responsive: true, plugins: {{ legend: {{ position: 'bottom' }} }} }}
    }};

    new Chart(document.getElementById('continentChart'), continentConfig);
    new Chart(document.getElementById('makeChart'), makeConfig);
    new Chart(document.getElementById('paymentChart'), paymentConfig);
  </script>
</body>
</html>"""
    return html


def main():
    with DATA_PATH.open(newline='', encoding='utf-8') as f:
        rows = list(csv.DictReader(f))

    dashboard = build_dashboard(rows)
    html = render_html(dashboard)

    with OUTPUT_PATH.open('w', encoding='utf-8') as f:
        f.write(html)

    print(f'Dashboard generated at: {OUTPUT_PATH}')


if __name__ == '__main__':
    main()
