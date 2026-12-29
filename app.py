import pandas as pd
import plotly.express as px
import streamlit as st
 
MAROON = '#800000'
GOLD = '#D4A017'
GREY = '#8C8C8C'
LIGHT = '#CFC8C4'
DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
 
SEGMENTS = {
    'The Power Restockers': ('Recent, frequent, high-spending', 'Personal contact, and a call if they go quiet'),
    'The Top-Up Crew': ('Steady, mid-spending', 'A reason to order more often'),
    'The Fresh Checkouts': ('Recent, low-spending', 'A prompt follow-up offer'),
    'The One-and-Dones': ('Lapsed, low-spending', 'One low-cost win-back email')
}
 
st.set_page_config(page_title='BasketIQ Customer Dashboard', page_icon='🛍️', layout='wide')
 
st.markdown('''
<style>
[data-testid="stMetric"] {
    background-color: #F0D58A;
    border: 3px solid #800000;
}
[data-testid="stMetricLabel"], [data-testid="stMetricLabel"] *,
[data-testid="stMetricValue"], [data-testid="stMetricValue"] * {
    font-weight: 700;
}
[data-testid="stTable"] thead th, [data-testid="stTable"] thead th * {
    background-color: #800000;
    color: #FFF7E6 !important;
    font-weight: 700;
    opacity: 1;
}
[data-testid="stTable"] tbody th, [data-testid="stTable"] tbody th * {
    color: #800000 !important;
    font-weight: 700;
    opacity: 1;
}
[data-testid="stAlertContainer"] {
    background-color: #F9DFC8 !important;
}
[data-testid="stAlertContainer"] * {
    color: #800000 !important;
}
</style>
''', unsafe_allow_html=True)
 
 
@st.cache_data
def load_data():
    customers = pd.read_csv('data/customers.csv', dtype={'CustomerID': str})
    customers['Flagged'] = customers['ChurnRisk'] >= 0.35
    return (customers, pd.read_csv('data/monthly_sales.csv'),
            pd.read_csv('data/products.csv'), pd.read_csv('data/orders.csv'))
 
 
def show(fig, finding='', label_angle=0):
    fig.update_traces(marker_line_color=GREY, marker_line_width=1, textposition='outside', textangle=label_angle,
                      textfont=dict(size=13, color='#4A1019'), cliponaxis=False, constraintext='none')
    fig.update_layout(title_subtitle=dict(text=finding, font=dict(size=14, color='#4A1019')))
    fig.update_layout(xaxis_title=None, yaxis_title=None, legend_title=None,
                      font_size=15, legend_font=dict(size=15, color='#4A1019'),
                      margin=dict(l=10, r=30, t=80, b=10))
    fig.update_xaxes(tickfont=dict(size=15, color='#4A1019'))
    fig.update_yaxes(tickfont=dict(size=15, color='#4A1019'))
    st.plotly_chart(fig, width='stretch')
 
 
def insight(text):
    st.info(f'**What this means:** {text}')
 
 
def overview(customers, monthly, products, orders):
    st.title('How is the shop doing?')
    col1, col2, col3, col4 = st.columns(4)
    col1.metric('Total sales', f"£{monthly['LineTotal'].sum():,.0f}", border=True)
    col2.metric('Orders', f"{orders['Orders'].sum():,}", border=True)
    col3.metric('Known customers', f'{len(customers):,}', border=True)
    col4.metric('Customers at risk', f"{customers['Flagged'].sum():,}", border=True)
 
    sales = monthly.groupby('Month', as_index=False)['LineTotal'].sum()
    sales['Month'] = pd.to_datetime(sales['Month'])
    sales['Colour'] = LIGHT
    sales.loc[sales['Month'] == '2011-12-01', 'Colour'] = GOLD
    finding = ''
    full = sales[sales['Month'] < '2011-12-01']
    if len(full) > 1:
        best = full.loc[full['LineTotal'].idxmax()]
        others = full.drop(best.name)['LineTotal'].mean()
        sales.loc[best.name, 'Colour'] = MAROON
        finding = f'{best["Month"]:%B %Y} was the strongest month'
    if GOLD in list(sales['Colour']):
        finding = (finding + '. ' if finding else '') + 'Gold marks December 2011, which covers nine days only'
 
    sales['Label'] = sales['Month'].dt.strftime('%b<br>%Y')
    fig = px.bar(sales, x='Label', y='LineTotal', title='Sales by month')
    fig.update_traces(marker_color=sales['Colour'], texttemplate='£%{y:.3s}',
                      hovertemplate='%{x}<br>£%{y:,.0f}<extra></extra>')
    fig.update_yaxes(tickprefix='£')
    show(fig, finding)
    if len(full) > 1:
        insight(f'{best["Month"]:%B %Y} was the strongest month at £{best["LineTotal"]:,.0f}, against an average of '
                f'£{others:,.0f} in the other full months. Have stock and staff ready before that time of year.')
    st.caption('December 2011 covers nine days only, so the drop at the end is not a real fall in sales. '
               'Total sales include orders with no customer ID, which cannot be linked to a customer.')
 
 
