# IMINT Object Detection

This project processes large satellite **GeoTIFF** images by slicing them into tiles, running **YOLO object detection** via a **Gradio API**, and converting detections into a **GeoJSON** with accurate geospatial coordinates. The resulting GeoJSON can be loaded directly into **QGIS** for visualization and analysis.

---

## Requirements

### Install virtualenv

```bash
python -m venv .venv
```

### activate virtualenv

```bash
source .venv/bin/activate
```

### Install dependencies:

```bash
pip install -r requirements.txt
```

## Running the Application

```bash
python main.py image.tiff
```

Analisa YOLO
1. Slicing dulu dua gambar, simpan di folder tiles [DONE]
2. terus udah tinggal dianalis untuk setiap model, yang terbagi jadi 2 kategori:
   - outputnya gambar (4) -> ubah jadi polygon -> combine dengan tile yang lain (Analisis luasan &/ jumlah objek) -> combine dengan json pusat
     sehingga output akhirnya cuma ada 1 
   - outputnya json biasa (3) -> combine dengan tile yang lain (Analisis luasan &/ jumlah objek) -> combine dengan json pusat sehingga output
     akhirnya cuma ada 1

Manajemen Data:
1. Ubah struktur data tabel berkas sehingga punya 2 image prev dan current, serta hasil analisis yang jadinya punya semua jenis model [DONE]
2. Sesuai di backendnya pasti ada perubahan di model [DONE]
3. Pelajari cara kelola data di s3cmd [DONE]
4. Bikin api buat ngelola data feature (Tambah tabel, bikin API)

PR:
1. Ubah slicing jadi bisa 2 gambar (prev dan current) [DONE]
2. convert json segment ke geojson [DONE]
3. Append change modelling [DONE]
4. Append segmentation modelling [DONE]
5. Pelajari cara analisis2 [DONE]
6. Pelajari cara masking gambar google earth (prev) dengan gambar dari blacksky (current) [DONE]
7. Download2in tif, konversi ovr, jpg upload ke s3
7. Cek2 hasil pengelolaan GEOJSON
8. API Fitur
9. API gradio

kapan tiff satelit diambil (kalo ada di meta data) [DONE]
luas area tiff satelit [DONE]
titik tengah tiff satelit [DONE]
luas sebaran banjir (water detection) km persegi [DONE]
luas jalan rusak (road detection) km persegi [DONE]
toal rumah rusak/hilang
