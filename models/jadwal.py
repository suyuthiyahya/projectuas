# models/jadwal.py
from datetime import date
from models.base_model import BaseModel

STATUS_JADWAL = ('terjadwal', 'selesai', 'batal')


class Jadwal(BaseModel):
    TABLE = 'jadwal'
    FIELDS = ('klien_id', 'tanggal', 'judul', 'waktu', 'lokasi', 'status')
    EXTRA = ('klien_nama',)
    DEFAULTS = {'status': 'terjadwal'}
    INT_FIELDS = ('klien_id',)
    DATE_FIELDS = ('tanggal',)

    def __init__(self, id=None, created_at=None, **data):
        super().__init__(id, created_at, **data)
        if self._waktu:                      # '10:00:00' -> '10:00'
            self._waktu = str(self._waktu)[:5]

    @property
    def reminder(self):
        """'H-1' / 'H-7' / 'Hari ini' untuk acara yang belum selesai."""
        if not self._tanggal or self._status != 'terjadwal':
            return None
        selisih = (self._tanggal - date.today()).days
        if selisih == 0:
            return 'Hari ini'
        if selisih == 1:
            return 'H-1'
        if 1 < selisih <= 7:
            return 'H-7'
        return None

    def validate(self) -> bool:
        return bool(self._klien_id and self._tanggal and self._judul
                    and self._status in STATUS_JADWAL)
