from pathlib import Path
import pandas as pd
from dashboard.locations import STATE_POINTS

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'


def load_data():
    source = DATA / 'processed' / 'cleaned_orders.csv'
    if not source.exists():
        source = DATA / 'Nassau Candy Distributor.csv'
    orders = pd.read_csv(source, dtype={'Product ID': str, 'Row ID': str})
    factories = pd.read_csv(DATA / 'factories.csv', dtype={'Factory ID': str})
    mapping = pd.read_csv(DATA / 'factory_product_mapping.csv', dtype={'Factory ID': str, 'Product ID': str})

    for col in ('Order Date', 'Ship Date'):
        if col in orders:
            if source.name == 'Nassau Candy Distributor.csv':
                orders[col] = pd.to_datetime(orders[col], format='%d-%m-%Y', errors='coerce')
            else:
                orders[col] = pd.to_datetime(orders[col], errors='coerce')
    if 'Shipping Days' not in orders:
        orders['Shipping Days'] = (orders['Ship Date'] - orders['Order Date']).dt.days
    for col in ('Units', 'Sales', 'Gross Profit', 'Cost', 'Shipping Days'):
        orders[col] = pd.to_numeric(orders[col], errors='coerce')
    for col in ('Latitude', 'Longitude', 'Capacity'):
        factories[col] = pd.to_numeric(factories[col], errors='coerce')
    if factories['Factory ID'].duplicated().any():
        raise ValueError('Factory IDs must be unique.')
    if mapping[['Factory ID', 'Product ID']].duplicated().any():
        mapping = mapping.drop_duplicates(['Factory ID', 'Product ID'])
    unknown = set(mapping['Factory ID']) - set(factories['Factory ID'])
    if unknown:
        raise ValueError(f'Mapping refers to unknown factories: {unknown}')
    orders['Destination Latitude'] = orders['State/Province'].map(lambda s: STATE_POINTS.get(s, (float('nan'), float('nan')))[0])
    orders['Destination Longitude'] = orders['State/Province'].map(lambda s: STATE_POINTS.get(s, (float('nan'), float('nan')))[1])
    return orders, factories, mapping
