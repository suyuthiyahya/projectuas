# tests/fake_db.py -- database in-memory dengan antarmuka sama seperti DatabaseConnection
from types import SimpleNamespace

CASCADE = {'klien': ('booking', 'jadwal', 'pembayaran'), 'vendor': ('booking',)}


class FakeDB:
    def __init__(self):
        self.tables = {t: [] for t in
                       ('paket', 'klien', 'vendor', 'booking', 'jadwal', 'pembayaran', 'profil_wo')}
        self._seq = {t: 0 for t in self.tables}
        for nama, harga in (('Gold', 50_000_000), ('Silver', 30_000_000), ('Bronze', 15_000_000)):
            self.insert('paket', {'nama': nama, 'harga': harga})
        self.insert('vendor', {'nama': 'Catering Berkah', 'kategori': 'catering',
                               'kontak': 'Pak Hadi', 'status': 'tersedia'})

    def sign_in(self, email, password):
        if email == 'admin@nikahkita.id' and password == 'rahasia':
            return SimpleNamespace(email=email, id='u1')
        raise Exception('Invalid login')

    def insert(self, table, data):
        self._seq[table] += 1
        baris = dict(data, id=self._seq[table])
        self.tables[table].append(baris)
        return SimpleNamespace(data=[dict(baris)])

    def select(self, table, columns='*', filters=None, search=None, order=None, desc=False):
        hasil = [dict(r) for r in self.tables[table]]
        for k, v in (filters or {}).items():
            hasil = [r for r in hasil if str(r.get(k)) == str(v)]
        if search:
            cols, kw = search
            hasil = [r for r in hasil if any(kw.lower() in str(r.get(c) or '').lower() for c in cols)]
        if order:
            hasil.sort(key=lambda r: (r.get(order) is None, r.get(order)), reverse=desc)
        return SimpleNamespace(data=hasil)

    def update(self, table, id, data):
        for r in self.tables[table]:
            if r['id'] == id:
                r.update(data)
        return SimpleNamespace(data=[])

    def delete(self, table, id):
        self.tables[table] = [r for r in self.tables[table] if r['id'] != id]
        for anak in CASCADE.get(table, ()):
            kolom = table + '_id'
            self.tables[anak] = [r for r in self.tables[anak] if r.get(kolom) != id]
        return SimpleNamespace(data=[])
