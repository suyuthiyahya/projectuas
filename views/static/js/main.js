// views/static/js/main.js  -- Event handling sisi browser
// Memakai atribut data-* supaya halaman HTML tidak perlu menulis ulang JavaScript.

// ---- Modal hapus (dipakai klien, vendor, jadwal, pembayaran) ----------
function confirmDelete(url, name) {
  document.getElementById('deleteForm').action = url;
  document.getElementById('deleteName').textContent = name;
  const m = document.getElementById('deleteModal');
  m.classList.remove('hidden');
  m.classList.add('flex');
}
function closeDeleteModal() {
  const m = document.getElementById('deleteModal');
  if (!m) return;
  m.classList.add('hidden');
  m.classList.remove('flex');
}
function toggleSidebar() {
  document.getElementById('sidebar').classList.toggle('-translate-x-full');
  document.getElementById('sidebar-overlay').classList.toggle('hidden');
}

document.addEventListener('DOMContentLoaded', () => {

  // 1. Konfirmasi sebelum submit.   <form data-confirm="Yakin?">
  document.querySelectorAll('form[data-confirm]').forEach(form => {
    form.addEventListener('submit', e => {
      if (!confirm(form.dataset.confirm)) e.preventDefault();
    });
  });

  // 2. Loading state pada tombol simpan.   <form data-loading>
  document.querySelectorAll('form[data-loading]').forEach(form => {
    form.addEventListener('submit', e => {
      if (e.defaultPrevented) return;
      const btn = form.querySelector('button[type=submit]');
      if (btn) {
        btn.dataset.label = btn.innerHTML;
        btn.disabled = true;
        btn.classList.add('opacity-60', 'cursor-not-allowed');
        btn.innerHTML = 'Menyimpan...';
      }
    });
  });
  // Tombol dipulihkan jika user menekan Back (halaman diambil dari cache)
  window.addEventListener('pageshow', () => {
    document.querySelectorAll('form[data-loading] button[type=submit]').forEach(btn => {
      if (btn.dataset.label) {
        btn.innerHTML = btn.dataset.label;
        btn.disabled = false;
        btn.classList.remove('opacity-60', 'cursor-not-allowed');
      }
    });
  });

  // 3. Pesan flash sukses/info hilang sendiri setelah 5 detik (error tetap tampil)
  document.querySelectorAll('.flash-message').forEach(el => {
    if (el.className.includes('red-')) return;
    setTimeout(() => {
      el.style.transition = 'opacity .5s';
      el.style.opacity = '0';
      setTimeout(() => el.remove(), 500);
    }, 5000);
  });

  // 4. Nomor HP: hanya angka dan tanda +, maksimal 15 karakter
  document.querySelectorAll('input[type=tel]').forEach(input => {
    input.addEventListener('input', () => {
      input.value = input.value.replace(/[^\d+]/g, '').slice(0, 15);
    });
  });

  // 5. Dropdown filter langsung memuat ulang.   <select data-autosubmit>
  document.querySelectorAll('select[data-autosubmit]').forEach(sel => {
    sel.addEventListener('change', () => sel.form.submit());
  });

  // 6. Format rupiah saat mengetik.   <input data-rupiah>
  document.querySelectorAll('input[data-rupiah]').forEach(input => {
    const format = () => {
      const angka = input.value.replace(/\D/g, '');
      input.value = angka ? Number(angka).toLocaleString('id-ID') : '';
    };
    format();
    input.addEventListener('input', format);
    // titik pemisah dibuang sebelum dikirim ke server
    input.form.addEventListener('submit', () => {
      input.value = input.value.replace(/\./g, '');
    });
  });

  // 7. Saran nominal DP 30% di form pembayaran
  const jenis = document.getElementById('jenis');
  const klien = document.getElementById('klien_id');
  const jumlah = document.getElementById('jumlah');
  const hint = document.getElementById('hintDP');
  if (jenis && klien && jumlah && hint && typeof hargaPaket !== 'undefined') {
    const tampilkanSaran = () => {
      const harga = hargaPaket[klien.value];
      hint.innerHTML = '';
      if (jenis.value !== 'dp' || !harga) return;
      const dp = Math.round(harga * 0.3);
      const tombol = document.createElement('button');
      tombol.type = 'button';
      tombol.className = 'text-purple-600 hover:underline';
      tombol.textContent = 'Saran DP 30%: Rp ' + dp.toLocaleString('id-ID') + ' (klik untuk isi)';
      tombol.onclick = () => { jumlah.value = dp.toLocaleString('id-ID'); };
      hint.appendChild(tombol);
    };
    jenis.addEventListener('change', tampilkanSaran);
    klien.addEventListener('change', tampilkanSaran);
    tampilkanSaran();
  }

  // 8. Tutup modal dengan Esc atau klik area gelap
  const modal = document.getElementById('deleteModal');
  if (modal) {
    modal.addEventListener('click', e => { if (e.target === modal) closeDeleteModal(); });
    document.addEventListener('keydown', e => { if (e.key === 'Escape') closeDeleteModal(); });
  }
});
