#!/usr/bin/env python3
import rasterio
import numpy as np
from PIL import Image
import os
from utils.gradio_client_utils import request_detect
from utils.geo_utils import read_tile, tile_bounds_to_geo, bbox_coords_from_global, segments_to_geo_coords
from utils.gradio_client_utils import request_detect, request_detect_pair
import json
import shutil
    
def process_tiff(current_path, previous_path, tile_size=640, overlap=0.2, threshold=0.9):       
    cv_models = [
        {"name": "building_segmentation", "host": "http://192.168.17.57:7862", "api_model": "/building_segmentation"},
    ]

    # {"name": "road_damage", "host": "http://192.168.17.57:7860", "api_model": "/detect_damage"}  

    # {"name": "building_change", "host": "http://192.168.17.57:7861", "api_model": "/building_change_detection"},
    # {"name": "flood_change", "host": "http://192.168.17.57:7861", "api_model": "/flood_change_detection"},
    # {"name": "deforestation_change", "host": "http://192.168.17.57:7861", "api_model": "/deforestation_change_detection"},    

    # {"name": "forest_segmentation", "host": "http://192.168.17.57:7862", "api_model": "/forest_segmentation"},
    # {"name": "water_segmentation", "host": "http://192.168.17.57:7862", "api_model": "/water_segementation"},
    # {"name": "building_segmentation", "host": "http://192.168.17.57:7862", "api_model": "/building_segmentation"},
    
    out_cur = "tiles/current"
    out_prev = "tiles/previous"
    features = {}
    tempFeatures = []

    # print("===== Slicing Started =====")

    src_cur = rasterio.open(current_path)
    src_prev = rasterio.open(previous_path)
    # print('cur_width',src_cur.width)
    # print('cur_height',src_prev.height )
    # print('prev_width',src_prev.width )
    # print('prev_height',src_prev.height )
    
    # if src_cur.width != src_prev.width or src_cur.height != src_prev.height:
    #     raise ValueError("CURRENT and PREVIOUS TIFF must have the SAME resolution!")

    # width, height = src_cur.width, src_cur.height
    # stride = int(tile_size * (1 - overlap))

    # print(f"CURRENT  : {current_path}")
    # print(f"PREVIOUS : {previous_path}")
    # print(f"SIZE     : {width}x{height} | TILE {tile_size} | STRIDE {stride}")

    # os.makedirs(out_cur, exist_ok=True)
    # os.makedirs(out_prev, exist_ok=True)

    # tile_index = 0

    # for y in range(0, height, stride):
    #     for x in range(0, width, stride):
    #         # Current Tile
    #         tile_cur = read_tile(src_cur, x, y, tile_size, width, height)
    #         if tile_cur is None:
    #             continue

    #         black_mask = np.all(tile_cur == 0, axis=2)
    #         black_ratio = black_mask.sum() / black_mask.size

    #         # skip both current & previousn if black ratio is higher than threshold
    #         if black_ratio >= threshold:
    #             print(f"Skip tile ({x},{y}) — CURRENT black {black_ratio:.2%}")
    #             continue

    #         # Previous Tile
    #         tile_prev = read_tile(src_prev, x, y, tile_size, width, height)

    #         fn_cur = f"{out_cur}/current_tile_{tile_index:04d}_{x}_{y}.png"
    #         fn_prev = f"{out_prev}/prev_tile_{tile_index:04d}_{x}_{y}.png"

    #         Image.fromarray(tile_cur).save(fn_cur)
    #         Image.fromarray(tile_prev).save(fn_prev)

    #         print(f"Saved CURRENT : {fn_cur}")
    #         print(f"Saved PREV    : {fn_prev}")

    #         tile_index += 1

    # Slicing Done
    prev_tiles = os.listdir(out_prev)
    prev_tiles.sort()

    curr_tiles = os.listdir(out_cur)
    curr_tiles.sort()

    prev_tiles = [f for f in prev_tiles if f.startswith("prev_tile_")]
    curr_tiles = [f for f in curr_tiles if f.startswith("current_tile_")]
    
    assert len(curr_tiles) == len(prev_tiles), "Jumlah curr dan prev tidak sama!"

    print("===== Analysis Started =====")

    # Iterate set of tile each model
    for cv_model in cv_models:
        print("cv model 1")

        for curr_file, prev_file in zip(curr_tiles, prev_tiles):
            print("tile 1")

            curr_path = os.path.join(out_cur, curr_file)
            prev_path = os.path.join(out_prev, prev_file)

            filename_no_ext = os.path.splitext(curr_file)[0]
            parts = filename_no_ext.split('_')
            
            x = int(parts[3])
            y = int(parts[4])

            print("tile 2", cv_model["name"])

            preds = None

            if cv_model["name"] == "forest_segmentation" or cv_model["name"] == "water_segmentation" or cv_model["name"] == "building_segmentation":
                print("tile 3.1", curr_path)
                preds = request_detect(curr_path, cv_model["host"], cv_model["api_model"])
                    
            else:
                print("tile 3.2")
                preds = request_detect_pair(prev_path, curr_path, cv_model["host"], cv_model["api_model"])

            print("tile 4", preds)

            if not preds:
                print(f"[NO DETECTION] Tile")
                continue        

            for p in preds:
                if "segments" not in p:
                    print(f"[NO SEGMENTS] Tile")
                    continue

                xs = p["segments"].get("x", [])
                ys = p["segments"].get("y", [])

                if not xs or not ys:
                    continue

                coords = segments_to_geo_coords(
                    dataset=src_cur,
                    tile_origin_x=x,
                    tile_origin_y=y,
                    xs=p["segments"]["x"],
                    ys=p["segments"]["y"],
                    close_ring=True,
                    to_epsg4326=True
                )

                tempFeatures.append({
                    "type": "Feature",
                    "geometry": {
                        "type": "Polygon",
                        "coordinates": coords
                    },
                    "properties": {
                        "class": p.get("class", p.get("label", "object")),
                        "confidence": p.get("confidence"),
                        "style": {"stroke": "red", "stroke-width": 2, "fill": "transparent"},
                    }                            
                })       

        features[cv_model["name"]] = {"type": "FeatureCollection", "features": tempFeatures}                
        tempFeatures = []
    
    if features.__len__() != 0:
        with open("output.geojson", "w") as f:
            json.dump(features, f, indent=2)

    # print("===== Clean Up Started =====")

    # shutil.rmtree(out_cur)
    # shutil.rmtree(out_prev)
