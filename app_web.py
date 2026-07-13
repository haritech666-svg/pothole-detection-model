from flask import Flask, render_template, send_from_directory
import pandas as pd
import folium
import os

app = Flask(__name__)

def create_pothole_map():
    csv_file = 'road_damage_report.csv'
    if not os.path.exists(csv_file):
        return None
    
    # 1. Load data with forced header cleaning
    df = pd.read_csv(csv_file)
    df.columns = df.columns.str.strip() 

    # 2. Dynamic map centering based on detections
    if not df.empty:
        start_lat = df['Latitude'].iloc[-1]
        start_lon = df['Longitude'].iloc[-1]
    else:
        start_lat, start_lon = 10.6385, 78.7495 # Default to SRM Trichy

    m = folium.Map(location=[start_lat, start_lon], zoom_start=18)

    # 3. Add Satellite Layer
    folium.TileLayer(
        tiles='https://mt1.google.com/vt/lyrs=y&x={x}&y={y}&z={z}',
        attr='Google Satellite',
        name='Google Satellite Hybrid'
    ).add_to(m)

    # 4. Error-proof plotting loop
    for _, row in df.iterrows():
        try:
            # Explicitly cast to float to handle CSV string data
            pixel_val = float(row['Area_Pixel'])
            color = 'red' if pixel_val > 8000 else 'orange'
            
            folium.Marker(
                location=[row['Latitude'], row['Longitude']],
                popup=f"ID: {row['ID']}<br>Area: {pixel_val}px",
                icon=folium.Icon(color=color, icon='warning')
            ).add_to(m)
        except KeyError:
            print("Warning: 'Area_Pixel' column missing in this row.")
            continue

    return m._repr_html_()

@app.route('/')
def index():
    map_html = create_pothole_map()
    if map_html:
        return render_template('index.html', pothole_map=map_html)
    return "<h1>No detection data found. Run app.py first!</h1>"

if __name__ == '__main__':
    # Run on your local IP so you can open it on ym..........................................
    # our phone during the demo
    app.run(debug=True, host='0.0.0.0', port=5000)