# controllers/pembayaran_controller.py
import secrets
from datetime import date
from controllers.base_controller import BaseController
from models.pembayaran import Pembayaran


class PembayaranController(BaseController):
    model_cls = Pembayaran

    def _info_klien(self):
        paket = {p['id']: p for p in self.db.select('paket').data}
        info = {}
        for k in self.db.select('klien').data:
            p = paket.get(k.get('paket_id'), {})
            info[k['id']] = (f"{k['nama_pria']} & {k['nama_wanita']}",
                             p.get('nama'), p.get('harga'))
        return info

    def read_all(self, filters=None, keyword=None):
        info = self._info_klien()
        daftar = super().read_all(filters, keyword)
        for p in daftar:
            nama, paket, harga = info.get(p.klien_id, ('-', None, None))
            p._klien_nama, p._paket_nama, p._harga_paket = nama, paket, harga
        return daftar

    def read(self, id):
        p = super().read(id)
        if p:
            nama, paket, harga = self._info_klien().get(p.klien_id, ('-', None, None))
            p._klien_nama, p._paket_nama, p._harga_paket = nama, paket, harga
        return p

    def read_by_klien(self, klien_id: int) -> list:
        return super().read_all({'klien_id': klien_id})

    @staticmethod
    def buat_nomor_invoice() -> str:
        return f"INV-{date.today():%Y%m%d}-{secrets.token_hex(3).upper()}"

    def create(self, data: dict):
        data = dict(data)
        data['nomor_invoice'] = self.buat_nomor_invoice()
        data['tanggal'] = data.get('tanggal') or date.today().isoformat()
        if (data.get('jenis') or '') == 'lunas':
            data['status'] = data.get('status') or 'lunas'
        return super().create(data)

    def update(self, id, data):
        lama = self.read(id)
        if not lama:
            raise ValueError("Pembayaran tidak ditemukan")
        data = dict(data)
        data['nomor_invoice'] = lama.nomor_invoice   # nomor invoice tidak boleh berubah
        return super().update(id, data)

    def total_diterima(self) -> float:
        return sum(p.jumlah for p in super().read_all({'status': 'lunas'}))
