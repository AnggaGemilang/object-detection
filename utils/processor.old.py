import os
import rasterio
from rasterio.windows import Window
import numpy as np
import json

from utils.geo_utils import tile_bounds_to_geo, bbox_coords_from_global
from utils.gradio_client_utils import request_detect

TEMP_DIR = "tiles"
os.makedirs(TEMP_DIR, exist_ok=True)

def process_tiff(tiff_path, out_geojson, tile_size, overlap, api_url, model):
    features = []
    tiles = 0
    tiles_detected = 0
    detections_total = 0

    with rasterio.open(tiff_path) as src:
        width, height = src.width, src.height
        step = int(tile_size * (1 - overlap))

        for y in range(0, height, step):
            for x in range(0, width, step):
                tiles += 1

                w = min(tile_size, width - x)
                h = min(tile_size, height - y)

                tile_path = f"{TEMP_DIR}/tile_{x}_{y}.png"
                tile = src.read(window=Window(x, y, w, h)).transpose(1, 2, 0)

                if tile.dtype != np.uint8:
                    tile = np.clip(tile, 0, 255).astype(np.uint8)

                profile = {"driver": "PNG", "height": h, "width": w, "count": tile.shape[2], "dtype": "uint8"}
                with rasterio.open(tile_path, "w", **profile) as dst:
                    for b in range(tile.shape[2]):
                        dst.write(tile[:, :, b], b + 1)

                preds = request_detect(tile_path, api_url, model)
                os.remove(tile_path)

                if not preds:
                    print(f"[NO DETECTION] Tile {x},{y}")
                    continue

                tiles_detected += 1

                for p in preds:
                    xmin, ymin, xmax, ymax = p["bbox"]
                    gxmin, gymin, gxmax, gymax = tile_bounds_to_geo(src, x + xmin, y + ymin, xmax - xmin, ymax - ymin)

                    features.append({
                        "type": "Feature",
                        "geometry": {"type": "Polygon", "coordinates": [bbox_coords_from_global(gxmin, gymin, gxmax, gymax)]},
                        "properties": {
                            "class": p.get("class", p.get("label", "object")),
                            "confidence": p.get("confidence"),
                            "style": {"stroke": "red", "stroke-width": 2, "fill": "transparent"},
                        },
                    })
                    detections_total += 1

    with open(out_geojson, "w") as f:
        json.dump({"type": "FeatureCollection", "features": features}, f, indent=2)

    print("\n===== SUMMARY =====")
    print(f"Tiles processed     : {tiles}")
    print(f"Tiles with detection: {tiles_detected}")
    print(f"Total detections    : {detections_total}")
    print("GeoJSON saved       :", out_geojson)
