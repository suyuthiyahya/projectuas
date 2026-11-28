# tests/test_klien.py -- unit test model Klien (sesuai Bab 11 panduan)
import pytest
from models.klien import Klien


class TestKlien:
    def test_create_valid_klien(self):
        klien = Klien(nama_pria="Ahmad", nama_wanita="Siti", tanggal_acara="2026-11-15")
        assert klien.validate() is True
        assert klien.getNamaLengkap() == "Ahmad & Siti"

    def test_invalid_klien_no_name(self):
        assert Klien(nama_pria="", nama_wanita="Siti").validate() is False

    def test_invalid_klien_no_date(self):
        assert Klien(nama_pria="Ahmad", nama_wanita="Siti").validate() is False

    def test_nama_too_short(self):
        klien = Klien(nama_pria="Ab")
        with pytest.raises(ValueError):
            klien.nama_pria = "Ab"

    def test_nama_pendek_tidak_valid(self):
        assert Klien(nama_pria="Al", nama_wanita="Siti", tanggal_acara="2026-11-15").validate() is False

    def test_to_dict(self):
        d = Klien(nama_pria="Ahmad", nama_wanita="Siti").to_dict()
        assert d['nama_pria'] == "Ahmad" and d['nama_wanita'] == "Siti"

    def test_form_kosong_jadi_none_dan_tanggal_serial(self):
        k = Klien(nama_pria="Ahmad", nama_wanita="Siti", tanggal_acara="2026-11-15",
                  paket_id="", estimasi_tamu="150")
        d = k.to_dict()
        assert d['paket_id'] is None and d['estimasi_tamu'] == 150
        assert d['tanggal_acara'] == "2026-11-15"

    def test_row_database_dengan_kolom_ekstra_tidak_error(self):
        k = Klien(**{'id': 1, 'nama_pria': 'Ahmad', 'nama_wanita': 'Siti', 'status': 'selesai',
                     'updated_at': 'x', 'tanggal_acara': '2026-11-15'})
        assert k.status == 'selesai' and k.id == 1

    def test_tanggal_salah_ditolak(self):
        with pytest.raises(ValueError):
            Klien(tanggal_acara="31-02-2026")
