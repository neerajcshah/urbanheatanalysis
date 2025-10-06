"""
Preprocessing script to compute Land Surface Temperature (LST) for San Francisco urban and rural buffer zones.
- Loads Band 10 GeoTIFF and MTL.txt
- Parses radiometric calibration constants
- Converts DN to radiance, then to temperature (Kelvin)
- Clips to SF boundary and rural buffer (50km)
- Saves urban and rural temperature rasters as GeoTIFFs
- Prints mean temperatures and difference
"""
import os
import rasterio
import numpy as np
import geopandas as gpd
from rasterio.mask import mask
from shapely.geometry import shape
from shapely.ops import unary_union
import json
import re

# --- File paths ---
data_dir = os.path.join(os.path.dirname(__file__), '../data/sf')
b10_path = os.path.join(data_dir, 'LC09_L1TP_044034_20250730_20250730_02_T1_B10.TIF')
mtl_path = os.path.join(data_dir, 'LC09_L1TP_044034_20250730_20250730_02_T1_MTL.txt')
sf_boundary_path = os.path.join(os.path.dirname(__file__), '../data/boundaries/sf_boundary.geojson')

urban_out = os.path.join(os.path.dirname(__file__), '../data/urban_temp.tif')
rural_out = os.path.join(os.path.dirname(__file__), '../data/rural_temp.tif')

# --- Parse MTL.txt for constants ---
def get_const(pattern, text):
    match = re.search(pattern, text)
    return float(match.group(1)) if match else None

with open(mtl_path) as f:
    mtl = f.read()
mult = get_const(r'RADIANCE_MULT_BAND_10\s*=\s*([\d.Ee+-]+)', mtl)
off = get_const(r'RADIANCE_ADD_BAND_10\s*=\s*([\d.Ee+-]+)', mtl)
k1 = get_const(r'K1_CONSTANT_BAND_10\s*=\s*([\d.Ee+-]+)', mtl)
k2 = get_const(r'K2_CONSTANT_BAND_10\s*=\s*([\d.Ee+-]+)', mtl)

# --- Load Band 10 raster ---
with rasterio.open(b10_path) as src:
    band10 = src.read(1)
    meta = src.meta.copy()
    crs = src.crs

# --- Load SF boundary ---
sf = gpd.read_file(sf_boundary_path)
sf = sf.to_crs(crs)

# --- Create rural buffer (50km) ---
buffer_km = 50000
rural_geom = sf.buffer(buffer_km).difference(unary_union(sf.geometry))
rural = gpd.GeoDataFrame({"geometry": rural_geom}, crs=sf.crs)

# --- Mask for SF (urban) ---
with rasterio.open(b10_path) as src:
    urban_img, urban_transform = mask(src, sf.geometry, crop=True)

urban_temp = k2 / np.log((k1 / (urban_img[0] * mult + off)) + 1)

# --- Mask for rural ---
with rasterio.open(b10_path) as src:
    rural_img, rural_transform = mask(src, rural.geometry, crop=True)

rural_temp = k2 / np.log((k1 / (rural_img[0] * mult + off)) + 1)

# --- Save outputs as GeoTIFFs ---
meta.update({"dtype": 'float32', "count": 1})

# Save urban
meta["transform"] = urban_transform
meta["height"] = urban_temp.shape[0]
meta["width"] = urban_temp.shape[1]
with rasterio.open(urban_out, 'w', **meta) as dst:
    dst.write(urban_temp.astype('float32'), 1)

# Save rural
meta["transform"] = rural_transform
meta["height"] = rural_temp.shape[0]
meta["width"] = rural_temp.shape[1]
with rasterio.open(rural_out, 'w', **meta) as dst:
    dst.write(rural_temp.astype('float32'), 1)

# --- Print mean temperatures ---
ur_mean = np.nanmean(urban_temp)
ru_mean = np.nanmean(rural_temp)
print(f'Urban mean temp: {ur_mean:.2f} K')
print(f'Rural mean temp: {ru_mean:.2f} K')
print(f'Urban-Rural difference: {ur_mean - ru_mean:.2f} K')
