/* Mesin state prototipe. Skrip klasik (tanpa modul) supaya berjalan dari file://, localhost, dan GitHub Pages.
 *
 * Tiap layar punya SATU objek state dan SATU fungsi render:
 *
 *   Proto.layar({
 *     states: ['kosong', 'memuat', 'berhasil', 'gagal', 'offline'],
 *     awal: 'kosong',
 *     buat(nama) { return { galat: nama === 'gagal' }; },   // state awal tiap case
 *     render(state) { ... },                                // satu-satunya yang menyentuh DOM
 *   });
 *
 * Interaksi mengubah state, bukan halaman:
 *   Proto.ubah({ email: 'a@b.id' })   gabungkan lalu render ulang
 *   Proto.ke('memuat')                pindah case; alamat ?state= ikut berubah
 *
 * Alamat: <layar>.html?state=<nama>. Tambah &bar=0 untuk menyembunyikan bilah state.
 */
(function () {
  'use strict';
  var konfig = null;
  var state = null;
  var qs = new URLSearchParams(location.search);

  function render() {
    document.documentElement.dataset.state = state.nama;
    konfig.render(state);
    tandaiBilah();
  }

  function bangun(nama) {
    var isi = konfig.buat ? konfig.buat(nama) || {} : {};
    isi.nama = nama;
    return isi;
  }

  function alamat(nama) {
    var p = new URLSearchParams(location.search);
    p.set('state', nama);
    return location.pathname.split('/').pop() + '?' + p.toString();
  }

  function pasangBilah() {
    if (qs.get('bar') === '0') return;
    var nav = document.createElement('nav');
    nav.className = 'proto-bar';
    nav.setAttribute('aria-label', 'State prototipe');
    var kembali = document.createElement('a');
    kembali.href = 'index.html';
    kembali.textContent = '← Daftar layar';
    nav.appendChild(kembali);
    var judul = document.createElement('span');
    judul.className = 'proto-bar__judul';
    judul.textContent = 'State:';
    nav.appendChild(judul);
    konfig.states.forEach(function (nama) {
      var a = document.createElement('a');
      a.href = alamat(nama);
      a.textContent = nama;
      a.dataset.protoState = nama;
      a.addEventListener('click', function (e) { e.preventDefault(); Proto.ke(nama); });
      nav.appendChild(a);
    });
    document.body.insertBefore(nav, document.body.firstChild);
  }

  function tandaiBilah() {
    document.querySelectorAll('[data-proto-state]').forEach(function (a) {
      if (a.dataset.protoState === state.nama) a.setAttribute('aria-current', 'page');
      else a.removeAttribute('aria-current');
    });
  }

  var Proto = {
    layar: function (k) {
      if (!k || !Array.isArray(k.states) || !k.states.length || typeof k.render !== 'function') {
        throw new Error('Proto.layar butuh { states: [...], render(state) }');
      }
      konfig = k;
      var awal = k.awal || k.states[0];
      var diminta = qs.get('state');
      var nama = awal;
      if (diminta && k.states.indexOf(diminta) !== -1) nama = diminta;
      else if (diminta) document.documentElement.dataset.stateTakDikenal = diminta;
      state = bangun(nama);
      var mulai = function () { pasangBilah(); render(); };
      if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', mulai);
      else mulai();
    },
    ubah: function (tambalan) {
      Object.assign(state, tambalan);
      render();
    },
    ke: function (nama, tambalan) {
      if (konfig.states.indexOf(nama) === -1) throw new Error('State tidak dikenal: ' + nama);
      state = Object.assign(bangun(nama), tambalan || {});
      history.replaceState(null, '', alamat(nama));
      render();
    },
    /* Tunda tiruan (mis. meniru jaringan). Dimatikan dengan ?tunda=0 supaya uji otomatis tidak menunggu. */
    tunda: function (ms, fn) {
      return setTimeout(fn, qs.get('tunda') === '0' ? 0 : ms);
    },
    get state() { return state; },
    get states() { return konfig ? konfig.states.slice() : []; }
  };

  window.Proto = Proto;
})();
