import pandas as pd
import folium
import os

# 1. SETUP AND FILE VERIFICATION
csv_file = 'road_damage_report.csv'
output_html = 'Pothole_Map_Report.html'

if not os.path.exists(csv_file):
    print(f"Error: {csv_file} not found. Please run your detection script (app.py) first.")
else:
    # 2. DATA LOADING & PREPROCESSING
    print(f"Loading data from {csv_file}...")
    df = pd.read_csv(csv_file)
    
    # CRITICAL: Strip any hidden spaces in column names to prevent KeyError
    df.columns = df.columns.str.strip()

    # 3. INITIALIZE MAP
    # Centered at SRM Trichy / Anna University area coordinates
    m = folium.Map(location=[10.6385, 78.7495], zoom_start=18)

    # 4. ADD GOOGLE SATELLITE HYBRID TILES[cite: 5]
    # This provides live road-labeled satellite imagery for professional reporting
    google_satellite = 'https://mt1.google.com/vt/lyrs=y&x={x}&y={y}&z={z}'
    folium.TileLayer(
        tiles=google_satellite,
        attr='Google Satellite Hybrid',
        name='Google Satellite',
        overlay=False,
        control=True
    ).add_to(m)

    # 5. GEOSPATIAL FUSION: PLOTTING HAZARDS[cite: 5]
    # This loop processes the data fused from your mobile GPS and AI inference
    for index, row in df.iterrows():
        try:
            # Severity-based color coding logic[cite: 5]
            # Red for high-risk potholes (Area > 8000px), Orange for minor damage
            area = float(row['Area_Pixel'])
            severity_color = 'red' if area > 8000 else 'orange'
            
            # Create interactive Marker with Coordinates and Metadata[cite: 5]
            folium.Marker(
                location=[row['Latitude'], row['Longitude']],
                popup=(
                    f"<b>Hazard ID:</b> {row['ID']}<br>"
                    f"<b>Severity:</b> {row['Severity']}<br>"
                    f"<b>Pixel Area:</b> {area} px<br>"
                    f"<b>GPS:</b> {row['Latitude']}, {row['Longitude']}"
                ),
                tooltip=f"ID {row['ID']} - Severity: {row['Severity']}",
                icon=folium.Icon(color=severity_color, icon='warning', prefix='fa')
            ).add_to(m)
        except Exception as e:
            print(f"Skipping row {index} due to error: {e}")

    # 6. EXPORT FINAL MUNICIPAL DASHBOARD[cite: 5]
    m.save(output_html)
    print(f"\n--- SUCCESS ---")
    print(f"Total Hazards Processed: {len(df)}")
    print(f"Municipal Dashboard generated as: {output_html}")
    print(f"Coordinates utilized: SRM Trichy Campus [10.6385, 78.7495]")