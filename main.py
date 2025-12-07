import argparse
from utils.processor import process_tiff

DEFAULT_OUTPUT = "output.geojson"

def main():
    # parser = argparse.ArgumentParser(
    #     description="Slice TIFF, send tiles to Gradio YOLO API, produce GeoJSON."
    # )

    # parser.add_argument("tiff", help="Path to input TIFF image")
    # parser.add_argument("--out", default=DEFAULT_OUTPUT, help="Output GeoJSON file")
    # parser.add_argument("--tile-size", type=int, default=640, help="Tile size in pixels")
    # parser.add_argument("--overlap", type=float, default=0.2, help="Overlap ratio (0-2)")
    # parser.add_argument("--api", default="http://192.168.100.238:7860", help="Gradio API URL")
    # parser.add_argument("--model", default="/detect_ship", help="Gradio API endpoint")

    # args = parser.parse_args()

    # process_tiff(
    #     tiff_path=args.tiff,
    #     out_geojson=args.out,
    #     tile_size=args.tile_size,
    #     overlap=args.overlap,
    #     api_url=args.api,
    #     model=args.model
    # )

    parser = argparse.ArgumentParser(description="Slice dual TIFF (current & previous) into PNG tiles")

    parser.add_argument("--current", required=True, help="Path to CURRENT .tif file")
    parser.add_argument("--previous", required=True, help="Path to PREVIOUS .tif file")
    parser.add_argument("-s", "--tile_size", type=int, default=640, help="Tile size")
    parser.add_argument("-t", "--threshold", type=float, default=0.9, help="Threshold black tile ratio")
    parser.add_argument("-o", "--overlap", type=float, default=0.2, help="Overlap ratio")

    args = parser.parse_args()
    process_tiff(args.current, args.previous, args.tile_size, args.overlap, args.threshold)

if __name__ == "__main__":
    main()
