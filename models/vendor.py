# models/vendor.py
from models.base_model import BaseModel

KATEGORI_VENDOR = ('catering', 'dekorasi', 'fotografer', 'musik')
STATUS_VENDOR = ('tersedia', 'booking', 'booked')


class Vendor(BaseModel):
    TABLE = 'vendor'
    FIELDS = ('nama', 'kategori', 'kontak', 'no_hp', 'harga', 'status')
    DEFAULTS = {'status': 'tersedia'}
    FLOAT_FIELDS = ('harga',)

    def getStatusBooking(self) -> str:
        return {'tersedia': 'Tersedia', 'booking': 'Sedang Booking',
                'booked': 'Fully Booked'}.get(self._status, self._status)

    def validate(self) -> bool:
        if not self._nama or not self._kategori:
            return False
        if self._kategori not in KATEGORI_VENDOR or self._status not in STATUS_VENDOR:
            return False
        return self._harga is None or self._harga >= 0