def segments(customers, monthly, products, orders):
    st.title('Who are our customers?')
    if customers.empty:
        st.info('There are no known customers for this choice of country.')
        return
    table = customers.groupby('SegmentName').agg(
        Customers=('CustomerID', 'count'), Sales=('Monetary', 'sum'),
        Recency=('Recency', 'median'), Orders=('Frequency', 'median'), Spend=('Monetary', 'median'))
    table = table.reindex([name for name in SEGMENTS if name in table.index])
    table['Share of customers'] = table['Customers'] / table['Customers'].sum() * 100
    table['Share of sales'] = table['Sales'] / table['Sales'].sum() * 100
 
    customer_colours = pd.Series(LIGHT, index=table.index)
    sales_colours = pd.Series(GREY, index=table.index)
    finding = ''
    if len(table) > 1:
        top = table.loc[table['Share of sales'].idxmax()]
        sales_colours[top.name] = MAROON
        finding = f'Maroon: {top.name} bring in the most sales'
        gap = (table['Share of customers'] - table['Share of sales']).drop(top.name)
        if gap.max() > 0:
            customer_colours[gap.idxmax()] = GOLD
            watch = table.loc[gap.idxmax()]
            finding += (f'. Gold: {watch.name} are {watch["Share of customers"]:.0f}% of customers '
                        f'but only {watch["Share of sales"]:.0f}% of sales')
 
    fig = px.bar(table.reset_index(), x='SegmentName', y=['Share of customers', 'Share of sales'],
                 barmode='group', title='Share of customers and share of sales (%)',
                 labels={'SegmentName': 'Segment', 'value': 'Share (%)', 'variable': 'Measure'})
    fig.data[0].update(marker_color=customer_colours, texttemplate='%{y:.1f}%<br>customers')
    fig.data[1].update(marker_color=sales_colours, texttemplate='%{y:.1f}%<br>sales')
    fig.update_layout(showlegend=False)
    show(fig, finding)
    if len(table) > 1:
        insight(f'{top.name} are {top["Share of customers"]:.0f}% of customers and bring in '
                f'{top["Share of sales"]:.0f}% of sales. Protect this group first.')
 
    st.subheader('What makes each group different')
    summary = pd.DataFrame({
        'Segment': table.index,
        'In plain terms': [SEGMENTS[name][0] for name in table.index],
        'Customers': table['Customers'].map('{:,}'.format),
        'Days since last order': table['Recency'].map('{:.0f}'.format),
        'Orders': table['Orders'].map('{:.0f}'.format),
        'Spend': table['Spend'].map('£{:,.2f}'.format),
        'What to do': [SEGMENTS[name][1] for name in table.index]
    })
    st.table(summary.set_index('Segment'))
    st.caption('Days, orders and spend show the typical (median) customer in each group over the full year.')
 
    st.subheader('Plan a campaign')
    st.caption('Use this when you have chosen a group and need the list of customers to send the offer to.')
    name = st.selectbox('Which group do you want to target?', list(table.index))
    target = customers[customers['SegmentName'] == name].sort_values('Monetary', ascending=False)
    st.markdown(f'**{SEGMENTS[name][1]}.** This would go to {len(target):,} customers, '
                f'who spent £{target["Monetary"].sum():,.0f} over the year.')
    campaign = target[['CustomerID', 'Country', 'Recency', 'Frequency', 'Monetary']].copy()
    campaign.columns = ['Customer', 'Country', 'Days since last order', 'Orders', 'Spend (£)']
    st.download_button('Download this group', campaign.to_csv(index=False).encode('utf-8-sig'),
                       'campaign_list.csv', 'text/csv')
 
 
