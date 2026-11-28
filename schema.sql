-- ============================================
-- NIKAHKITA DATABASE SCHEMA (DISESUAIKAN)
-- ============================================

CREATE TABLE IF NOT EXISTS public.paket (
  id BIGSERIAL PRIMARY KEY,
  nama VARCHAR(50) NOT NULL UNIQUE,
  harga DECIMAL(12,2) NOT NULL CHECK (harga >= 0),
  deskripsi TEXT,
  fitur JSONB NOT NULL DEFAULT '[]'::jsonb,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS public.klien (
  id BIGSERIAL PRIMARY KEY,
  nama_pria VARCHAR(100) NOT NULL,
  nama_wanita VARCHAR(100) NOT NULL,
  no_hp VARCHAR(20),
  email VARCHAR(100),
  alamat TEXT,
  tanggal_acara DATE NOT NULL,
  paket_id BIGINT REFERENCES public.paket(id) ON DELETE SET NULL,
  lokasi VARCHAR(200),
  estimasi_tamu INT NOT NULL DEFAULT 0 CHECK (estimasi_tamu >= 0),
  catatan TEXT,
  status VARCHAR(20) NOT NULL DEFAULT 'aktif' CHECK (status IN ('aktif', 'selesai', 'batal')),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS public.vendor (
  id BIGSERIAL PRIMARY KEY,
  nama VARCHAR(100) NOT NULL UNIQUE,
  kategori VARCHAR(50) NOT NULL CHECK (kategori IN ('catering', 'dekorasi', 'fotografer', 'musik', 'lainnya')),
  kontak VARCHAR(100),
  no_hp VARCHAR(20),
  harga DECIMAL(12,2) CHECK (harga >= 0),
  status VARCHAR(20) NOT NULL DEFAULT 'tersedia' CHECK (status IN ('tersedia', 'booking', 'booked', 'tidak_tersedia')),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS public.booking (
  id BIGSERIAL PRIMARY KEY,
  klien_id BIGINT NOT NULL REFERENCES public.klien(id) ON DELETE CASCADE,
  vendor_id BIGINT NOT NULL REFERENCES public.vendor(id) ON DELETE RESTRICT,
  tanggal DATE NOT NULL,
  status VARCHAR(20) NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'konfirmasi', 'batal')),
  catatan TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS public.jadwal (
  id BIGSERIAL PRIMARY KEY,
  klien_id BIGINT NOT NULL REFERENCES public.klien(id) ON DELETE CASCADE,
  tanggal DATE NOT NULL,
  judul VARCHAR(200) NOT NULL,
  waktu TIME,
  lokasi VARCHAR(200),
  status VARCHAR(20) NOT NULL DEFAULT 'terjadwal' CHECK (status IN ('terjadwal', 'selesai', 'batal')),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS public.pembayaran (
  id BIGSERIAL PRIMARY KEY,
  klien_id BIGINT NOT NULL REFERENCES public.klien(id) ON DELETE CASCADE,
  nomor_invoice VARCHAR(50) UNIQUE NOT NULL,
  jumlah DECIMAL(12,2) NOT NULL CHECK (jumlah > 0),
  jenis VARCHAR(20) NOT NULL CHECK (jenis IN ('dp', 'cicilan', 'lunas')),
  status VARCHAR(20) NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'lunas', 'batal')),
  tanggal DATE NOT NULL DEFAULT CURRENT_DATE,
  catatan TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS public.profil_wo (
  id UUID PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
  nama VARCHAR(100) NOT NULL,
  role VARCHAR(20) NOT NULL DEFAULT 'staff' CHECK (role IN ('admin', 'staff', 'owner')),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Index untuk performa query & filter
CREATE INDEX IF NOT EXISTS idx_klien_tanggal ON public.klien(tanggal_acara);
CREATE INDEX IF NOT EXISTS idx_booking_klien ON public.booking(klien_id);
CREATE INDEX IF NOT EXISTS idx_booking_vendor ON public.booking(vendor_id);
CREATE INDEX IF NOT EXISTS idx_jadwal_tanggal ON public.jadwal(tanggal);
CREATE INDEX IF NOT EXISTS idx_pembayaran_klien ON public.pembayaran(klien_id);

-- Auto-update updated_at pada tabel klien
CREATE OR REPLACE FUNCTION public.set_updated_at()
RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = NOW();
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_klien_updated_at ON public.klien;
CREATE TRIGGER trg_klien_updated_at
BEFORE UPDATE ON public.klien
FOR EACH ROW
EXECUTE FUNCTION public.set_updated_at();

-- Sample data awal (aman dijalankan berulang)
INSERT INTO public.paket (nama, harga, deskripsi, fitur) VALUES
  ('Gold', 50000000, 'Paket premium lengkap', '["catering 500 pax","dekorasi premium","fotografer cinematic","musik live","MC","gedung mewah"]'::jsonb),
  ('Silver', 30000000, 'Paket menengah', '["catering 300 pax","dekorasi standar","fotografer","musik","MC"]'::jsonb),
  ('Bronze', 15000000, 'Paket hemat', '["catering 150 pax","dekorasi sederhana","fotografer"]'::jsonb)
ON CONFLICT (nama) DO NOTHING;

INSERT INTO public.vendor (nama, kategori, kontak, no_hp, harga, status) VALUES
  ('Catering Berkah Jaya', 'catering', 'Pak Hadi', '081234567890', 15000000, 'tersedia'),
  ('Dekorasi Cantik Nusantara', 'dekorasi', 'Bu Siti', '081345678901', 25000000, 'tersedia'),
  ('Foto Kenangan Abadi', 'fotografer', 'Mas Rizal', '081456789012', 8000000, 'tersedia'),
  ('Musik Live Ensemble', 'musik', 'Pak Andi', '081567890123', 10000000, 'tersedia')
ON CONFLICT (nama) DO NOTHING;
