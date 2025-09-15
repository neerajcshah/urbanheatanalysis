import rasterio
import numpy as np
import geopandas as gpd
import matplotlib.pyplot as plt
from rasterio.plot import show
from rasterio.mask import mask
import re
from shapely.geometry import box
from shapely.ops import unary_union

# 1. Load Band 10
b10_path = 'LC09_L1TP_044034_20250730_20250730_02_T1_B10.TIF'
mtl_path = 'LC09_L1TP_044034_20250730_20250730_02_T1_MTL.txt'

with rasterio.open(b10_path) as src:
    band10 = src.read(1)
    b10_meta = src.meta
    show(src, title='Band 10 (Thermal)')

# 2. Parse MTL.txt for conversion constants
with open(mtl_path) as f:
    mtl = f.read()

def get_const(pattern):
    match = re.search(pattern, mtl)
    return float(match.group(1)) if match else None

mult = get_const(r'RADIANCE_MULT_BAND_10\s*=\s*([\d.Ee+-]+)')
off = get_const(r'RADIANCE_ADD_BAND_10\s*=\s*([\d.Ee+-]+)')
k1 = get_const(r'K1_CONSTANT_BAND_10\s*=\s*([\d.Ee+-]+)')
k2 = get_const(r'K2_CONSTANT_BAND_10\s*=\s*([\d.Ee+-]+)')

# 3. Convert DN to radiance, then to temperature (Kelvin)
radiance = band10 * mult + off
temp_kelvin = k2 / np.log((k1 / radiance) + 1)

plt.figure()
plt.imshow(temp_kelvin, cmap='inferno')
plt.colorbar(label='Temperature (K)')
plt.title('Land Surface Temperature (Kelvin)')
plt.show()

# 4. Create SF boundary and rural buffer
sf_bounds = box(-123.0, 37.6, -122.3, 37.9)
sf = gpd.GeoDataFrame({"geometry": [sf_bounds]}, crs="EPSG:4326")
sf = sf.to_crs(b10_meta['crs'])

buffer_km = 50000  # meters
rural_geom = sf.buffer(buffer_km).difference(unary_union(sf.geometry))
rural = gpd.GeoDataFrame({"geometry": rural_geom}, crs=sf.crs)

# 5. Mask for SF (urban)
with rasterio.open(b10_path) as src:
    urban_img, _ = mask(src, sf.geometry, crop=True)

urban_temp = k2 / np.log((k1 / (urban_img[0] * mult + off)) + 1)

plt.figure()
plt.imshow(urban_temp, cmap='inferno')
plt.colorbar(label='Temperature (K)')
plt.title('SF Land Surface Temperature (Kelvin)')
plt.show()

# 6. Mask for rural
with rasterio.open(b10_path) as src:
    rural_img, _ = mask(src, rural.geometry, crop=True)

rural_temp = k2 / np.log((k1 / (rural_img[0] * mult + off)) + 1)

plt.figure()
plt.imshow(rural_temp, cmap='inferno')
plt.colorbar(label='Temperature (K)')
plt.title('Rural Land Surface Temperature (Kelvin)')
plt.show()

# 7. Compare means (urban heat island effect)
ur_mean = np.nanmean(urban_temp)
ru_mean = np.nanmean(rural_temp)
print(f'Urban mean temp: {ur_mean:.2f} K')
print(f'Rural mean temp: {ru_mean:.2f} K')
print(f'Urban-Rural difference: {ur_mean - ru_mean:.2f} K')
