# tests/test_routes.py -- integration test: login -> CRUD -> laporan (database palsu)
from datetime import date, timedelta

KLIEN = {'nama_pria': 'Ahmad', 'nama_wanita': 'Siti', 'tanggal_acara': '2027-01-10',
         'paket_id': '1', 'no_hp': '0812', 'email': '', 'alamat': '', 'lokasi': 'Cirebon',
         'estimasi_tamu': '200', 'catatan': ''}


def test_tanpa_login_diarahkan_ke_login(client):
    r = client.get('/dashboard')
    assert r.status_code == 302 and '/login' in r.headers['Location']


def test_login_salah_dan_benar(client):
    r = client.post('/login', data={'email': 'x@x.id', 'password': 'salah'})
    assert 'Email atau password salah' in r.get_data(as_text=True)
    r = client.post('/login', data={'email': 'admin@nikahkita.id', 'password': 'rahasia'})
    assert r.status_code == 302


def test_semua_halaman_utama_terbuka(login):
    for url in ('/dashboard', '/klien', '/klien/tambah', '/vendor', '/vendor/tambah',
                '/jadwal', '/jadwal/tambah', '/pembayaran', '/pembayaran/tambah', '/laporan'):
        r = login.get(url)
        assert r.status_code == 200, url


def test_crud_klien(login, db):
    r = login.post('/klien/tambah', data=KLIEN, follow_redirects=True)
    assert 'berhasil disimpan' in r.get_data(as_text=True)
    assert len(db.tables['klien']) == 1
    html = login.get('/klien').get_data(as_text=True)
    assert 'Ahmad' in html and 'Siti' in html

    r = login.get('/klien/1/edit')
    assert 'value="Ahmad"' in r.get_data(as_text=True)
    data = dict(KLIEN, nama_pria='Ahmad Fauzi', status='selesai')
    login.post('/klien/1/edit', data=data)
    assert db.tables['klien'][0]['nama_pria'] == 'Ahmad Fauzi'
    assert db.tables['klien'][0]['status'] == 'selesai'

    assert login.get('/klien/1').status_code == 200
    login.post('/klien/1/hapus')
    assert db.tables['klien'] == []


def test_validasi_klien_mempertahankan_input(login, db):
    r = login.post('/klien/tambah', data=dict(KLIEN, nama_pria='Al'))
    html = r.get_data(as_text=True)
    assert 'Data tidak valid' in html and 'value="Siti"' in html
    assert db.tables['klien'] == []


def test_form_kosong_paket_dan_tamu_tidak_error(login, db):
    login.post('/klien/tambah', data=dict(KLIEN, paket_id='', estimasi_tamu=''))
    assert db.tables['klien'][0]['paket_id'] is None


def test_klien_tidak_ditemukan_redirect(login):
    assert login.get('/klien/999').status_code == 302


def test_pencarian_dan_filter_klien(login):
    login.post('/klien/tambah', data=KLIEN)
    login.post('/klien/tambah', data=dict(KLIEN, nama_pria='Budi', nama_wanita='Ani'))
    assert 'Budi' in login.get('/klien?q=budi').get_data(as_text=True)
    assert 'Ahmad' not in login.get('/klien?q=budi').get_data(as_text=True)
    assert 'Belum ada data klien' in login.get('/klien?q=zzz').get_data(as_text=True)


def test_crud_vendor_dan_filter(login, db):
    login.post('/vendor/tambah', data={'nama': 'Foto A', 'kategori': 'fotografer', 'harga': '', 'status': 'tersedia'})
    assert len(db.tables['vendor']) == 2
    assert 'Foto A' in login.get('/vendor?kategori=fotografer').get_data(as_text=True)
    assert 'Foto A' not in login.get('/vendor?kategori=musik').get_data(as_text=True)
    login.post('/vendor/2/hapus')
    assert len(db.tables['vendor']) == 1


