from flask import Flask, jsonify
import rasterio
import numpy as np
import os
from flask_cors import CORS

app = Flask(__name__)
CORS(app)
data_dir = os.path.join(os.path.dirname(__file__), '../data')

urban_path = os.path.join(data_dir, 'urban_temp.tif')
rural_path = os.path.join(data_dir, 'rural_temp.tif')

# --- Helper to load raster and flatten ---
def load_raster(path):
    with rasterio.open(path) as src:
        arr = src.read(1)
        arr[arr == src.nodata] = np.nan
    return arr

# --- Statistics ---
def get_stats(arr):
    arr_flat = arr.flatten()
    arr_flat = arr_flat[~np.isnan(arr_flat)]
    return {
        'mean': float(np.nanmean(arr_flat)),
        'std': float(np.nanstd(arr_flat)),
        'min': float(np.nanmin(arr_flat)),
        'max': float(np.nanmax(arr_flat))
    }

@app.route('/api/summary')
def summary():
    urban = load_raster(urban_path)
    rural = load_raster(rural_path)
    stats_urban = get_stats(urban)
    stats_rural = get_stats(rural)
    diff = stats_urban['mean'] - stats_rural['mean']
    return jsonify({
        'urban': stats_urban,
        'rural': stats_rural,
        'urban_rural_diff': diff
    })

@app.route('/api/histogram')
def histogram():
    urban = load_raster(urban_path)
    rural = load_raster(rural_path)
    arr_urban = urban.flatten()[~np.isnan(urban.flatten())]
    arr_rural = rural.flatten()[~np.isnan(rural.flatten())]
    hist_urban, bins_urban = np.histogram(arr_urban, bins=50)
    hist_rural, bins_rural = np.histogram(arr_rural, bins=50)
    return jsonify({
        'urban': {'hist': hist_urban.tolist(), 'bins': bins_urban.tolist()},
        'rural': {'hist': hist_rural.tolist(), 'bins': bins_rural.tolist()}
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)
