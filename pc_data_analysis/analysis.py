import csv
import statistics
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

purchase_dates = [row['Purchase Date'] for row in rows if row['Purchase Date'].strip() and row['Purchase Date'] != 'N/A']
if purchase_dates:
    print('\nPurchase date range:')
    print(f'  min={min(purchase_dates)}, max={max(purchase_dates)}')
