# B One Corp — Office 3D Live (Divisi Training, AI Team)

Visualisasi kantor isometrik 3D (2 lantai) untuk Divisi Training B One Corp, lengkap dengan tim AI agent yang bekerja, berkoordinasi, dan bisa dipantau secara live. Satu file HTML statis (vanilla JS + SVG) — tanpa backend, tanpa build.

## Cara menjalankan

Buka `index.html` di browser, atau jalankan server statis:

```bash
python3 -m http.server 8080   # lalu buka http://localhost:8080
```

## Fitur

- **Kantor 3D 2 lantai** — Lobby, Diskusi, Training, Bermain, Tim Pelaksana, Dev & L&D, Pantry (Lt.1); Ruang Meeting, Koordinator AI, Manager (Lt.2). Geser, zoom, dan putar tampilan 3D.
- **AI agent hidup** — duduk di kursi, saling berhadapan di ruang Dev & Pelaksana, berjalan ke area istirahat lewat koridor, ganti nama (tersimpan di `localStorage`).
- **Tugas otomatis sesuai job desk** — tombol ➕ Tugas: tugas dicocokkan ke agent paling relevan (atau pilih manual), lalu diproses sampai selesai.
- **Panel kiri/kanan live** — Tugas Diberikan + Notifikasi (kiri), Aktivitas AI Agent (kanan).
- **Log aktivitas** — riwayat lengkap kejadian tim.
- **Report & dokumen** — tiap tugas menghasilkan dokumen (PDF/DOC/XLS/PPT) yang bisa dibuka dalam viewer dan di-review (Approve / Minta Revisi).
- **Dashboard Profil AI Agent** — job desk, keahlian, performa, dan aktivitas tiap agent.

## Catatan teknis

- Seluruh data (agent, tugas, report) adalah simulasi di sisi klien.
- Alur: `AGENTS` → simulasi (`nudge`, `sendOnBreak`) → `refreshOpenPanels()` memperbarui semua panel.
- Validasi sintaks cepat: ekstrak isi `<script>` lalu `node --check`.

Artifact live: https://claude.ai/artifact/9E6VNFX1fri61La96J8hfV
