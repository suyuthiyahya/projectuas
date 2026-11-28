# models/paket.py
from models.base_model import BaseModel


def format_rupiah(angka) -> str:
    """50000000 -> 'Rp 50.000.000' (titik sebagai pemisah ribuan)."""
    return "Rp " + f"{float(angka or 0):,.0f}".replace(',', '.')


class Paket(BaseModel):
    TABLE = 'paket'
    FIELDS = ('nama', 'harga', 'deskripsi', 'fitur')
    FLOAT_FIELDS = ('harga',)

    def getHargaFormat(self) -> str:
        return format_rupiah(self._harga)

    def validate(self) -> bool:
        return bool(self._nama) and self._harga is not None and self._harga >= 0
