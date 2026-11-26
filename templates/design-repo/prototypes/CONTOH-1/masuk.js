/* CONTOH-1 · layar masuk
 * Satu objek state, satu fungsi render. Interaksi memanggil Proto.ubah() atau Proto.ke(), tidak mengubah DOM langsung.
 * Alamat tiap case: masuk.html?state=kosong | memuat | berhasil | gagal | offline
 */
(function () {
  'use strict';
  var DATA = window.PROTO_DATA;
  var q = function (nama) { return document.querySelector('[data-bagian="' + nama + '"]'); };

  Proto.layar({
    states: ['kosong', 'memuat', 'berhasil', 'gagal', 'offline'],
    awal: 'kosong',

    // State awal tiap case. Case selain "kosong" membawa isian contoh supaya layar tampil seperti aslinya.
    buat: function (nama) {
      var terisi = nama !== 'kosong';
      return {
        email: terisi ? DATA.akun.email : '',
        sandi: terisi ? (nama === 'gagal' ? 'salah-sandi' : DATA.akun.sandi) : '',
        pengguna: DATA.akun.nama
      };
    },

    render: function (state) {
      var memuat = state.nama === 'memuat';
      var lengkap = state.email.trim() !== '' && state.sandi.length >= 8;
      var email = document.getElementById('email');
      var sandi = document.getElementById('sandi');
      var kirim = q('kirim');

      q('form').hidden = state.nama === 'berhasil';
      q('berhasil').hidden = state.nama !== 'berhasil';
      q('galat').hidden = state.nama !== 'gagal';
      q('offline').hidden = state.nama !== 'offline';
      q('syarat').hidden = lengkap;
      q('sapaan').textContent = 'Halo, ' + state.pengguna;

      if (email.value !== state.email) email.value = state.email;
      if (sandi.value !== state.sandi) sandi.value = state.sandi;
      email.readOnly = sandi.readOnly = memuat;
      sandi.setAttribute('aria-invalid', state.nama === 'gagal' ? 'true' : 'false');

      kirim.disabled = !lengkap && !memuat;
      kirim.textContent = memuat ? 'Sedang masuk…' : 'Masuk';
      if (memuat) { kirim.setAttribute('aria-busy', 'true'); kirim.setAttribute('aria-disabled', 'true'); }
      else { kirim.removeAttribute('aria-busy'); kirim.removeAttribute('aria-disabled'); }
    }
  });

  // Mengetik mengubah state; render yang menyalakan tombol.
  document.addEventListener('input', function (e) {
    if (e.target.id === 'email') Proto.ubah({ email: e.target.value });
    if (e.target.id === 'sandi') Proto.ubah({ sandi: e.target.value });
  });

  document.addEventListener('submit', function (e) {
    e.preventDefault();
    var s = Proto.state;
    if (s.nama === 'memuat') return;
    var isian = { email: s.email, sandi: s.sandi };
    Proto.ke('memuat', isian);
    // Tiruan jawaban server sesuai contract: sandi contoh diterima, selain itu ditolak.
    Proto.tunda(900, function () {
      if (!navigator.onLine) Proto.ke('offline', isian);
      else if (isian.sandi === DATA.akun.sandi) Proto.ke('berhasil', isian);
      else Proto.ke('gagal', isian);
    });
  });

  document.addEventListener('click', function (e) {
    if (e.target.closest('[data-aksi="keluar"]')) Proto.ke('kosong');
  });
})();
