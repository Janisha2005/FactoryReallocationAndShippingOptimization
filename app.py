"""Nassau Candy factory allocation decision-support prototype."""
import pandas as pd
import streamlit as st
from dashboard.data_loader import load_data
from dashboard.optimization import build_options, score_options, ranked_recommendations, recommended_assignments, compare_scenarios
from dashboard.risk_analysis import risk_table, data_warnings
from dashboard.simulator import factory_comparison
from dashboard.charts import factory_chart, distance_chart, factory_map

st.set_page_config(page_title='Factory Shipping Optimizer', page_icon='🏭', layout='wide')
st.title('Factory Reallocation & Shipping Optimization')
st.caption('Nassau Candy Distributor | Simulated decision-support dashboard')

@st.cache_data(show_spinner='Loading order and factory data...')
def get_data():
    return load_data()

try:
    orders, factories, mapping = get_data()
except (FileNotFoundError, ValueError, KeyError) as error:
    st.error(f'Could not load project data: {error}')
    st.info('Place the original orders CSV, factories.csv, and factory_product_mapping.csv inside the data folder.')
    st.stop()

with st.sidebar:
    st.header('Filters')
    product_names = sorted(orders['Product Name'].dropna().unique())
    product_choice = st.selectbox('Product', ['All products'] + product_names)
    regions = sorted(orders['Region'].dropna().unique())
    region_choice = st.selectbox('Region', ['All regions'] + regions)
    modes = sorted(orders['Ship Mode'].dropna().unique())
    mode_choice = st.selectbox('Ship mode', ['All modes'] + modes)
    st.divider()
    profit_weight = st.slider('Priority: speed → profit', 0, 100, 0, 5)
    enable_cost = st.checkbox('Enable simulated freight costs', value=False)
    cost_per_km = None
    if enable_cost:
        cost_per_km = st.number_input('Assumed freight cost per km (dataset currency)', min_value=0.0, value=0.05, step=0.01, format='%.2f')
    km_per_day = st.number_input('Assumed transit km per day', min_value=100.0, value=650.0, step=50.0)
    st.caption('Cost and transit-rate inputs are hypothetical. They are not measured carrier prices or validated delivery-time predictions.')

filtered = orders.copy()
if product_choice != 'All products':
    filtered = filtered[filtered['Product Name'] == product_choice]
if region_choice != 'All regions':
    filtered = filtered[filtered['Region'] == region_choice]
if mode_choice != 'All modes':
    filtered = filtered[filtered['Ship Mode'] == mode_choice]
if filtered.empty:
    st.warning('No orders match these filters.')
    st.stop()

options = build_options(filtered, factories, mapping)
if options.empty:
    st.warning('No eligible factory options were found for these orders. Check the mapping and destination coordinates.')
    st.stop()

scored = score_options(options, profit_weight / 100, cost_per_km, km_per_day)
ranked = ranked_recommendations(scored)
recommended = recommended_assignments(ranked)

if not enable_cost and profit_weight > 0:
    st.info('Profit scoring is unavailable without a freight-cost assumption. Rankings currently use distance-based speed scores only.')

for message in data_warnings(filtered, options):
    st.warning(message)

c1, c2, c3, c4 = st.columns(4)
c1.metric('Order lines selected', f'{filtered["Row ID"].nunique():,}')
c2.metric('Lines with recommendations', f'{recommended["Row ID"].nunique():,}')
c3.metric('Eligible facilities', f'{recommended["Factory ID"].nunique()}')
c4.metric('Average distance', f'{recommended["Distance KM"].mean():,.0f} km')

tab1, tab2, tab3, tab4 = st.tabs(['Factory Simulator', 'What-If Scenarios', 'Recommendations', 'Risk & Impact'])

with tab1:
    st.subheader('Factory Optimization Simulator')
    available = filtered[['Product ID', 'Product Name']].drop_duplicates().sort_values('Product Name')
    products = dict(zip(available['Product Name'], available['Product ID']))
    chosen_name = st.selectbox('Product to compare', list(products), key='sim_product')
    comparison = factory_comparison(scored, products[chosen_name])
    if comparison.empty:
        st.info('No eligible factories for this product and filter combination.')
    else:
        st.dataframe(comparison.round(2), use_container_width=True, hide_index=True)
        st.bar_chart(comparison.set_index('Factory Name')['Average_Distance_KM'])
        st.caption('Scenario transit days = straight-line distance ÷ assumed km/day. This is not a prediction from the trained shipping model.')
    st.plotly_chart(factory_map(factories), use_container_width=True)

