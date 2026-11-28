# models/booking.py
from models.base_model import BaseModel

STATUS_BOOKING = ('pending', 'konfirmasi', 'batal')


class Booking(BaseModel):
    """Relasi klien-vendor (association)."""
    TABLE = 'booking'
    FIELDS = ('klien_id', 'vendor_id', 'tanggal', 'status', 'catatan')
    EXTRA = ('vendor_nama', 'kategori', 'klien_nama')
    DEFAULTS = {'status': 'pending'}
    INT_FIELDS = ('klien_id', 'vendor_id')
    DATE_FIELDS = ('tanggal',)

    def konfirmasi(self):
        self._status = 'konfirmasi'

    def batalkan(self):
        self._status = 'batal'

    def validate(self) -> bool:
        return bool(self._klien_id and self._vendor_id and self._tanggal
                    and self._status in STATUS_BOOKING)
