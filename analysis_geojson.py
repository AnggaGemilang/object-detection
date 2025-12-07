import json
from shapely.geometry import shape
from pyproj import Geod

geojson = {

"road_damage": {

"type": "FeatureCollection",

"features": [

{

"type": "Feature",

"properties": {

"name": "Bomber (Retak Besar)",

"confidence": 0.85

},

"geometry": {

"type": "Polygon",

"coordinates": [[

[95.319100, 5.553500], # Titik 1 (Lon, Lat)

[95.319200, 5.553500], # Titik 2

[95.319200, 5.553400], # Titik 3

[95.319100, 5.553400], # Titik 4

[95.319100, 5.553500] # Kembali ke Titik 1 (Loop tertutup)

]]

}

},

{

"type": "Feature",

"properties": {

"name": "Pothole (Lubang)",

"confidence": 0.92

},

"geometry": {

"type": "Polygon",

"coordinates": [[

[95.319300, 5.553600],

[95.319350, 5.553600],

[95.319350, 5.553550],

[95.319300, 5.553550],

[95.319300, 5.553600]

]]

}

}

]

},

"house_damage": {

"type": "FeatureCollection",

"features": [

{

"type": "Feature",

"properties": {

"name": "Bomber (Retak Besar)",

"confidence": 0.85

},

"geometry": {

"type": "Polygon",

"coordinates": [[

[95.319100, 5.553500], # Titik 1 (Lon, Lat)

[95.319200, 5.553500], # Titik 2

[95.319200, 5.553400], # Titik 3

[95.319100, 5.553400], # Titik 4

[95.319100, 5.553500] # Kembali ke Titik 1 (Loop tertutup)

]]

}

},

{

"type": "Feature",

"properties": {

"name": "Pothole (Lubang)",

"confidence": 0.92

},

"geometry": {

"type": "Polygon",

"coordinates": [[

[95.319300, 5.553600],

[95.319350, 5.553600],

[95.319350, 5.553550],

[95.319300, 5.553550],

[95.319300, 5.553600]

]]

}

}

]

}

}

def calculate_total_area(geo_data, key_name):
    # Inisialisasi Geod dengan model bumi WGS84
    geod = Geod(ellps="WGS84")
    total_area = 0.0
    
    # Cek apakah key ada
    if key_name not in geo_data:
        return 0.0
    
    features = geo_data[key_name]['features']
    
    for feature in features:
        # Mengubah geometry GeoJSON menjadi objek Shapely
        geom = shape(feature['geometry'])
        
        # Ekstrak koordinat x (lon) dan y (lat)
        lons, lats = geom.exterior.xy
        
        # Hitung area geodesik (mempertimbangkan kelengkungan bumi)
        # Fungsi ini mengembalikan (area, perimeter)
        area, perimeter = geod.polygon_area_perimeter(lons, lats)
        
        # Ambil nilai absolute karena urutan titik (winding order) bisa menghasilkan nilai negatif
        total_area += abs(area)
        
    return total_area

# Eksekusi
luas_road_damage = calculate_total_area(geojson, "house_damage")
print(f"Total Luas: {luas_road_damage:.2f} m²")