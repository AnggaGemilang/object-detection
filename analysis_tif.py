import rasterio
import argparse
import numpy as np
import math

def calculate_valid_area_km2(tif_path):
    with rasterio.open(tif_path) as src:
        print(f"Memproses: {tif_path}")
        print(f"Sistem Koordinat (CRS): {src.crs}")

        # 1. Baca data dengan Masking (Otomatis abaikan NoData/Transparan)
        #    read(1) membaca band pertama.
        try:
            data = src.read(1, masked=True)
        except Exception as e:
            print(f"Gagal membaca file: {e}")
            return

        # 2. Cek apakah ada data valid
        valid_mask = ~data.mask  # True = Data Valid (bukan transparan)
        valid_pixel_count = np.count_nonzero(valid_mask)

        if valid_pixel_count == 0:
            print("Error: Gambar kosong (semua transparan).")
            return

        # 3. Hitung Centroid (Titik Tengah) dari area valid
        #    Kita butuh ini untuk print koordinat DAN untuk koreksi luas jika formatnya derajat
        rows, cols = np.where(valid_mask)
        avg_row = np.mean(rows)
        avg_col = np.mean(cols)
        centroid_x, centroid_y = src.xy(avg_row, avg_col)

        # 4. Logika Menghitung Luas Pixel dalam Meter Persegi
        res_x, res_y = src.res # Resolusi asli
        pixel_area_m2 = 0

        if src.crs.is_geographic:
            # --- KASUS 1: File adalah Lat/Lon (Derajat) ---
            print("Mode: Geografis (Derajat). Melakukan konversi ke Meter...")
            
            # Rumus konversi aproksimasi berdasarkan Latitude Centroid
            # 1 Derajat Latitude ~= 111,320 meter (konstan)
            # 1 Derajat Longitude ~= 111,320 * cos(latitude) meter (berubah tergantung lokasi)
            
            meters_per_deg_lat = 111320
            meters_per_deg_lon = 111320 * math.cos(math.radians(centroid_y))
            
            pixel_width_m = res_x * meters_per_deg_lon
            pixel_height_m = res_y * meters_per_deg_lat
            
            pixel_area_m2 = pixel_width_m * pixel_height_m
            
        else:
            # --- KASUS 2: File sudah Projected (Meter, misal UTM) ---
            print("Mode: Projected (Meter).")
            # Langsung dikalikan karena satuannya sudah meter
            pixel_area_m2 = res_x * res_y

        # 5. Hitung Total Luas
        total_area_m2 = valid_pixel_count * pixel_area_m2
        total_area_km2 = total_area_m2 / 1_000_000  # 1 km^2 = 1.000.000 m^2

        # --- OUTPUT ---
        print("-" * 30)
        print(f"Koordinat Titik Tengah (X, Y): {centroid_x:.6f}, {centroid_y:.6f}")
        print(f"Jumlah Pixel Valid           : {valid_pixel_count:,}")
        print(f"Estimasi Luas Area Valid     : {total_area_km2:.4f} km²")
        print("-" * 30)

        return {
            "centroid": (centroid_x, centroid_y),
            "area_km2": total_area_km2
        }

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Slice GeoTIFF into PNG tiles")
    parser.add_argument("tiff", help="Path to input TIFF image")
    args = parser.parse_args()
    calculate_valid_area_km2(args.tiff)
