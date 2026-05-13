import csv
import statistics
from collections import Counter
from datetime import datetime
from pathlib import Path

path = Path(__file__).resolve().parent.parent / 'pc_data.csv'

with path.open(newline='', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    rows = list(reader)

print(f'Total rows: {len(rows)}')
print(f'Columns: {len(reader.fieldnames)}')

counters = {}
for field in ['Continent', 'PC Make', 'Payment Method', 'Channel', 'Priority', 'Storage Type']:
    counters[field] = {}

for row in rows:
    for field in counters:
        counters[field][row[field]] = counters[field].get(row[field], 0) + 1

print('\nTop continents:')
for continent, count in sorted(counters['Continent'].items(), key=lambda x: -x[1])[:5]:
    print(f'  {continent}: {count}')

print('\nTop PC makes:')
for make, count in sorted(counters['PC Make'].items(), key=lambda x: -x[1])[:10]:
    print(f'  {make}: {count}')

num_fields = [
    'Shop Age', 'Cost Price', 'Sale Price', 'Discount Amount',
    'Finance Amount', 'RAM', 'Credit Score', 'Cost of Repairs',
    'Total Sales per Employee', 'PC Market Price'
]

print('\nNumeric field summary:')
for field in num_fields:
    values = []
    for row in rows:
        value = row[field].strip()
        if value in ('', 'N/A'):
            continue
        if field == 'RAM' and value.endswith('GB'):
            value = value[:-2]
        try:
            values.append(float(value))
        except ValueError:
            continue
    if values:
        print(f'  {field}: count={len(values)}, mean={statistics.mean(values):.4f}, median={statistics.median(values):.1f}, min={min(values)}, max={max(values)}')


def parse_date(value):
    value = value.strip()
    if value in ('', 'N/A'):
        return None
    for fmt in ('%Y-%m-%d', '%m/%d/%Y', '%d/%m/%Y'):
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            pass
    try:
        return datetime.fromisoformat(value).date()
    except ValueError:
        return None


def save_purchase_date_visualization(dates, output_path):
    monthly_counts = Counter(date.replace(day=1) for date in dates)
    labels = [d.isoformat() for d in sorted(monthly_counts)]
    values = [monthly_counts[d] for d in sorted(monthly_counts)]
    js_labels = '[' + ', '.join(repr(label) for label in labels) + ']'
    js_values = '[' + ', '.join(str(value) for value in values) + ']'

    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Purchase Date Distribution</title>
  <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
  <style>
    body {{ font-family: Arial, sans-serif; margin: 24px; background: #f7f9fc; color: #222; }}
    .chart-card {{ background: #fff; border-radius: 12px; box-shadow: 0 10px 24px rgba(32, 40, 75, 0.08); padding: 24px; max-width: 900px; margin: auto; }}
    h1 {{ text-align: center; margin-bottom: 24px; }}
  </style>
</head>
<body>
  <div class="chart-card">
    <h1>Purchase Date Distribution by Month</h1>
    <canvas id="purchaseDateChart"></canvas>
  </div>
  <script>
    const data = {{
      labels: {js_labels},
      datasets: [{{
        label: 'Rows per month',
        data: {js_values},
        backgroundColor: 'rgba(74, 123, 247, 0.7)',
        borderColor: 'rgba(74, 123, 247, 1)',
        borderWidth: 1,
      }}]
    }};

    new Chart(document.getElementById('purchaseDateChart'), {{
      type: 'bar',
      data,
      options: {{
        responsive: true,
        plugins: {{ legend: {{ display: false }} }},
        scales: {{ y: {{ beginAtZero: true }}, x: {{ ticks: {{ maxRotation: 45, minRotation: 45 }} }} }}
      }}
    }});
  </script>
</body>
</html>'''

    with output_path.open('w', encoding='utf-8') as f:
        f.write(html)


purchase_date_objects = []
for row in rows:
    parsed = parse_date(row['Purchase Date'])
    if parsed is not None:
        purchase_date_objects.append(parsed)

if purchase_date_objects:
    purchase_date_objects.sort()
    print('\nPurchase date range:')
    print(f'  min={purchase_date_objects[0]}, max={purchase_date_objects[-1]}')

    output_html = Path(__file__).resolve().parent / 'purchase_date_distribution.html'
    save_purchase_date_visualization(purchase_date_objects, output_html)
    print(f'Purchase date visualization saved to: {output_html}')
else:
    print('\nNo valid purchase dates found for visualization.')
