# controllers/klien_controller.py
from datetime import datetime, timezone
from controllers.base_controller import BaseController
from models.klien import Klien


class KlienController(BaseController):
    model_cls = Klien
    order_by = 'tanggal_acara'
    order_desc = False
    search_columns = ('nama_pria', 'nama_wanita')

    def _paket_map(self):
        return {p['id']: p for p in self.db.select('paket').data}

    def _isi_paket(self, klien, paket):
        info = paket.get(klien.paket_id, {})
        klien._paket_nama = info.get('nama')
        klien._paket_harga = info.get('harga')

    def read_all(self, filters=None, keyword=None):
        paket = self._paket_map()
        daftar = super().read_all(filters, keyword)
        for k in daftar:
            self._isi_paket(k, paket)
        return daftar

    def read(self, id):
        klien = super().read(id)
        if klien:
            self._isi_paket(klien, self._paket_map())
        return klien

    def search(self, keyword: str = None, status: str = None) -> list:
        return self.read_all(filters={'status': status} if status else None,
                             keyword=keyword)

    def _data_update(self, obj):
        data = obj.to_dict()
        data['updated_at'] = datetime.now(timezone.utc).isoformat()
        return data

    def nama_map(self):
        return {k.id: k.getNamaLengkap() for k in self.read_all()}
