import numpy as np
import pandas as pd


def risk_table(recommendations, factories):
    if recommendations.empty:
        return pd.DataFrame()
    work = recommendations.copy()
    work['Month'] = pd.to_datetime(work['Order Date'], errors='coerce').dt.to_period('M').astype(str)
    work['Units'] = pd.to_numeric(work['Units'], errors='coerce').fillna(0)
    usage = work.groupby(['Factory ID', 'Factory Name', 'Month'], as_index=False)['Units'].sum()
    usage = usage.merge(factories[['Factory ID', 'Capacity']], on='Factory ID', how='left')
    usage['Utilization %'] = 100 * usage['Units'] / usage['Capacity'].replace(0, np.nan)
    usage['Capacity Alert'] = np.where(usage['Capacity'].isna() | (usage['Capacity'] <= 0), 'Unknown capacity', np.where(usage['Utilization %'] > 100, 'Over assumed capacity', np.where(usage['Utilization %'] > 85, 'Near assumed capacity', 'Within assumed capacity')))
    return usage.sort_values('Utilization %', ascending=False)


def data_warnings(orders, options):
    warnings = []
    if orders['Shipping Days'].median() > 90:
        warnings.append('Historical shipping dates imply a median shipping duration over 90 days. Verify source dates before relying on prediction results.')
    missing = orders['Destination Latitude'].isna().sum()
    if missing:
        warnings.append(f'{missing} order lines have no state/province coordinate reference.')
    covered = options['Row ID'].nunique()
    if covered < orders['Row ID'].nunique():
        warnings.append(f'{orders["Row ID"].nunique() - covered} order lines lack an eligible factory or destination coordinates.')
    warnings.append('Factory sites, product eligibility, and monthly capacities are simulated; no original factory assignment is recorded.')
    return warnings
