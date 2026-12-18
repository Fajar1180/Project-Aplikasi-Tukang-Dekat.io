# TukangDekat — Aplikasi Pemesanan Jasa Lokal

Platform digital yang menghubungkan pelanggan dengan penyedia jasa lokal (tukang/teknisi) untuk memesan layanan, melacak progres, dan melakukan pembayaran secara online. Tersedia aplikasi **mobile (Flutter)**, **API + dashboard web (Laravel)**, dan halaman landing statis.

> Catatan: repo ini berisi beberapa berkas sumber yang masih memiliki *marker* merge conflict (`<<<<<<<`/`>>>>>>>`) dari sinkronisasi antar-repo. Selesaikan konflik tersebut (lihat bagian *Catatan Penting*) sebelum menjalankan/menjalankan ulang penuh.

---

## Fitur Utama

Berdasarkan `routes/api.php`, `routes/web.php`, dan `app/Http/Controllers`:

- **Autentikasi & profil** — registrasi (customer/provider/admin/treasurer), login, sesi SPA, logout, update profil, foto profil (Laravel Sanctum).
- **Katalog jasa** — daftar kategori, provider, layanan, pencarian provider (`?q=`), detail provider, ulasan provider.
- **Alur pesanan (order lifecycle)** — buat order (dengan lampiran foto & lokasi), daftar order, detail, respons/terima–tolak (provider), progres & pelunasan, batalkan, upload lampiran, dan chat pesanan.
- **Pembayaran (QRIS)** — inisiasi pembayaran, cek status, generate QRIS, konfirmasi, tangkap gambar QRIS; webhook pembayaran dari **Midtrans / Xendit / QRIS**; driver simulasi tersedia.
- **Dashboard provider** — pesanan masuk, update progres, lampiran, manajemen layanan, profil & area layanan.
- **Admin** — pengguna & role, verifikasi & persetujuan provider, approval layanan, pemrosesan payout (payouts/pending/process), laporan & export, health, tes N8n & webhook.
- **Bendahara (Treasurer)** — pending payouts, detail, export & laporan, pemrosesan payout, tes N8n & webhook payout.
- **Notifikasi** — layanan notifikasi N8n (`N8nNotificationService`) + email (Mailtrap).
- **Monitoring** — endpoint `/metrics` (Prometheus).

---

## Tech Stack

| Komponen | Teknologi | Keterangan |
|----------|-----------|------------|
| Backend | PHP ^8.2, Laravel ^12 | REST API + dashboard web |
| Autentikasi | Laravel Sanctum ^4 | Token & sesi |
| Database | MySQL (default `db_tukangdekat`) | SQLite untuk pengujian |
| Mobile | Flutter (Riverpod, Dio, Flutter Map/OSM) | Aplikasi pelanggan |
| Payment | Midtrans / Xendit / QRIS + driver simulasi | Gateway & webhook |
| Notifikasi | N8n + Mailtrap | Email & webhook |
| Landing | HTML statis (`website/`) | Halaman depan |
| CI/CD | GitHub Actions (`backend/.github/workflows/`) | Pipeline staging |
| Pengujian | PHPUnit, Playwright | Feature & e2e |

---

## Cara Instalasi

Prasyarat: **PHP 8.2+**, **Composer**, **Node.js**, dan **MySQL**.

### 1) Backend (Laravel)
```bash
cd backend
composer install
composer run setup        # copy .env.example -> .env, key:generate, migrate, build aset
```

Atau manual:
```bash
cd backend
cp .env.example .env
composer install
php artisan key:generate
php artisan migrate --seed   # buat data & akun demo
```

Atur `.env` sesuai lingkungan Anda (kredensial DB, driver payment, Mailtrap, N8n). `composer run setup` sudah menyalin `.env.example` sehingga *marker* conflict di `backend/.env` tidak ikut terbawa — namun `backend/.env.example` itu sendiri masih perlu ditata ulang (lihat *Catatan Penting*).

### 2) Mobile (Flutter)
```bash
cd mobile
flutter pub get
flutter analyze
flutter run -d <device>
```

### 3) Landing statis
Buka `website/index.html` (atau sajikan folder `website/` dengan web server).

### 4) Opsi Docker
`docker-compose.yml` menyediakan service `backend` (port 8000) dan `db` (port 3306):
```bash
docker compose up -d --build
docker compose exec backend php artisan migrate --seed
```

---

## Cara Menjalankan

### Backend
```bash
cd backend
composer run dev            # server + worker antrian + log + vite (dev)
php artisan serve           # hanya server HTTP
php artisan queue:work      # worker antrian (payout, notifikasi)
```

### Verifikasi
```bash
curl http://localhost/api/health
curl http://localhost/api/health?role=admin      # role admin
curl http://localhost/api/metrics                # metrics Prometheus
```

### Pengujian
```bash
cd backend
composer run test           # PHPUnit
# e2e:
cd backend/e2e && npm install && npx playwright install chromium
npx playwright test
```

