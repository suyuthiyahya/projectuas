# tests/test_pembayaran.py
from datetime import date, timedelta
from models.jadwal import Jadwal
from models.paket import Paket
from models.pembayaran import Pembayaran


def test_pembayaran_valid():
    assert Pembayaran(klien_id=1, nomor_invoice="INV-1", jumlah="1000", jenis="dp").validate()


def test_jumlah_nol_tidak_valid():
    assert not Pembayaran(klien_id=1, jumlah="0", jenis="dp").validate()


def test_hitung_dp_30_persen():
    assert Pembayaran.hitungDP(50_000_000) == 15_000_000


def test_format_rupiah():
    assert Paket(nama="Gold", harga=50000000).getHargaFormat() == "Rp 50.000.000"


def test_reminder_h7_h1():
    besok = (date.today() + timedelta(days=1)).isoformat()
    lusa5 = (date.today() + timedelta(days=5)).isoformat()
    jauh = (date.today() + timedelta(days=30)).isoformat()
    assert Jadwal(klien_id=1, judul="a", tanggal=besok).reminder == 'H-1'
    assert Jadwal(klien_id=1, judul="a", tanggal=lusa5).reminder == 'H-7'
    assert Jadwal(klien_id=1, judul="a", tanggal=jauh).reminder is None
