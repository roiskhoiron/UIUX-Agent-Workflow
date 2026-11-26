/* {{KODE}} · layar {{LAYAR}}
 * Satu objek state, satu fungsi render. Interaksi memanggil Proto.ubah() atau Proto.ke(), tidak mengubah DOM langsung.
 * Alamat tiap case: {{LAYAR}}.html?state=<nama>
 */
(function () {
  'use strict';
  var DATA = window.PROTO_DATA || {};

  Proto.layar({
    states: [{{STATES_JS}}],
    awal: '{{STATE_AWAL}}',

    // State awal untuk tiap case. Tambahkan field yang dibutuhkan layar ini.
    buat: function (nama) {
      return { judul: nama === 'berhasil' ? DATA.judul : '' };
    },

    render: function (state) {
      document.querySelectorAll('[data-untuk]').forEach(function (el) {
        el.hidden = el.dataset.untuk !== state.nama;
      });
      document.querySelectorAll('[data-isi="judul"]').forEach(function (el) {
        el.textContent = state.judul || '';
      });
    }
  });

  document.addEventListener('click', function (e) {
    var aksi = e.target.closest('[data-aksi]');
    if (!aksi) return;
    if (aksi.dataset.aksi === 'coba-lagi') {
      Proto.ke('memuat');
      Proto.tunda(800, function () { Proto.ke('berhasil'); });
    }
  });
})();
