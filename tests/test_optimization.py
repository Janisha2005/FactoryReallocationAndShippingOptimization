import numpy as np
import pandas as pd
from dashboard.optimization import haversine, build_options, score_options, ranked_recommendations, recommended_assignments, compare_scenarios
from dashboard.risk_analysis import risk_table


def sample_data():
    orders = pd.DataFrame({
        'Row ID': ['1', '2'], 'Order ID': ['A', 'B'], 'Product ID': ['P1', 'P1'],
        'Product Name': ['Candy', 'Candy'], 'Order Date': ['2026-01-10', '2026-01-11'],
        'Gross Profit': [20., 20.], 'Units': [3, 4],
        'Destination Latitude': [40., 41.], 'Destination Longitude': [-75., -75.]
    })
    factories = pd.DataFrame({
        'Factory ID': ['F1', 'F2'], 'Factory Name': ['Near', 'Far'],
        'Latitude': [40., 30.], 'Longitude': [-75., -100.], 'Capacity': [100, 100]
    })
    mapping = pd.DataFrame({'Factory ID': ['F1', 'F2'], 'Product ID': ['P1', 'P1']})
    return orders, factories, mapping


def test_haversine_zero():
    assert np.isclose(haversine(40, -75, 40, -75), 0)


def test_recommend_nearest():
    orders, factories, mapping = sample_data()
    scored = score_options(build_options(orders, factories, mapping))
    rec = recommended_assignments(ranked_recommendations(scored))
    assert len(rec) == 2
    assert set(rec['Factory ID']) == {'F1'}
    assert rec['Scenario Freight Cost'].isna().all()


def test_profit_assumption():
    orders, factories, mapping = sample_data()
    scored = score_options(build_options(orders, factories, mapping), profit_weight=0.5, cost_per_km=0.1)
    assert scored['Scenario Freight Cost'].notna().all()
    assert scored['Scenario Net Profit'].notna().all()


def test_scenario_comparison():
    orders, factories, mapping = sample_data()
    ranked = ranked_recommendations(score_options(build_options(orders, factories, mapping)))
    compared = compare_scenarios(ranked, 'F2', 'F1')
    assert len(compared) == 2
    assert (compared['Distance Difference KM'] > 0).all()


def test_monthly_capacity():
    orders, factories, mapping = sample_data()
    rec = recommended_assignments(ranked_recommendations(score_options(build_options(orders, factories, mapping))))
    risks = risk_table(rec, factories)
    assert risks['Units'].sum() == 7
    assert risks['Capacity Alert'].iloc[0] == 'Within assumed capacity'
