import plotly.express as px


def factory_chart(recommendations):
    counts = recommendations.groupby('Factory Name', as_index=False)['Row ID'].nunique()
    counts = counts.rename(columns={'Row ID': 'Order Lines'})
    return px.bar(counts, x='Factory Name', y='Order Lines', title='Recommended order lines by factory')


def distance_chart(recommendations):
    return px.histogram(recommendations, x='Distance KM', nbins=35, title='Recommended straight-line distances')


def factory_map(factories):
    return px.scatter_geo(factories, lat='Latitude', lon='Longitude', hover_name='Factory Name', scope='north america', title='Simulated facility locations')
