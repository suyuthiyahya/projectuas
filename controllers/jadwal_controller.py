# controllers/jadwal_controller.py
from controllers.base_controller import BaseController
from models.jadwal import Jadwal


class JadwalController(BaseController):
    model_cls = Jadwal
    order_by = 'tanggal'
    order_desc = False

    def read_all(self, filters=None, keyword=None):
        nama = self._peta_klien()
        daftar = super().read_all(filters, keyword)
        for j in daftar:
            j._klien_nama = nama.get(j.klien_id, '-')
        return daftar

    def read(self, id):
        j = super().read(id)
        if j:
            j._klien_nama = self._peta_klien().get(j.klien_id, '-')
        return j

    def _peta_klien(self):
        return {k['id']: f"{k['nama_pria']} & {k['nama_wanita']}"
                for k in self.db.select('klien').data}

    def mendatang(self, batas: int = 5) -> list:
        """Jadwal terjadwal terdekat untuk dashboard."""
        from datetime import date
        sisa = [j for j in self.read_all({'status': 'terjadwal'}) if j.tanggal >= date.today()]
        return sisa[:batas]
