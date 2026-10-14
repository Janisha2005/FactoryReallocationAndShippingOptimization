"""Distance-based factory scenarios. All factories and capacities are simulated."""
import numpy as np
import pandas as pd


def haversine(lat1, lon1, lat2, lon2):
    lat1, lon1, lat2, lon2 = [np.radians(x) for x in (lat1, lon1, lat2, lon2)]
    a = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    return 6371.0 * 2 * np.arcsin(np.sqrt(np.clip(a, 0, 1)))


def build_options(orders, factories, mapping):
    options = orders.merge(mapping, on='Product ID', how='left', validate='many_to_many')
    options = options.merge(factories, on='Factory ID', how='left', validate='many_to_one')
    options['Distance KM'] = haversine(options['Latitude'], options['Longitude'], options['Destination Latitude'], options['Destination Longitude'])
    return options.dropna(subset=['Factory ID', 'Distance KM']).copy()


def score_options(options, profit_weight=0.0, cost_per_km=None, distance_km_per_day=650.0):
    """Score hypothetical distance and optional cost proxies, not causal model predictions."""
    df = options.copy()
    df['Scenario Transit Days'] = df['Distance KM'] / distance_km_per_day
    df['Scenario Freight Cost'] = np.nan
    df['Scenario Net Profit'] = np.nan
    if cost_per_km is not None and cost_per_km >= 0:
        df['Scenario Freight Cost'] = df['Distance KM'] * cost_per_km
        df['Scenario Net Profit'] = df['Gross Profit'] - df['Scenario Freight Cost']
    df['Speed Score'] = 1 - df.groupby('Row ID')['Distance KM'].transform(
        lambda x: (x - x.min()) / (x.max() - x.min()) if x.max() > x.min() else pd.Series(0.0, index=x.index)
    )
    # Without an explicit freight assumption, profit weighting must not invent a profit ranking.
    if cost_per_km is None:
        df['Profit Score'] = np.nan
        df['Overall Score'] = df['Speed Score']
    else:
        df['Profit Score'] = 1 - df.groupby('Row ID')['Scenario Freight Cost'].transform(
            lambda x: (x - x.min()) / (x.max() - x.min()) if x.max() > x.min() else pd.Series(0.0, index=x.index)
        )
        w = float(np.clip(profit_weight, 0, 1))
        df['Overall Score'] = (1 - w) * df['Speed Score'] + w * df['Profit Score']
    return df


def ranked_recommendations(options):
    ranked = options.sort_values(['Row ID', 'Overall Score', 'Distance KM', 'Factory ID'], ascending=[True, False, True, True]).copy()
    ranked['Rank'] = ranked.groupby('Row ID').cumcount() + 1
    return ranked


def recommended_assignments(ranked):
    return ranked.loc[ranked['Rank'] == 1].copy()


def compare_scenarios(ranked, baseline_factory_id, alternative_factory_id):
    """Compare selected *hypothetical* baseline/alternative assignments for matching order lines."""
    current = ranked[ranked['Factory ID'] == baseline_factory_id].copy()
    alternative = ranked[ranked['Factory ID'] == alternative_factory_id].copy()
    if current.empty or alternative.empty:
        return pd.DataFrame()
    fields = ['Row ID', 'Distance KM', 'Scenario Transit Days', 'Scenario Freight Cost', 'Scenario Net Profit']
    comparison = current[fields].merge(alternative[fields], on='Row ID', suffixes=(' Baseline', ' Alternative'))
    comparison['Distance Difference KM'] = comparison['Distance KM Baseline'] - comparison['Distance KM Alternative']
    comparison['Transit Difference Days'] = comparison['Scenario Transit Days Baseline'] - comparison['Scenario Transit Days Alternative']
    comparison['Freight Cost Difference'] = comparison['Scenario Freight Cost Baseline'] - comparison['Scenario Freight Cost Alternative']
    return comparison
