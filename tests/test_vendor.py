# tests/test_vendor.py
from models.vendor import Vendor


def test_vendor_valid():
    assert Vendor(nama="Foto A", kategori="fotografer", harga="8000000").validate() is True


def test_vendor_kategori_salah():
    assert Vendor(nama="X", kategori="lainnya").validate() is False


def test_vendor_harga_negatif():
    assert Vendor(nama="X", kategori="musik", harga="-1").validate() is False


def test_harga_bukan_angka():
    import pytest
    with pytest.raises(ValueError):
        Vendor(nama="X", kategori="musik", harga="abc")
