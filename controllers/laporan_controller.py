# controllers/laporan_controller.py
from collections import defaultdict
from controllers.klien_controller import KlienController
from controllers.pembayaran_controller import PembayaranController
from controllers.vendor_controller import VendorController


class LaporanController:
    """Menyusun ringkasan data untuk halaman laporan."""

    def __init__(self, db=None):
        self.klien = KlienController(db)
        self.pembayaran = PembayaranController(db)
        self.vendor = VendorController(db)

    def ringkasan(self, dari=None, sampai=None) -> dict:
        kliens = self.klien.read_all()
        if dari:
            kliens = [k for k in kliens if k.tanggal_acara and k.tanggal_acara.isoformat() >= dari]
        if sampai:
            kliens = [k for k in kliens if k.tanggal_acara and k.tanggal_acara.isoformat() <= sampai]
        ids = {k.id for k in kliens}
        bayar = [p for p in self.pembayaran.read_all() if p.klien_id in ids]

        per_paket = defaultdict(int)
        for k in kliens:
            per_paket[k.paket_nama or 'Tanpa paket'] += 1
        per_status = defaultdict(int)
        for k in kliens:
            per_status[k.status] += 1

        diterima = sum(p.jumlah for p in bayar if p.status == 'lunas')
        pending = sum(p.jumlah for p in bayar if p.status != 'lunas')
        return {
            'kliens': kliens,
            'pembayarans': bayar,
            'total_klien': len(kliens),
            'per_paket': dict(per_paket),
            'per_status': dict(per_status),
            'total_diterima': diterima,
            'total_pending': pending,
            'total_vendor': len(self.vendor.read_all()),
        }