with tab2:
    st.subheader('What-If Scenario Analysis')
    st.write('Choose two eligible simulated facilities. The comparison includes only order lines that both facilities can fulfill.')
    factory_names = dict(zip(factories['Factory Name'], factories['Factory ID']))
    left, right = st.columns(2)
    with left:
        baseline_name = st.selectbox('Baseline factory (hypothetical)', list(factory_names), index=0)
    with right:
        alternative_name = st.selectbox('Alternative factory', list(factory_names), index=min(1, len(factory_names)-1))
    scenario = compare_scenarios(ranked, factory_names[baseline_name], factory_names[alternative_name])
    if baseline_name == alternative_name:
        st.info('Choose different factories to compare.')
    elif scenario.empty:
        st.info('No selected order lines are eligible for both factories.')
    else:
        a, b, c = st.columns(3)
        a.metric('Comparable order lines', len(scenario))
        b.metric('Mean distance change', f'{scenario["Distance Difference KM"].mean():+.1f} km')
        c.metric('Mean transit proxy change', f'{scenario["Transit Difference Days"].mean():+.2f} days')
        st.caption('Positive changes mean the alternative has lower estimated distance/transit than the chosen hypothetical baseline.')
        if enable_cost:
            st.metric('Mean hypothetical freight-cost difference', f'{scenario["Freight Cost Difference"].mean():+.2f}')
        st.dataframe(scenario.round(2), use_container_width=True, hide_index=True)
        st.download_button('Download scenario comparison', scenario.to_csv(index=False).encode('utf-8'), 'scenario_comparison.csv', 'text/csv')

with tab3:
    st.subheader('Ranked Factory Recommendations')
    st.plotly_chart(factory_chart(recommended), use_container_width=True)
    st.plotly_chart(distance_chart(recommended), use_container_width=True)
    display_cols = ['Row ID', 'Order ID', 'Product Name', 'Region', 'Ship Mode', 'Factory Name', 'Distance KM', 'Scenario Transit Days', 'Overall Score']
    if enable_cost:
        display_cols += ['Scenario Freight Cost', 'Scenario Net Profit']
    st.dataframe(recommended[display_cols].round(3), use_container_width=True, hide_index=True)
    st.download_button('Download recommendations', recommended.to_csv(index=False).encode('utf-8'), 'factory_recommendations.csv', 'text/csv')
    with st.expander('See all ranked eligible factory options'):
        st.dataframe(ranked[display_cols + ['Rank']].round(3), use_container_width=True, hide_index=True)

with tab4:
    st.subheader('Risk & Impact')
    st.write('Monthly factory workload is compared with simulated monthly capacity. These are not verified operational limits.')
    risks = risk_table(recommended, factories)
    if not risks.empty:
        over = (risks['Capacity Alert'] == 'Over assumed capacity').sum()
        near = (risks['Capacity Alert'] == 'Near assumed capacity').sum()
        x, y = st.columns(2)
        x.metric('Factory-months above assumed capacity', int(over))
        y.metric('Factory-months near assumed capacity', int(near))
        st.dataframe(risks.round(1), use_container_width=True, hide_index=True)
        st.download_button('Download monthly risk table', risks.to_csv(index=False).encode('utf-8'), 'capacity_risks.csv', 'text/csv')
    if enable_cost:
        negative = recommended[recommended['Scenario Net Profit'] < 0]
        st.metric('Order lines with negative scenario net profit', len(negative))
        st.caption('Net profit here means supplied gross profit minus hypothetical distance-based freight cost; it is not audited profitability.')
        if not negative.empty:
            st.dataframe(negative[['Row ID', 'Product Name', 'Factory Name', 'Scenario Net Profit']].round(2), use_container_width=True, hide_index=True)
    else:
        st.info('Enable simulated freight costs in the sidebar to inspect hypothetical financial impact. Actual profit changes cannot be calculated from the available data.')

st.divider()
st.caption('Methodology: simulated factory/product eligibility; approximate state/province centroids; Haversine straight-line distance; optional assumed freight cost. Historical assignments, actual route times, and actual freight invoices are not available.')