def test_jadwal_reminder_tampil(login):
    login.post('/klien/tambah', data=KLIEN)
    besok = (date.today() + timedelta(days=1)).isoformat()
    login.post('/jadwal/tambah', data={'klien_id': '1', 'judul': 'Akad', 'tanggal': besok,
                                       'waktu': '08:00', 'lokasi': '', 'status': 'terjadwal'})
    html = login.get('/jadwal').get_data(as_text=True)
    assert 'Akad' in html and 'H-1' in html
    assert 'Akad' in login.get('/dashboard').get_data(as_text=True)


def test_pembayaran_invoice_dan_total(login, db):
    login.post('/klien/tambah', data=KLIEN)
    login.post('/pembayaran/tambah', data={'klien_id': '1', 'jenis': 'dp', 'jumlah': '15000000',
                                           'status': 'lunas', 'tanggal': '', 'catatan': ''})
    p = db.tables['pembayaran'][0]
    assert p['nomor_invoice'].startswith('INV-') and p['jumlah'] == 15000000.0
    assert 'Rp 15.000.000' in login.get('/pembayaran').get_data(as_text=True)
    assert 'Rp 15.000.000' in login.get('/dashboard').get_data(as_text=True)
    assert 'Ahmad' in login.get('/pembayaran/1/invoice').get_data(as_text=True)
    # edit tidak boleh mengubah nomor invoice
    login.post('/pembayaran/1/edit', data={'klien_id': '1', 'jenis': 'cicilan', 'jumlah': '5000000',
                                           'status': 'pending', 'tanggal': '2027-01-01', 'catatan': ''})
    assert db.tables['pembayaran'][0]['nomor_invoice'] == p['nomor_invoice']


def test_pembayaran_jumlah_nol_ditolak(login, db):
    login.post('/klien/tambah', data=KLIEN)
    login.post('/pembayaran/tambah', data={'klien_id': '1', 'jenis': 'dp', 'jumlah': '0'})
    assert db.tables['pembayaran'] == []


def test_booking_bentrok_ditolak_dan_batal(login, db):
    login.post('/klien/tambah', data=KLIEN)
    login.post('/klien/tambah', data=dict(KLIEN, nama_pria='Budi', nama_wanita='Ani'))
    b = {'vendor_id': '1', 'tanggal': '2027-01-10', 'status': 'pending', 'catatan': ''}
    login.post('/klien/1/booking', data=b)
    r = login.post('/klien/2/booking', data=b)
    assert 'bentrok' in r.get_data(as_text=True)
    assert len(db.tables['booking']) == 1
    assert 'Catering Berkah' in login.get('/klien/1').get_data(as_text=True)
    login.post('/booking/1/batal')
    assert db.tables['booking'][0]['status'] == 'batal'
    login.post('/klien/2/booking', data=b)            # setelah dibatalkan, tanggal kembali bebas
    assert len(db.tables['booking']) == 2


def test_hapus_klien_menghapus_data_terkait(login, db):
    login.post('/klien/tambah', data=KLIEN)
    login.post('/pembayaran/tambah', data={'klien_id': '1', 'jenis': 'dp', 'jumlah': '1000'})
    login.post('/klien/1/hapus')
    assert db.tables['pembayaran'] == []


def test_laporan_dan_404(login):
    login.post('/klien/tambah', data=KLIEN)
    html = login.get('/laporan?dari=2027-01-01&sampai=2027-12-31').get_data(as_text=True)
    assert 'Daftar Wedding' in html and 'Ahmad' in html
    assert 'Tidak ada data pada periode' in login.get('/laporan?dari=2030-01-01').get_data(as_text=True)
    assert login.get('/halaman-ngawur').status_code == 404


def test_logout(login):
    assert login.get('/logout').status_code == 302
    assert login.get('/dashboard').status_code == 302


def test_nama_dengan_kutip_aman_di_tombol_hapus(login):
    login.post('/klien/tambah', data=dict(KLIEN, nama_pria="D'Angelo", nama_wanita='Siti'))
    html = login.get('/klien').get_data(as_text=True)
    assert "D'Angelo" not in html.split('confirmDelete(')[1].split(')')[0]   # kutip di-escape
    assert 'D\\u0027Angelo' in html