### Akun Demo
Seeder (`database/seeders/`) membuat data kategori, provider, dan pengguna demo. Jalankan `php artisan migrate --seed` lalu gunakan kredensial dari seeder sesuai role.

---

## 🚀 Cara Menjalankan (Live Demo)

Langkah cepat menjalankan backend Laravel (dashboard web + API) secara lokal:

```bash
# 1) Kloning & masuk ke backend
git clone https://github.com/Fajar1180/Project-Aplikasi-Tukang-Dekat.io.git
cd Project-Aplikasi-Tukang-Dekat.io/backend

# 2) Install dependensi PHP
composer install

# 3) Siapkan environment
cp .env.example .env
# Atur di .env: DB_CONNECTION=mysql, DB_DATABASE=<nama_db>, DB_USERNAME=root, DB_PASSWORD=
php artisan key:generate

# 4) Migrasi & seed (data demo + akun admin)
php artisan migrate --seed

# 5) Build aset frontend (butuh Node.js)
npm install && npm run build

# 6) Jalankan server
php artisan serve --host=127.0.0.1 --port=8085
```

7) Buka `http://127.0.0.1:8085` di browser:
   - Halaman depan (landing) di `/`
   - Login demo di `/login` (akun admin default dibuat `AdminSeeder`; lihat `database/seeders/AdminSeeder.php` — bisa di-override via env `ADMIN_SEED_EMAIL`/`ADMIN_SEED_PASSWORD`)
   - Dashboard admin di `/admin/dashboard` (butuh login)
   - Endpoint API di `http://127.0.0.1:8085/api/...`

> Aplikasi mobile (Flutter) ada di folder `mobile/` — jalankan sesuai bagian *Cara Instalasi → Mobile*. Screenshot UI di bawah diambil dari backend Laravel via `scripts/capture_screenshots.py` (Playwright, headless Chromium).

---

## Struktur Repository

```
├── backend/        # Laravel API + dashboard web (admin/treasurer)
│   ├── app/Http/Controllers/Api   # controller API
│   ├── app/Http/Controllers       # controller web
│   ├── app/Services               # N8nNotification, XenditPayout, PaymentGateway
│   ├── database/{migrations,seeders}
│   └── routes/{api,web}.php
├── mobile/         # Aplikasi Flutter (fitur auth, katalog, order, admin, maps)
├── website/        # Landing page statis
├── docs/           # SRS, diagram, dokumentasi API & pengujian
├── postman/        # Koleksi & environment Postman
├── scripts/        # Utilitas (deploy, n8n, monitoring)
├── docker-compose.yml
└── README.md
```

---

## Catatan Penting

Beberapa berkas masih membawa *marker* merge conflict (`<<<<<<<`/`=======`/`>>>>>>> repo-b/main`) dari sinkronisasi antar-repo, antara lain:

- `backend/routes/api.php`, `backend/routes/web.php`
- `backend/.env.example`
- `backend/composer.json`, `backend/database/seeders/AdminSeeder.php`
- `backend/app/Http/Controllers/Api/*.php`, `backend/app/Models/*.php`
- `mobile/pubspec.yaml`, beberapa `mobile/lib/**.dart`

Untuk menjalankan aplikasi secara utuh, selesaikan konflik pada file-file tersebut (pilih sisi `HEAD` atau `repo-b/main` secara konsisten, lalu hapus marker-nya). Verifikasi dengan `php -l` (backend) dan `flutter analyze` (mobile) setelah konflik terselesaikan.

> Update: seluruh *marker* conflict di `backend/` (routes, controllers, models, migrations, seeders, views) sudah terselesaikan dan backend dapat dijalankan. File `mobile/` masih membawa marker conflict dan perlu diselesaikan sebelum `flutter pub get` / `flutter run`.

---

## 📸 Tampilan Aplikasi

Screenshot diambil dari backend Laravel (via `scripts/capture_screenshots.py`, Chromium headless 1440×900 @2x).

### Halaman Depan (Landing)
![Landing page TukangDekat](docs/img/01-home.png)
Halaman depan TukangDekat: navigasi Login/Register dan hero "Temukan Tukang Profesional".

### Form Login
![Halaman login](docs/img/02-login.png)
Login berbasis sesi server (Sanctum) — dipakai dashboard web & panel admin.

### Dashboard Admin
![Dashboard admin](docs/img/03-admin-dashboard.png)
Ringkasan total user, provider, order aktif, dan aktivitas/notifikasi admin.

### Manajemen Kategori Jasa
![Manajemen kategori](docs/img/04-admin-categories.png)
Tabel kategori layanan (service list) dengan aksi tambah kelola kategori.

### Pemesanan & Pembayaran
![Pemesanan dan pembayaran](docs/img/05-admin-orders.png)
Dashboard order & pembayaran untuk pemantauan transaksi dan settlement.
