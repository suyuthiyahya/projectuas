# controllers/booking_controller.py
from controllers.base_controller import BaseController
from models.booking import Booking


class BookingController(BaseController):
    model_cls = Booking

    def read_by_klien(self, klien_id: int) -> list:
        vendor = {v['id']: v for v in self.db.select('vendor').data}
        hasil = []
        for b in super().read_all(filters={'klien_id': klien_id}):
            v = vendor.get(b.vendor_id, {})
            b._vendor_nama = v.get('nama', '(vendor dihapus)')
            b._kategori = v.get('kategori', '-')
            hasil.append(b)
        return hasil

    def cek_bentrok(self, vendor_id: int, tanggal) -> list:
        """Booking aktif (bukan batal) pada vendor & tanggal yang sama."""
        tgl = tanggal.isoformat() if hasattr(tanggal, 'isoformat') else str(tanggal)
        return [b for b in super().read_all(filters={'vendor_id': vendor_id, 'tanggal': tgl})
                if b.status != 'batal']

    def create(self, data: dict):
        obj = Booking(**data)
        if obj.validate() and self.cek_bentrok(obj.vendor_id, obj.tanggal):
            raise ValueError("Vendor sudah dibooking pada tanggal tersebut (jadwal bentrok)")
        return super().create(data)

    def batalkan(self, id: int) -> bool:
        self.db.update('booking', id, {'status': 'batal'})
        return True
