#!/usr/bin/env python3
import argparse
import rasterio
from rasterio.windows import Window
import numpy as np
from PIL import Image
import os

def slice_tiff(path, tile_size=640, overlap=0.2, threshold=0.9):
    stride = int(tile_size * (1 - overlap))

    # load TIFF
    src = rasterio.open(path)
    width, height = src.width, src.height
    print(f"TIFF: {path} | Size: {width}x{height} | Tile: {tile_size} | Stride: {stride}")

    os.makedirs("tiles", exist_ok=True)
    tile_index = 0

    # slicing
    for y in range(0, height, stride):
        for x in range(0, width, stride):

            x2 = min(x + tile_size, width)
            y2 = min(y + tile_size, height)

            win = Window.from_slices((y, y2), (x, x2))
            tile = src.read(window=win)  # [bands, H, W]

            if tile.size == 0:
                continue

            tile = np.moveaxis(tile, 0, 2)

            if tile.shape[2] == 1:
                tile = np.repeat(tile, 3, axis=2)

            if tile.dtype != np.uint8:
                tile = tile.astype(np.float32)
                tile = (tile / tile.max()) * 255
                tile = tile.astype(np.uint8)

            black_mask = np.all(tile == 0, axis=2)  
            black_ratio = black_mask.sum() / black_mask.size

            if black_ratio >= threshold:
                print(f"Skip tile ({x},{y}) — black {black_ratio:.2%}")
                continue

            filename = f"tiles/tile_{tile_index:04d}_{x}_{y}.png"
            Image.fromarray(tile).save(filename)

            print(f"Saved: {filename}")
            tile_index += 1

    print(f"✔ Done slicing. Total tiles: {tile_index}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Slice GeoTIFF into PNG tiles")

    parser.add_argument("-i", "--input", required=True, help="Path to .tif file")
    parser.add_argument("-s", "--tile_size", type=int, default=640, help="Tile size (default 640)")
    parser.add_argument("-t", "--threshold", type=float, default=0.9, help="Threshold black tile")
    parser.add_argument("-o", "--overlap", type=float, default=0.2, help="Overlap ratio (default 0.2)")

    args = parser.parse_args()
    slice_tiff(args.input, args.tile_size, args.overlap, args.threshold)
