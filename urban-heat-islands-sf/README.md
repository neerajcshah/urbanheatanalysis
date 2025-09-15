# Urban Heat Island Analysis for San Francisco

This project analyzes the urban heat island effect in San Francisco using Landsat 9 thermal band data.

## Project Structure
- `data/` - Raw and processed data (not checked in)
- `data/boundaries/` - GeoJSON boundary files
- `notebooks/` - Jupyter notebooks for exploration
- `processing/compute_lst.py` - Preprocessing script to compute land surface temperature (LST)
- `webapp/app.py` - Dash app for interactive visualization

## Setup Instructions
1. Install requirements:
   ```
   pip install -r requirements.txt
   ```
2. Download Landsat 9 scene (Path 44 / Row 34) from USGS EarthExplorer.
3. Place Band 10 GeoTIFF and MTL.txt in `data/`.
4. Place San Francisco boundary GeoJSON in `data/boundaries/sf_boundary.geojson`.

## How to Run
- Preprocess data:
  ```
  python processing/compute_lst.py
  ```
- Launch interactive map:
  ```
  python webapp/app.py
  ```
- Explore the pipeline in the notebook in `notebooks/`.
