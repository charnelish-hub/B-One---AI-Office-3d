# B One Corp — Office 3D Live (Divisi Training, AI Team)

**Versi 1.4**

Visualisasi kantor isometrik 3D (2 lantai) untuk Divisi Training B One Corp, lengkap dengan tim AI agent yang bekerja, berkoordinasi, dan bisa dipantau secara live. Satu file HTML statis (vanilla JS + SVG) — tanpa backend, tanpa build.

## Cara menjalankan

Buka `index.html` di browser, atau jalankan server statis:

```bash
python3 -m http.server 8080   # lalu buka http://localhost:8080
```

## Hub Server (v1.4) — hubungkan dengan Marketing Studio

Server kecil (hanya pustaka bawaan Python) yang menghubungkan kantor Training dengan proyek *Marketing Studio 3D*:

```bash
python3 hub/hub_server.py                       # Hub + halaman Training di http://127.0.0.1:8780
python3 hub/apply_marketing_patch.py ../marketing-office   # pasang widget Hub ke Marketing Studio (sekali saja)
python3 server.py                               # di folder marketing-office, buka http://127.0.0.1:8765
```

- **Training**: buka `http://127.0.0.1:8780` → otomatis terhubung (tombol **🔗 Hub: ON**). Di form ➕ Tugas muncul pilihan *Divisi tujuan* (Training / Marketing). Tugas dari Marketing masuk otomatis ke agent yang sesuai job desk; saat selesai, status dikirim balik ke Marketing.
- **Marketing**: widget **Hub · Training** (pojok kanan bawah) menampilkan tugas masuk (Kerjakan / Selesai + catatan) dan form kirim tugas ke Training.
- API: `/api/hub/ping`, `/state`, `/task`, `/inbox?division=`, `/update`, `/events` (JSON, CORS terbuka). Data disimpan di `hub/hub-data.json` (diabaikan git).
- Artifact/halaman `https` tidak bisa mengakses `http://localhost`; gunakan Hub lewat alamat lokal di atas. Hub hanya berjalan di `127.0.0.1` secara bawaan (`HUB_HOST=0.0.0.0` untuk jaringan lokal).

## Fitur

- **Pemilih versi** — saat dibuka muncul layar *Pilih Versi* (v1.3, v1.2, v1.0). Tombol **🔖 Versi** di header membukanya lagi; opsi *Ingat pilihan saya* melewati layar ini. Versi lama disematkan di dalam `index.html`, jadi tetap satu file.
- **Auto ON/OFF** — tombol **⚡ Auto** menyalakan/mematikan pergerakan otomatis agent (istirahat & aktivitas).
- **Kantor 3D 2 lantai** — Lobby, Diskusi, Training, Bermain, Tim Pelaksana, Dev & L&D, Pantry, Toilet (Lt.1); Ruang Meeting, Koordinator AI, Manager (Lt.2). Geser, zoom, dan putar tampilan 3D.
- **Tema tampilan** — Terang, Gelap, dan Blueprint (tersimpan di browser).
- **Edit Layout** — pindah/putar furnitur dan pintu, tambah/hapus item, perbesar/perkecil ruangan; layout tersimpan di browser dan bisa direset. Agent disembunyikan selama mode edit.
- **AI agent hidup** — figur balok lengkap (kepala, lengan, tangan, kaki), duduk menghadap meja, mengetik saat bekerja, berjalan dengan arah hadap yang sesuai ke area istirahat. Agent hanya bisa berpindah ruangan lewat pintu (pathfinding A*).
- **Profil agent bisa diedit** — nama, gender (♂/♀), beberapa job desk, dan keahlian; tersimpan di browser.
- **Tugas otomatis sesuai job desk** — tombol ➕ Tugas: tugas dicocokkan ke agent paling relevan (atau pilih manual), lalu diproses sampai selesai.
- **Referensi tugas** — lampirkan beberapa link dan dokumen (semua format, maks 4 MB per file) pada tugas.
- **Panel kiri/kanan live** — Tugas Diberikan + Notifikasi (kiri), Aktivitas AI Agent (kanan).
- **Log aktivitas** — riwayat lengkap kejadian tim.
- **Report & dokumen** — tiap tugas menghasilkan dokumen (PDF/DOC/XLS/PPT) yang bisa dibuka dalam viewer dan di-review (Approve / Minta Revisi).
- **Dashboard Profil AI Agent** — job desk, keahlian, performa, dan aktivitas tiap agent.

