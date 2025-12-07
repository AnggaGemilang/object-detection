import numpy as np
from rasterio.windows import Window
from rasterio.warp import transform as reproject_coords

def tile_bounds_to_geo(dataset, x_pixel, y_pixel, w_pixel, h_pixel):
    gxmin, gymin = dataset.transform * (x_pixel, y_pixel)
    gxmax, gymax = dataset.transform * (x_pixel + w_pixel, y_pixel + h_pixel)
    return gxmin, gymin, gxmax, gymax

def bbox_coords_from_global(gxmin, gymin, gxmax, gymax):
    return [
        (gxmin, gymin),
        (gxmax, gymin),
        (gxmax, gymax),
        (gxmin, gymax),
        (gxmin, gymin),
    ]
    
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

def segments_to_geo_coords(dataset, tile_origin_x, tile_origin_y, xs, ys, close_ring=True, to_epsg4326=True):
    """
    Convert segmentation (two lists xs, ys in pixel coordinates relative to tile)
    into GeoJSON polygon coordinates in EPSG:4326 (lon, lat).
    Returns coordinates as: [[(lon, lat), (lon, lat), ...]] suitable for GeoJSON Polygon.

    Parameters:
    - dataset: opened rasterio dataset (has .transform and .crs)
    - tile_origin_x, tile_origin_y: pixel offsets of the tile in the full image (integers)
    - xs, ys: lists of x and y pixel coordinates (same length)
    - close_ring: whether to ensure polygon is closed
    - to_epsg4326: if True, reproject output to EPSG:4326; otherwise return in dataset CRS
    """
    if len(xs) != len(ys):
        raise ValueError("xs and ys must have the same length")

    # 1) Convert each pixel (relative to tile) -> global pixel coords
    global_pixels = []
    for px, py in zip(xs, ys):
        gx = tile_origin_x + float(px)
        gy = tile_origin_y + float(py)
        # use pixel center to get a more accurate geo-location
        global_pixels.append((gx + 0.5, gy + 0.5))

    # 2) Map pixel coords -> dataset CRS coordinates using the affine transform
    coords_in_raster_crs = []
    for col, row in global_pixels:
        rx, ry = dataset.transform * (col, row)  # returns (x, y) in dataset.crs
        coords_in_raster_crs.append((rx, ry))

    # 3) Close ring if required
    if close_ring and coords_in_raster_crs:
        if coords_in_raster_crs[0] != coords_in_raster_crs[-1]:
            coords_in_raster_crs.append(coords_in_raster_crs[0])

    # 4) Reproject to EPSG:4326 (lon, lat) if requested
    if to_epsg4326:
        src_crs = dataset.crs
        if src_crs is None:
            raise ValueError("Dataset CRS is None. Cannot reproject to EPSG:4326")

        xs_r, ys_r = zip(*coords_in_raster_crs)  # lists of x,y in src_crs
        # rasterio.warp.transform expects (src_crs, dst_crs, xs, ys)
        lon_list, lat_list = reproject_coords(src_crs, 'EPSG:4326', xs_r, ys_r)
        coords_latlon = list(zip(lon_list, lat_list))

        # ensure closed ring after reprojection (floating error tolerant)
        if close_ring and coords_latlon:
            if (abs(coords_latlon[0][0] - coords_latlon[-1][0]) > 1e-9 or
                abs(coords_latlon[0][1] - coords_latlon[-1][1]) > 1e-9):
                coords_latlon.append(coords_latlon[0])

        return [coords_latlon]  # GeoJSON Polygon expects list of linear rings
    else:
        return [coords_in_raster_crs]