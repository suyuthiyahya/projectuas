# models/klien.py
from models.base_model import BaseModel

STATUS_KLIEN = ('aktif', 'selesai', 'batal')


class Klien(BaseModel):
    """Model data klien (pasangan pengantin)."""
    TABLE = 'klien'
    FIELDS = ('nama_pria', 'nama_wanita', 'no_hp', 'email', 'alamat',
              'tanggal_acara', 'paket_id', 'lokasi', 'estimasi_tamu',
              'catatan', 'status')
    EXTRA = ('paket_nama', 'paket_harga')
    DEFAULTS = {'estimasi_tamu': 0, 'status': 'aktif'}
    INT_FIELDS = ('paket_id', 'estimasi_tamu')
    DATE_FIELDS = ('tanggal_acara',)

    # Encapsulation: getter & setter dengan validasi
    @property
    def nama_pria(self):
        return self._nama_pria

    @nama_pria.setter
    def nama_pria(self, value):
        if not value or len(value) < 3:
            raise ValueError("Nama pria minimal 3 karakter")
        self._nama_pria = value

    def getNamaLengkap(self) -> str:
        return f"{self._nama_pria} & {self._nama_wanita}"

    def validate(self) -> bool:
        if not self._nama_pria or len(self._nama_pria) < 3:
            return False
        if not self._nama_wanita or len(self._nama_wanita) < 3:
            return False
        if not self._tanggal_acara:
            return False
        if self._estimasi_tamu is not None and self._estimasi_tamu < 0:
            return False
        return self._status in STATUS_KLIEN
