# models/pembayaran.py
from datetime import date
from models.base_model import BaseModel

JENIS_PEMBAYARAN = ('dp', 'cicilan', 'lunas')
STATUS_PEMBAYARAN = ('pending', 'lunas')   # lunas = uang sudah diterima
PERSEN_DP = 0.30


class Pembayaran(BaseModel):
    TABLE = 'pembayaran'
    FIELDS = ('klien_id', 'nomor_invoice', 'jumlah', 'jenis', 'status',
              'tanggal', 'catatan')
    EXTRA = ('klien_nama', 'paket_nama', 'harga_paket')
    DEFAULTS = {'status': 'pending'}
    INT_FIELDS = ('klien_id',)
    FLOAT_FIELDS = ('jumlah', 'harga_paket')
    DATE_FIELDS = ('tanggal',)

    def __init__(self, id=None, created_at=None, **data):
        super().__init__(id, created_at, **data)
        if not self._tanggal:
            self._tanggal = date.today()

    @staticmethod
    def hitungDP(harga_paket: float) -> float:
        """DP = 30% dari harga paket (sesuai flowchart)."""
        return round(float(harga_paket) * PERSEN_DP)

    def validate(self) -> bool:
        return bool(self._klien_id and self._jumlah and self._jumlah > 0
                    and self._jenis in JENIS_PEMBAYARAN
                    and self._status in STATUS_PEMBAYARAN
                    and self._tanggal)