def at_risk(customers, monthly, products, orders):
    st.title('Who should we contact now?')
    chosen = st.multiselect('Show these segments', list(SEGMENTS), default=list(SEGMENTS))
    group = customers[customers['SegmentName'].isin(chosen)]
    risky = group[group['Flagged']].sort_values('ExpectedSpend', ascending=False)
 
    col1, col2, col3 = st.columns(3)
    col1.metric('Customers at risk', f'{len(risky):,}', border=True)
    col2.metric('Expected spend at risk', f"£{risky['ExpectedSpend'].sum():,.0f}", border=True,
                help='What these customers would spend in 90 days at their usual rate')
    col3.metric('Already gone quiet', f"{group['ChurnRisk'].isna().sum():,}", border=True,
                help='No order since 1 March 2011, so no prediction was made')
 
    if risky.empty:
        st.info('No customers are at risk for this choice.')
        return
 
    limit = st.number_input('How many customers can you contact?', min_value=1, max_value=len(risky),
                            value=min(100, len(risky)), step=10)
    contact = risky.head(limit)
    covered = contact['ExpectedSpend'].sum()
    share = covered / risky['ExpectedSpend'].sum() * 100
    if limit == len(risky):
        insight(f'This list covers every customer at risk, worth £{covered:,.0f} in expected spend.')
    else:
        extra = risky['ExpectedSpend'].iloc[limit:limit + 50]
        insight(f'The top {limit:,} are only {limit / len(risky) * 100:.1f}% of customers at risk, but hold '
                f'{share:.0f}% of the expected spend (£{covered:,.0f}). '
                f'After them, the next {len(extra)} are worth about £{extra.mean():,.0f} each.')
 
    table = contact[['CustomerID', 'SegmentName', 'Country', 'Recency', 'ChurnRisk', 'ExpectedSpend']].copy()
    table['ChurnRisk'] = table['ChurnRisk'] * 100
    table.columns = ['Customer', 'Segment', 'Country', 'Days since last order',
                     'Risk of leaving (%)', 'Expected spend, 90 days (£)']
 
    display = table.copy()
    display['Risk of leaving (%)'] = display['Risk of leaving (%)'].map('{:.0f}%'.format)
    display['Expected spend, 90 days (£)'] = display['Expected spend, 90 days (£)'].map('£{:,.2f}'.format)
    
    st.subheader('Customers to contact')
    st.markdown('The customers with the most expected spend are listed first, so contact them in this order. '
                'Start with a cheap email, because more than 4 in 10 people on this list would probably '
                'have stayed anyway.')
    
    with st.container(height=480, border=False):
        st.table(display.set_index('Customer'))
 
    st.download_button('Download this list', table.to_csv(index=False).encode('utf-8-sig'),
                       'customers_at_risk.csv', 'text/csv')
    st.caption('Predictions are for the 90 days after 9 December 2011. The model learnt from the weeks before '
               'Christmas, so it may understate the risk in the quieter months that follow. '
               'Expected spend is a guide for ranking customers and not a sales budget.')
 
 
