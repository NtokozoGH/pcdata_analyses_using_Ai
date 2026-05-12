import streamlit as st
import pandas as pd
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parent.parent / 'pc_data.csv'

@st.cache_data
def load_data(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    df['Purchase Date'] = pd.to_datetime(df['Purchase Date'], errors='coerce')
    df['Ship Date'] = pd.to_datetime(df['Ship Date'], errors='coerce')
    df['Cost Price'] = pd.to_numeric(df['Cost Price'], errors='coerce')
    df['Sale Price'] = pd.to_numeric(df['Sale Price'], errors='coerce')
    df['Discount Amount'] = pd.to_numeric(df['Discount Amount'], errors='coerce')
    df['Finance Amount'] = pd.to_numeric(df['Finance Amount'], errors='coerce')
    df['Credit Score'] = pd.to_numeric(df['Credit Score'], errors='coerce')
    df['Cost of Repairs'] = pd.to_numeric(df['Cost of Repairs'], errors='coerce')
    df['Total Sales per Employee'] = pd.to_numeric(df['Total Sales per Employee'], errors='coerce')
    df['PC Market Price'] = pd.to_numeric(df['PC Market Price'], errors='coerce')
    df['Shop Age'] = pd.to_numeric(df['Shop Age'], errors='coerce')
    df['RAM (GB)'] = df['RAM'].astype(str).str.replace('GB', '', regex=False).astype(float)
    return df


def format_currency(value):
    if pd.isna(value):
        return 'N/A'
    return f'${value:,.2f}'


def main():
    st.set_page_config(page_title='PC Data Streamlit Dashboard', layout='wide')
    st.title('PC Data Streamlit Dashboard')
    st.write('Interactive exploration of `pc_data.csv` using Streamlit.')

    df = load_data(DATA_FILE)

    st.sidebar.header('Filters')
    continents = st.sidebar.multiselect('Continent', options=df['Continent'].dropna().unique(), default=df['Continent'].dropna().unique())
    pc_makes = st.sidebar.multiselect('PC Make', options=sorted(df['PC Make'].dropna().unique()), default=sorted(df['PC Make'].dropna().unique()))
    payment_methods = st.sidebar.multiselect('Payment Method', options=sorted(df['Payment Method'].dropna().unique()), default=sorted(df['Payment Method'].dropna().unique()))
    priority = st.sidebar.multiselect('Priority', options=sorted(df['Priority'].dropna().unique()), default=sorted(df['Priority'].dropna().unique()))
    date_range = st.sidebar.date_input('Purchase Date range', value=[df['Purchase Date'].min(), df['Purchase Date'].max()])

    if len(date_range) == 2:
        start_date, end_date = date_range
    else:
        start_date = df['Purchase Date'].min()
        end_date = df['Purchase Date'].max()

    filtered = df[
        df['Continent'].isin(continents) &
        df['PC Make'].isin(pc_makes) &
        df['Payment Method'].isin(payment_methods) &
        df['Priority'].isin(priority) &
        (df['Purchase Date'] >= pd.to_datetime(start_date)) &
        (df['Purchase Date'] <= pd.to_datetime(end_date))
    ]

    st.markdown('## Summary Metrics')
    col1, col2, col3, col4 = st.columns(4)
    col1.metric('Filtered records', len(filtered), delta=len(filtered) - len(df))
    col2.metric('Average Sale Price', format_currency(filtered['Sale Price'].mean()))
    col3.metric('Average Cost Price', format_currency(filtered['Cost Price'].mean()))
    col4.metric('Average Credit Score', f'{filtered["Credit Score"].mean():.1f}')

    st.markdown('## Distribution charts')
    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        st.subheader('Records by Continent')
        continent_counts = filtered['Continent'].value_counts().reset_index()
        continent_counts.columns = ['Continent', 'Count']
        st.bar_chart(continent_counts.set_index('Continent'))

    with chart_col2:
        st.subheader('Top PC Makes')
        top_makes = filtered['PC Make'].value_counts().nlargest(10).reset_index()
        top_makes.columns = ['PC Make', 'Count']
        st.bar_chart(top_makes.set_index('PC Make'))

    st.markdown('## Payment and priority breakdown')
    breakdown_col1, breakdown_col2 = st.columns(2)
    with breakdown_col1:
        st.subheader('Payment Methods')
        payment_counts = filtered['Payment Method'].value_counts().reset_index()
        payment_counts.columns = ['Payment Method', 'Count']
        st.bar_chart(payment_counts.set_index('Payment Method'))
    with breakdown_col2:
        st.subheader('Priority levels')
        priority_counts = filtered['Priority'].value_counts().reset_index()
        priority_counts.columns = ['Priority', 'Count']
        st.bar_chart(priority_counts.set_index('Priority'))

    st.markdown('## Sales trends over time')
    sales_time = (
        filtered
        .groupby(pd.Grouper(key='Purchase Date', freq='M'))['Sale Price']
        .mean()
        .reset_index()
    )
    sales_time = sales_time.dropna()
    st.line_chart(sales_time.rename(columns={'Purchase Date': 'index'}).set_index('index'))

    st.markdown('## Data table')
    st.dataframe(filtered)

    st.markdown('## Numeric summary')
    numeric_summary = filtered[['Shop Age', 'Cost Price', 'Sale Price', 'Discount Amount', 'Finance Amount', 'RAM (GB)', 'Credit Score', 'Cost of Repairs', 'Total Sales per Employee', 'PC Market Price']].describe().T
    numeric_summary['mean'] = numeric_summary['mean'].round(2)
    numeric_summary['50%'] = numeric_summary['50%'].round(2)
    numeric_summary['min'] = numeric_summary['min'].round(2)
    numeric_summary['max'] = numeric_summary['max'].round(2)
    st.table(numeric_summary[['count', 'mean', '50%', 'min', 'max']])

    st.markdown('---')
    st.write('Use the sidebar filters to explore dataset slices in real time.')


if __name__ == '__main__':
    main()
