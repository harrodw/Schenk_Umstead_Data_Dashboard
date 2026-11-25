# Schenck Forest + Umstead State Park camera-trap dashboard

Open `index.html` to view it (needs internet for the map tiles).

## Publish on GitHub Pages
1. Put this whole folder in a GitHub repository (keep the folder structure: `index.html`, `data/`, `img/`, `vendor/`).
2. Repository **Settings → Pages**, choose the branch and the folder that contains `index.html`.

## Add or change photos and species text
Edit `data/species.js`. For each species set `img` (card photo), `imgFull` (opens when clicked), `focus` (where the photo is anchored), and `credit` (photographer). Put image files in `img/`.

## Update the data
`build_data.py` rebuilds `data/dashboard-data.js` from the two CSVs:
`python3 build_data.py deployments_cleaned.csv sequences_cleaned.csv data deployments_2024.csv deployments_2026.csv`
(needs pandas, numpy, scipy, statsmodels). Settings at the top of the script: site radius (50 m), model thresholds, and `COORD_DECIMALS` (3 = about 100 m; 5 = exact camera positions).
`data/qc_report.txt` lists everything that was excluded and why.

## Included libraries (in `vendor/`, with their licenses)
Leaflet 1.9.4, Leaflet.heat 1.0.1, Chart.js 4.4.1. Basemap tiles load from OpenStreetMap.
