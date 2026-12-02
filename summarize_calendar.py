import pandas as pd

# --- Pengaturan: ganti nama file jika perlu ---
LISTINGS_FILE = "listings.csv"
CALENDAR_FILE = "calendar.csv"         # boleh juga "calendar.csv.gz"
OUTPUT_FILE = "monthly_summary.csv"
CHUNK_SIZE = 500_000                   # baca 500 ribu baris sekali jalan agar RAM aman


def clean_price(series):
    """Ubah teks seperti '$1,234.00' menjadi angka 1234.0"""
    return pd.to_numeric(
        series.astype(str).str.replace(r"[^0-9.]", "", regex=True),
        errors="coerce",
    )


# 1. Baca data listing dan pilih listing yang sama seperti di Power BI
listings = pd.read_csv(
    LISTINGS_FILE,
    usecols=["id", "neighbourhood_group_cleansed", "price", "number_of_reviews_ltm"],
)
listings["price"] = clean_price(listings["price"])
listings = listings[
    listings["price"].between(1, 5000) & (listings["number_of_reviews_ltm"] > 0)
]
island_of = listings.set_index("id")["neighbourhood_group_cleansed"]
print(f"Listing aktif yang dipakai: {len(listings):,}")

# 2. Cek dulu kolom apa saja yang ada di file calendar
header = pd.read_csv(CALENDAR_FILE, nrows=0).columns.tolist()
print("Kolom di calendar:", header)

needed = ["listing_id", "date", "available"]
missing = [c for c in needed if c not in header]
if missing:
    raise SystemExit(f"Kolom wajib tidak ada di calendar: {missing}")

# Kolom harga: pakai 'price', kalau tidak ada coba 'adjusted_price'
price_col = next((c for c in ["price", "adjusted_price"] if c in header), None)
if price_col is None:
    print("PERINGATAN: calendar tidak punya kolom harga. Hanya persentase hari terpesan yang dihitung.")
else:
    print(f"Kolom harga yang dipakai: {price_col}")

usecols = needed + ([price_col] if price_col else [])

# 3. Baca calendar sepotong-sepotong, ringkas tiap potongan
parts = []
for i, chunk in enumerate(
    pd.read_csv(CALENDAR_FILE, usecols=usecols, chunksize=CHUNK_SIZE)
):
    chunk = chunk[chunk["listing_id"].isin(island_of.index)].copy()
    chunk["island"] = chunk["listing_id"].map(island_of)
    chunk["month"] = chunk["date"].astype(str).str[:7]   # '2026-10-15' -> '2026-10'
    chunk["booked"] = (chunk["available"] == "f").astype(int)

    if price_col:
        price = clean_price(chunk[price_col])
        chunk["price_ok"] = price.notna().astype(int)
        chunk["price_val"] = price.fillna(0)
    else:
        chunk["price_ok"] = 0
        chunk["price_val"] = 0.0

    parts.append(
        chunk.groupby(["island", "month"]).agg(
            days=("booked", "size"),
            booked_days=("booked", "sum"),
            price_sum=("price_val", "sum"),
            price_count=("price_ok", "sum"),
        )
    )
    print(f"Potongan {i + 1} selesai")

# 4. Gabungkan semua potongan menjadi satu tabel kecil
total = pd.concat(parts).groupby(["island", "month"]).sum().reset_index()
total["avg_price"] = (total["price_sum"] / total["price_count"].where(total["price_count"] > 0)).round(2)
total["booked_pct"] = (total["booked_days"] / total["days"] * 100).round(1)

result = total[["island", "month", "days", "avg_price", "booked_pct"]]
result.to_csv(OUTPUT_FILE, index=False)
print(result.head(8))
print(f"Selesai. Hasil disimpan di {OUTPUT_FILE}")