## Catatan teknis

- Seluruh data (agent, tugas, report) adalah simulasi di sisi klien.
- Alur: `AGENTS` → simulasi (`nudge`, `sendOnBreak`) → `refreshOpenPanels()` memperbarui semua panel.
- Navigasi agent: `navPath()` (A* di grid 0,25 petak) + `stepOK()` memastikan dinding ruangan hanya ditembus lewat celah pintu.
- Preferensi & edit disimpan di `localStorage`: `officeTheme`, `boc-office-layout`, `boc-office-names`, `boc-office-profiles`, `boc-office-auto`, `boc-office-version`, `boc-office-version-remember`, `boc-hub-url`, `boc-hub-on`.
- Validasi sintaks cepat: ekstrak isi `<script>` lalu `node --check`.

## Riwayat versi

- **1.4.4** — 🛠 Agent bisa membuat skill baru lewat alur skill-creator (maksud → draf SKILL.md → uji coba → perbaiki berulang → optimasi deskripsi); hasil berupa kartu SKILL.md yang bisa disalin, tab Riwayat 🛠 Skill Buatan, key localStorage `boc-office-customskills`. Simulasi berbasis template, bukan LLM.
- **1.4.3** — Agent makin pintar (meter 🧠 dari total XP: kerja lebih cepat hingga 35%, kualitas naik); 🕓 Auto-Latih 6x sehari (02/06/10/14/18/22, tiap agent melatih skill terlemah; slot terlewat dijalankan sebagai sesi susulan saat aplikasi dibuka; tombol ON/OFF).
- **1.4.2** — 🗂 Riwayat: tugas selesai + report per tugas (dokumen bisa dibuka), riwayat & detail pelatihan skill, daftar sumber belajar; 🎓 Latih Semua Agent; pelatihan memakai ±80 rujukan web terkurasi (judul/tautan/ringkasan, tidak diunduh live); riwayat tersimpan di browser (`boc-office-trainlog`, `boc-office-history`).
- **1.4.1** — Skill agent dipakai pada pembagian tugas otomatis (skill 3 / job desk 2 / umum 1); Pelatihan Skill: level Lv1–5 + XP per skill, tombol Latih, XP dari tugas selesai; level tinggi diprioritaskan (kunci localStorage `boc-office-skillxp`).
- **1.4** — Hub Server: kirim/terima tugas lintas divisi dengan Marketing Studio 3D (server + widget); pemilih versi memuat v1.4/v1.3/v1.2/v1.0.
- **1.3** — Layar pemilih versi (v1.3 / v1.2 / v1.0, bisa diingat); tombol ⚡ Auto ON/OFF.
- **1.2** — Tema Terang/Gelap/Blueprint; Edit Layout (pindah, putar, tambah, ubah ukuran); desain furnitur & dinding lebih realistis (bayangan lembut, kaca, lantai kayu, papan nama ruangan); Toilet; figur agent baru dengan gerakan berjalan/mengetik/duduk; edit nama, gender, dan job desk agent; referensi tugas (link & dokumen); navigasi agent lewat pintu.
- **1.0** — Kantor 3D 2 lantai, tugas otomatis, panel live, log, report & dokumen, dashboard profil agent.

Artifact live: https://claude.ai/artifact/9E6VNFX1fri61La96J8hfV
