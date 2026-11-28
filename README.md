# NikahKita

## Menjalankan
1. `python -m venv venv` lalu aktifkan (`venv\Scripts\activate` di Windows)
2. `pip install -r requirements.txt`
3. Salin `.env.example` menjadi `.env`, isi `SUPABASE_URL`, `SUPABASE_KEY`, `SECRET_KEY`
4. Supabase > SQL Editor: jalankan seluruh isi `schema.sql`
5. Supabase > Authentication > Users > Add user (email + password untuk login)
6. `python app.py` lalu buka http://127.0.0.1:5000

## Test
`pytest tests/ -v`  (memakai database palsu, tidak butuh koneksi Supabase)

## Struktur
- `app.py` routes + create_app (di ROOT, bukan di views/)
- `models/` BaseModel, Singleton DatabaseConnection, Klien, Paket, Vendor, Booking, Jadwal, Pembayaran
- `controllers/` CRUD per entitas + LaporanController
- `views/templates/` Jinja2 + Tailwind; `views/static/js/main.js` event handling
