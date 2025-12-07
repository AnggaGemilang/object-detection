#!/usr/bin/env python3
import argparse
import rasterio
from rasterio.windows import Window
import numpy as np
from PIL import Image
import os

def normalize_tile(tile):
    if tile.dtype != np.uint8:
        tile = tile.astype(np.float32)
        m = tile.max()
        if m > 0:
            tile = (tile / m) * 255
        tile = tile.astype(np.uint8)
    if tile.shape[2] == 1:
        tile = np.repeat(tile, 3, axis=2)
    return tile

def read_tile(src, x, y, tile_size, width, height):
    x2 = min(x + tile_size, width)
    y2 = min(y + tile_size, height)
    win = Window.from_slices((y, y2), (x, x2))
    tile = src.read(window=win)
    if tile.size == 0:
        return None
    tile = np.moveaxis(tile, 0, 2)
    return normalize_tile(tile)

def slice_dual_tiff(current_path, previous_path, tile_size=640, overlap=0.2, threshold=0.9):
    src_cur = rasterio.open(current_path)
    src_prev = rasterio.open(previous_path)
    print('cur_width',src_cur.width)
    print('cur_height',src_prev.height )
    print('prev_width',src_prev.width )
    print('prev_height',src_prev.height )
    if src_cur.width != src_prev.width or src_cur.height != src_prev.height:
        raise ValueError("CURRENT and PREVIOUS TIFF must have the SAME resolution!")

    width, height = src_cur.width, src_cur.height
    stride = int(tile_size * (1 - overlap))

    print(f"CURRENT  : {current_path}")
    print(f"PREVIOUS : {previous_path}")
    print(f"SIZE     : {width}x{height} | TILE {tile_size} | STRIDE {stride}")

    out_cur = "tiles/current"
    out_prev = "tiles/previous"
    os.makedirs(out_cur, exist_ok=True)
    os.makedirs(out_prev, exist_ok=True)

    tile_index = 0

    for y in range(0, height, stride):
        for x in range(0, width, stride):
            # ==== CURRENT TILE ====
            tile_cur = read_tile(src_cur, x, y, tile_size, width, height)
            if tile_cur is None:
                continue

            black_mask = np.all(tile_cur == 0, axis=2)
            black_ratio = black_mask.sum() / black_mask.size

            if black_ratio >= threshold:
                print(f"Skip tile ({x},{y}) — CURRENT black {black_ratio:.2%}")
                continue  # skip both current & previous

            # ==== PREVIOUS TILE ====
            tile_prev = read_tile(src_prev, x, y, tile_size, width, height)

            fn_cur = f"{out_cur}/tile_{tile_index:04d}_{x}_{y}.png"
            fn_prev = f"{out_prev}/tile_{tile_index:04d}_{x}_{y}.png"

            Image.fromarray(tile_cur).save(fn_cur)
            Image.fromarray(tile_prev).save(fn_prev)

            print(f"Saved CURRENT : {fn_cur}")
            print(f"Saved PREV    : {fn_prev}")

            tile_index += 1

    print(f"✔ Done slicing. Total kept tiles: {tile_index}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Slice dual TIFF (current & previous) into PNG tiles")
    parser.add_argument("--current", required=True, help="Path to CURRENT .tif file")
    parser.add_argument("--previous", required=True, help="Path to PREVIOUS .tif file")
    parser.add_argument("-s", "--tile_size", type=int, default=640, help="Tile size")
    parser.add_argument("-t", "--threshold", type=float, default=0.9, help="Threshold black tile ratio")
    parser.add_argument("-o", "--overlap", type=float, default=0.2, help="Overlap ratio")

    args = parser.parse_args()
    slice_dual_tiff(args.current, args.previous, args.tile_size, args.overlap, args.threshold)