def products_orders(customers, monthly, products, orders):
    st.title('What sells, and when?')
    st.caption('Rank by units to plan packing and storage, or by sales to see what brings in the most money. '
               'Search a word such as cake to check a whole range.')
    left, middle, right = st.columns(3)
    measure = left.radio('Rank products by', ['Units', 'Sales'], horizontal=True,
                         format_func={'Units': 'Units sold', 'Sales': 'Sales (£)'}.get)
    total = products[measure].sum()
    how_many = middle.slider('Number of products', 5, 25, 10, step=5)
    search = right.text_input('Find a product', placeholder='For example: cake').strip()
    if search:
        products = products[products['Product'].str.contains(search, case=False, regex=False, na=False)]
    top = (products.groupby(['StockCode', 'Product'], as_index=False)[['Units', 'Sales']].sum()
           .nlargest(how_many, measure).sort_values(measure))
    if top.empty:
        st.info('No products match this search.')
    else:
        fig = px.bar(top, x=measure, y='Product', orientation='h', title=f'Top {len(top)} products',
                     text_auto=',.0f', height=180 + 32 * len(top))
        fig.update_traces(marker_color=[LIGHT] * (len(top) - 3) + [MAROON] * min(3, len(top)))
        best_three = top[measure].tail(3).sum() / total * 100
        show(fig, f'The best three alone make up {best_three:.1f}% of the total' if len(top) > 3 else '')
        insight(f'These {len(top)} products make up {top[measure].sum() / total * 100:.1f}% of all '
                f'{"units sold" if measure == "Units" else "sales"}. Check their stock levels first, '
                f'starting with {top["Product"].iloc[-1]}.')
 
    st.subheader('When do we need more staff?')
    day = st.selectbox('Show order hours for', ['All days', *DAYS],
                       help='Pick a day to plan its packing and customer service shifts')
    col1, col2 = st.columns(2)
    by_day = orders.groupby('Day')['Orders'].sum().reindex(DAYS, fill_value=0).reset_index()
    day_orders = orders if day == 'All days' else orders[orders['Day'] == day]
    by_hour = day_orders.groupby('Hour', as_index=False)['Orders'].sum()
    with col1:
        busiest = by_day.loc[by_day['Orders'].idxmax(), 'Day']
        fig = px.bar(by_day, x='Day', y='Orders', title='Orders by day', text_auto=',.0f')
        fig.update_traces(marker_color=[MAROON if name == busiest else LIGHT for name in by_day['Day']])
        show(fig, f'{busiest} is the busiest day' if by_day['Orders'].sum() > 0 else '')
    with col2:
        if by_hour.empty:
            st.info(f'There are no orders on a {day} for this choice.')
        else:
            hours = by_hour.set_index('Hour')['Orders'].reindex(range(24), fill_value=0)
            blocks = {start: hours.loc[start:start + 2].sum() for start in range(22)}
            start = max(blocks, key=blocks.get)
            fig = px.bar(by_hour, x='Hour', y='Orders', title=f'Orders by hour: {day} (24-hour clock)',
                         text_auto=',.0f')
            fig.update_traces(marker_color=[MAROON if start <= hour <= start + 2 else LIGHT
                                            for hour in by_hour['Hour']])
            fig.update_xaxes(dtick=1)
            fig.update_yaxes(range=[0, by_hour['Orders'].max() * 1.2])
            show(fig, f'The busiest three hours are {start}:00 to {start + 3}:00', label_angle=-90)
 
    if not by_hour.empty:
        when = 'Across all days' if day == 'All days' else f'On a {day}'
        insight(f'{busiest} is the busiest day. {when}, {blocks[start] / hours.sum() * 100:.0f}% of orders arrive '
                f'between {start}:00 and {start + 3}:00, so plan the most packing staff around those hours. '
                'These are the times orders are placed, so they do not show the best time to send emails.')
 
 
PAGES = {
    'Overview': overview,
    'Customer segments': segments,
    'Customers at risk': at_risk,
    'Products and orders': products_orders
}
 
customers, monthly, products, orders = load_data()
 
st.sidebar.title('BasketIQ')
page = st.sidebar.radio('Go to', list(PAGES))
market = st.sidebar.radio('Market', ['All markets', 'UK', 'Overseas', 'Choose countries'],
                          help='Compare UK and Overseas to see which market is behind a change')
countries = list(monthly.groupby('Country')['LineTotal'].sum().sort_values(ascending=False).index)
if market == 'UK':
    chosen_countries = ['United Kingdom']
elif market == 'Overseas':
    chosen_countries = [name for name in countries if name not in ('United Kingdom', 'Unspecified')]
elif market == 'Choose countries':
    chosen_countries = st.sidebar.multiselect('Countries', countries, placeholder='Pick one or more')
    if not chosen_countries:
        st.sidebar.caption('No country picked yet, so all markets are shown.')
else:
    chosen_countries = []
st.sidebar.caption('Data: online gift retailer, 1 December 2010 to 9 December 2011')
 
data = [customers, monthly, products, orders]
if chosen_countries:
    data = [table[table['Country'].isin(chosen_countries)] for table in data]
 
PAGES[page](*data)
 
