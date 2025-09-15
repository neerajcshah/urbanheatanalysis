"""
Dash app to visualize urban and rural land surface temperature (LST) maps for San Francisco.
- Loads processed GeoTIFFs (urban_temp.tif, rural_temp.tif)
- Displays them on a web map with toggle
- Shows histogram and mean temperature values
"""
import dash
from dash import dcc, html, Input, Output
import plotly.express as px
import plotly.graph_objects as go
import rasterio
import numpy as np
import os

app = dash.Dash(__name__)
data_dir = os.path.join(os.path.dirname(__file__), '../data')
ur_path = os.path.join(data_dir, 'urban_temp.tif')
ru_path = os.path.join(data_dir, 'rural_temp.tif')

# --- Helper to load raster ---
def load_raster(path):
    with rasterio.open(path) as src:
        arr = src.read(1)
        arr[arr == src.nodata] = np.nan
        bounds = src.bounds
        return arr, bounds, src.crs

urban_temp, urban_bounds, _ = load_raster(ur_path)
rural_temp, rural_bounds, _ = load_raster(ru_path)

# --- Layout ---
app.layout = html.Div([
    html.H1("Urban Heat Island Analysis: San Francisco"),
    dcc.RadioItems(
        id='region',
        options=[
            {'label': 'Urban (SF)', 'value': 'urban'},
            {'label': 'Rural Buffer', 'value': 'rural'}
        ],
        value='urban',
        inline=True
    ),
    dcc.Graph(id='temp-map'),
    dcc.Graph(id='histogram'),
    html.Div(id='stats')
])

# --- Callbacks ---
@app.callback(
    Output('temp-map', 'figure'),
    Output('histogram', 'figure'),
    Output('stats', 'children'),
    Input('region', 'value')
)
def update_output(region):
    if region == 'urban':
        arr, bounds = urban_temp, urban_bounds
        title = 'Urban (SF) Land Surface Temperature'
    else:
        arr, bounds = rural_temp, rural_bounds
        title = 'Rural Buffer Land Surface Temperature'
    arr_flat = arr.flatten()
    arr_flat = arr_flat[~np.isnan(arr_flat)]
    mean_temp = np.nanmean(arr_flat)
    # Map
    fig_map = px.imshow(arr, color_continuous_scale='inferno',
                        origin='upper',
                        aspect='auto',
                        labels={'color': 'Temp (K)'},
                        title=title)
    # Histogram
    fig_hist = go.Figure()
    fig_hist.add_trace(go.Histogram(x=arr_flat, nbinsx=50, marker_color='orange'))
    fig_hist.update_layout(title='Pixel Temperature Histogram', xaxis_title='Temperature (K)', yaxis_title='Count')
    # Stats
    stats = f"Mean temperature: {mean_temp:.2f} K"
    if region == 'urban':
        ru_mean = np.nanmean(rural_temp.flatten()[~np.isnan(rural_temp.flatten())])
        stats += f" | Urban-Rural diff: {mean_temp - ru_mean:.2f} K"
    else:
        ur_mean = np.nanmean(urban_temp.flatten()[~np.isnan(urban_temp.flatten())])
        stats += f" | Urban-Rural diff: {ur_mean - mean_temp:.2f} K"
    return fig_map, fig_hist, stats

if __name__ == '__main__':
    app.run_server(debug=True)
