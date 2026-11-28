# app.py  -- Entry point Flask (letakkan di ROOT proyek, bukan di views/)
from datetime import datetime

from flask import (Flask, flash, redirect, render_template, request,
                   session, url_for)

from config import Config


def create_app(db=None):
    """Application factory. `db` opsional: dipakai test untuk memasang database palsu."""
    app = Flask(__name__,
                template_folder='views/templates',
                static_folder='views/static')
    app.config.from_object(Config)

    # Import controller di sini agar test bisa berjalan tanpa koneksi Supabase
    from controllers.booking_controller import BookingController
    from controllers.jadwal_controller import JadwalController
    from controllers.klien_controller import KlienController
    from controllers.laporan_controller import LaporanController
    from controllers.paket_controller import PaketController
    from controllers.pembayaran_controller import PembayaranController
    from controllers.vendor_controller import VendorController
    from models.booking import STATUS_BOOKING
    from models.jadwal import STATUS_JADWAL
    from models.klien import STATUS_KLIEN
    from models.paket import format_rupiah
    from models.pembayaran import JENIS_PEMBAYARAN, STATUS_PEMBAYARAN
    from models.vendor import KATEGORI_VENDOR

    if db is None:
        from models.database import DatabaseConnection
        db = DatabaseConnection.getInstance()

    klien_ctrl = KlienController(db)
    vendor_ctrl = VendorController(db)
    jadwal_ctrl = JadwalController(db)
    bayar_ctrl = PembayaranController(db)
    booking_ctrl = BookingController(db)
    paket_ctrl = PaketController(db)
    laporan_ctrl = LaporanController(db)

    app.jinja_env.filters['rupiah'] = format_rupiah

    # ------------------------------------------------------------------
    # Helper
    # ------------------------------------------------------------------
    def data_form() -> dict:
        return {k: v.strip() for k, v in request.form.items()}

    def aksi(fungsi, pesan_ok: str) -> bool:
        """Jalankan operasi database, tampilkan flash sukses/gagal. True jika berhasil."""
        try:
            fungsi()
            flash(pesan_ok, 'success')
            return True
        except ValueError as e:                     # validasi: pesan aman ditampilkan
            flash(str(e), 'error')
        except Exception:                           # error database/jaringan
            app.logger.exception('Operasi database gagal')
            flash('Terjadi kesalahan pada database. Silakan coba lagi.', 'error')
        return False

    def muat(fungsi, default):
        """Baca data; jika gagal tampilkan pesan dan pakai nilai default."""
        try:
            return fungsi()
        except Exception:
            app.logger.exception('Gagal membaca data')
            flash('Gagal memuat data dari database.', 'error')
            return default

    # ------------------------------------------------------------------
    # Autentikasi
    # ------------------------------------------------------------------
    @app.before_request
    def wajib_login():
        if request.endpoint in ('login', 'static'):
            return None
        if 'user_email' not in session:
            return redirect(url_for('login'))
        return None

    @app.route('/login', methods=['GET', 'POST'])
    def login():
        if 'user_email' in session:
            return redirect(url_for('dashboard'))
        if request.method == 'POST':
            email = request.form.get('email', '').strip()
            password = request.form.get('password', '')
            try:
                if hasattr(db, 'sign_in'):           # database palsu (test)
                    user = db.sign_in(email, password)
                else:
                    from models.database import DatabaseConnection
                    res = DatabaseConnection.auth_client().auth.sign_in_with_password(
                        {'email': email, 'password': password})
                    user = res.user
                session.clear()
                session['user_email'] = user.email
                session['user_name'] = _nama_user(user)
                return redirect(url_for('dashboard'))
            except Exception:
                flash('Email atau password salah.', 'error')
        return render_template('login.html')

    def _nama_user(user) -> str:
        try:
            baris = db.select('profil_wo', filters={'id': user.id}).data
            if baris:
                return baris[0]['nama']
        except Exception:
            pass
        return user.email.split('@')[0].title()

    @app.route('/logout')
    def logout():
        session.clear()
        flash('Anda telah keluar.', 'success')
        return redirect(url_for('login'))

    # ------------------------------------------------------------------
    # Dashboard
    # ------------------------------------------------------------------
    @app.route('/')
    def index():
        return redirect(url_for('dashboard'))

    @app.route('/dashboard')
    def dashboard():
        kliens = muat(klien_ctrl.read_all, [])
        jadwals = muat(lambda: jadwal_ctrl.mendatang(5), [])
        return render_template(
            'dashboard.html', now=datetime.now(),
            kliens=kliens, jadwals=jadwals,
            total_klien=len(kliens),
            total_vendor=muat(vendor_ctrl.count, 0),
            total_jadwal=muat(jadwal_ctrl.count, 0),
            total_pendapatan=muat(bayar_ctrl.total_diterima, 0))

    # ------------------------------------------------------------------
    # Klien
    # ------------------------------------------------------------------
    @app.route('/klien')
    def list_klien():
        q = request.args.get('q', '').strip()
        status = request.args.get('status', '').strip()
        kliens = muat(lambda: klien_ctrl.search(q or None, status or None), [])
        return render_template('klien/index.html', kliens=kliens, q=q, status_filter=status)

    def form_klien(**ctx):
        ctx.setdefault('pakets', muat(paket_ctrl.read_all, []))
        ctx.setdefault('status_list', STATUS_KLIEN)
        return render_template('klien/form.html', **ctx)

    @app.route('/klien/tambah', methods=['GET', 'POST'])
    def tambah_klien():
        if request.method == 'POST':
            if aksi(lambda: klien_ctrl.create(data_form()), 'Data klien berhasil disimpan!'):
                return redirect(url_for('list_klien'))
            return form_klien(form=request.form)
        return form_klien()

    @app.route('/klien/<int:id>')
    def detail_klien(id):
        klien = muat(lambda: klien_ctrl.read(id), None)
        if not klien:
            flash('Klien tidak ditemukan.', 'error')
            return redirect(url_for('list_klien'))
        return render_template(
            'klien/detail.html', klien=klien,
            pembayarans=muat(lambda: bayar_ctrl.read_by_klien(id), []),
            bookings=muat(lambda: booking_ctrl.read_by_klien(id), []))

    @app.route('/klien/<int:id>/edit', methods=['GET', 'POST'])
    def edit_klien(id):
        klien = muat(lambda: klien_ctrl.read(id), None)
        if not klien:
            flash('Klien tidak ditemukan.', 'error')
            return redirect(url_for('list_klien'))
        if request.method == 'POST':
            if aksi(lambda: klien_ctrl.update(id, data_form()), 'Data klien berhasil diperbarui!'):
                return redirect(url_for('detail_klien', id=id))
            return form_klien(klien=klien, form=request.form)
        return form_klien(klien=klien)

    @app.route('/klien/<int:id>/hapus', methods=['POST'])
    def hapus_klien(id):
        aksi(lambda: klien_ctrl.delete(id), 'Data klien dihapus.')
        return redirect(url_for('list_klien'))

    # ------------------------------------------------------------------
    # Booking vendor (dari halaman detail klien)
    # ------------------------------------------------------------------
    @app.route('/klien/<int:id>/booking', methods=['GET', 'POST'])
    def tambah_booking(id):
        klien = muat(lambda: klien_ctrl.read(id), None)
        if not klien:
            flash('Klien tidak ditemukan.', 'error')
            return redirect(url_for('list_klien'))
        vendors = muat(vendor_ctrl.read_all, [])
        if request.method == 'POST':
            data = data_form()
            data['klien_id'] = id
            if aksi(lambda: booking_ctrl.create(data), 'Vendor berhasil dibooking.'):
                return redirect(url_for('detail_klien', id=id))
            return render_template('booking/form.html', klien=klien, vendors=vendors, form=request.form)
        return render_template('booking/form.html', klien=klien, vendors=vendors, form=None)

    @app.route('/booking/<int:id>/batal', methods=['POST'])
    def batal_booking(id):
        booking = muat(lambda: booking_ctrl.read(id), None)
        if not booking:
            flash('Booking tidak ditemukan.', 'error')
            return redirect(url_for('list_klien'))
        aksi(lambda: booking_ctrl.batalkan(id), 'Booking dibatalkan.')
        return redirect(url_for('detail_klien', id=booking.klien_id))

    # ------------------------------------------------------------------
    # Vendor
    # ------------------------------------------------------------------
    @app.route('/vendor')
    def list_vendor():
        kategori = request.args.get('kategori', '').strip()
        vendors = muat(lambda: vendor_ctrl.read_all(kategori or None), [])
        return render_template('vendor/index.html', vendors=vendors, kategori_filter=kategori)

    @app.route('/vendor/tambah', methods=['GET', 'POST'])
    def tambah_vendor():
        if request.method == 'POST':
            if aksi(lambda: vendor_ctrl.create(data_form()), 'Vendor berhasil ditambahkan!'):
                return redirect(url_for('list_vendor'))
            return render_template('vendor/form.html', form=request.form)
        return render_template('vendor/form.html')

    @app.route('/vendor/<int:id>/edit', methods=['GET', 'POST'])
    def edit_vendor(id):
        vendor = muat(lambda: vendor_ctrl.read(id), None)
        if not vendor:
            flash('Vendor tidak ditemukan.', 'error')
            return redirect(url_for('list_vendor'))
        if request.method == 'POST':
            if aksi(lambda: vendor_ctrl.update(id, data_form()), 'Vendor berhasil diperbarui!'):
                return redirect(url_for('list_vendor'))
            return render_template('vendor/form.html', vendor=vendor, form=request.form)
        return render_template('vendor/form.html', vendor=vendor)

    @app.route('/vendor/<int:id>/hapus', methods=['POST'])
    def hapus_vendor(id):
        aksi(lambda: vendor_ctrl.delete(id), 'Vendor dihapus.')
        return redirect(url_for('list_vendor'))

    # ------------------------------------------------------------------
    # Jadwal
    # ------------------------------------------------------------------
    @app.route('/jadwal')
    def list_jadwal():
        status = request.args.get('status', '').strip()
        klien_id = request.args.get('klien_id', '').strip()
        filters = {}
        if status:
            filters['status'] = status
        if klien_id.isdigit():
            filters['klien_id'] = int(klien_id)
        return render_template(
            'jadwal/index.html',
            jadwals=muat(lambda: jadwal_ctrl.read_all(filters), []),
            kliens=muat(klien_ctrl.read_all, []),
            status_filter=status, klien_filter=klien_id,
            status_list=STATUS_JADWAL)

    def form_jadwal(**ctx):
        ctx.setdefault('kliens', muat(klien_ctrl.read_all, []))
        ctx.setdefault('status_list', STATUS_JADWAL)
        return render_template('jadwal/form.html', **ctx)

    @app.route('/jadwal/tambah', methods=['GET', 'POST'])
    def tambah_jadwal():
        if request.method == 'POST':
            if aksi(lambda: jadwal_ctrl.create(data_form()), 'Jadwal berhasil ditambahkan!'):
                return redirect(url_for('list_jadwal'))
            return form_jadwal(form=request.form)
        return form_jadwal(form={'klien_id': request.args.get('klien_id', '')})

    @app.route('/jadwal/<int:id>/edit', methods=['GET', 'POST'])
    def edit_jadwal(id):
        jadwal = muat(lambda: jadwal_ctrl.read(id), None)
        if not jadwal:
            flash('Jadwal tidak ditemukan.', 'error')
            return redirect(url_for('list_jadwal'))
        if request.method == 'POST':
            if aksi(lambda: jadwal_ctrl.update(id, data_form()), 'Jadwal berhasil diperbarui!'):
                return redirect(url_for('list_jadwal'))
            return form_jadwal(jadwal=jadwal, form=request.form)
        return form_jadwal(jadwal=jadwal)

    @app.route('/jadwal/<int:id>/hapus', methods=['POST'])
    def hapus_jadwal(id):
        aksi(lambda: jadwal_ctrl.delete(id), 'Jadwal dihapus.')
        return redirect(url_for('list_jadwal'))

    # ------------------------------------------------------------------
    # Pembayaran
    # ------------------------------------------------------------------
    @app.route('/pembayaran')
    def list_pembayaran():
        status = request.args.get('status', '').strip()
        pembayarans = muat(lambda: bayar_ctrl.read_all({'status': status} if status else None), [])
        return render_template(
            'pembayaran/index.html', pembayarans=pembayarans, status_filter=status,
            total_diterima=sum(p.jumlah for p in pembayarans if p.status == 'lunas'),
            total_pending=sum(p.jumlah for p in pembayarans if p.status != 'lunas'))

    def form_pembayaran(**ctx):
        ctx.setdefault('kliens', muat(klien_ctrl.read_all, []))
        ctx.setdefault('jenis_list', JENIS_PEMBAYARAN)
        ctx.setdefault('status_list', STATUS_PEMBAYARAN)
        return render_template('pembayaran/form.html', **ctx)

    @app.route('/pembayaran/tambah', methods=['GET', 'POST'])
    def tambah_pembayaran():
        if request.method == 'POST':
            if aksi(lambda: bayar_ctrl.create(data_form()), 'Pembayaran berhasil dicatat!'):
                return redirect(url_for('list_pembayaran'))
            return form_pembayaran(form=request.form)
        return form_pembayaran(form={'klien_id': request.args.get('klien_id', '')})

    @app.route('/pembayaran/<int:id>/edit', methods=['GET', 'POST'])
    def edit_pembayaran(id):
        pembayaran = muat(lambda: bayar_ctrl.read(id), None)
        if not pembayaran:
            flash('Pembayaran tidak ditemukan.', 'error')
            return redirect(url_for('list_pembayaran'))
        if request.method == 'POST':
            if aksi(lambda: bayar_ctrl.update(id, data_form()), 'Pembayaran berhasil diperbarui!'):
                return redirect(url_for('list_pembayaran'))
            return form_pembayaran(pembayaran=pembayaran, form=request.form)
        return form_pembayaran(pembayaran=pembayaran)

    @app.route('/pembayaran/<int:id>/hapus', methods=['POST'])
    def hapus_pembayaran(id):
        aksi(lambda: bayar_ctrl.delete(id), 'Pembayaran dihapus.')
        return redirect(url_for('list_pembayaran'))

    @app.route('/pembayaran/<int:id>/invoice')
    def invoice_pembayaran(id):
        pembayaran = muat(lambda: bayar_ctrl.read(id), None)
        if not pembayaran:
            flash('Pembayaran tidak ditemukan.', 'error')
            return redirect(url_for('list_pembayaran'))
        klien = muat(lambda: klien_ctrl.read(pembayaran.klien_id), None)
        return render_template('pembayaran/invoice.html', p=pembayaran, klien=klien)

    # ------------------------------------------------------------------
    # Laporan
    # ------------------------------------------------------------------
    @app.route('/laporan')
    def laporan():
        dari = request.args.get('dari', '').strip()
        sampai = request.args.get('sampai', '').strip()
        data = muat(lambda: laporan_ctrl.ringkasan(dari or None, sampai or None), None)
        if data is None:
            data = {'kliens': [], 'pembayarans': [], 'total_klien': 0, 'per_paket': {},
                    'per_status': {}, 'total_diterima': 0, 'total_pending': 0, 'total_vendor': 0}
        return render_template('laporan.html', dari=dari, sampai=sampai, now=datetime.now(), **data)

    # ------------------------------------------------------------------
    # Error handler
    # ------------------------------------------------------------------
    @app.errorhandler(404)
    def not_found(e):
        return render_template('404.html'), 404

    @app.errorhandler(500)
    def server_error(e):
        return render_template('500.html'), 500

    return app


if __name__ == '__main__':
    create_app().run(debug=Config.DEBUG)
