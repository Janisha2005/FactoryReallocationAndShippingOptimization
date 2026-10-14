"""Helpers used by the product-level simulator."""
import pandas as pd
from dashboard.optimization import ranked_recommendations


def factory_comparison(options, product_id):
    rows = options[options['Product ID'] == product_id].copy()
    if rows.empty:
        return pd.DataFrame()
    result = rows.groupby(['Factory ID', 'Factory Name'], as_index=False).agg(
        Order_Lines=('Row ID', 'nunique'),
        Average_Distance_KM=('Distance KM', 'mean'),
        Average_Scenario_Days=('Scenario Transit Days', 'mean'),
        Average_Scenario_Freight_Cost=('Scenario Freight Cost', 'mean')
    )
    return result.sort_values('Average_Distance_KM')
