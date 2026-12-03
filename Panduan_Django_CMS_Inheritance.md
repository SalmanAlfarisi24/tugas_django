# Panduan Singkat: Django CMS dengan Inheritance (Pewarisan Template)

Ringkasan alur membuat project Django CMS yang memakai inheritance pada template, dari nol sampai halaman berjalan.

---

## 1. Struktur Hasil Akhir

```
NAMA_FOLDER/                 <- folder kerja (nama mahasiswa)
├── env/                     <- virtual environment
└── program/                 <- folder project (hasil djangocms)
    ├── manage.py
    ├── project.db
    ├── program/             <- konfigurasi inti
    │   ├── settings.py
    │   ├── urls.py
    │   ├── static/
    │   │   └── assets/      <- css, js, images, scss
    │   └── templates/
    │       └── themes/
    │           ├── home.html     (PARENT)
    │           ├── main.html     (CHILD - beranda)
    │           └── kontak.html   (CHILD - halaman kontak)
    └── web/                 <- aplikasi Django
        ├── views.py
        └── urls.py
```

Aturan inheritance:

- **Parent** (`home.html`) = kerangka: head, navbar, toolbar, `{% block content %}`, footer.
- **Child** (`main.html`, `kontak.html`) = `{% extends %}` parent + isi blok konten saja.
- Navbar & footer tidak ditulis ulang di child.

---

## 2. Persiapan Environment

Buka Command Prompt (cmd), bukan PowerShell, agar aktivasi venv tidak ditolak.

```bat
pip install virtualenv
mkdir NAMA_FOLDER
cd NAMA_FOLDER
virtualenv env
env\Scripts\activate
```

Prompt berubah menjadi `(env) ...>`. Semua perintah berikut dijalankan dengan `(env)` aktif.

Kalau `virtualenv env` gagal, pakai `python -m venv env` (perilaku setara).

---

## 3. Install Django CMS dan Membuat Project

```bat
pip install djangocms-installer
pip install setuptools pytz legacy-cgi
pip install "setuptools<81"
djangocms program --no-input --language=en --use-tz=yes --timezone=UTC --django-version=stable --cms-version=stable --db=sqlite://localhost/project.db --filer
```

Penjelasan opsi:

- `--no-input` : tidak interaktif, semua nilai dari opsi.
- `--db=sqlite://localhost/project.db` : **wajib format URL**. Nilai `--db=sqlite3` ditolak dengan `UnknownSchemeError`.
- `--filer` : mengaktifkan django-filer (penyimpanan gambar/media).
- Installer otomatis menjalankan `migrate` dan membuat superuser.

Masuk ke folder project:

```bat
cd program
```

---

## 4. Membuat Aplikasi `web`

```bat
python manage.py startapp web
```

Daftarkan di `program/settings.py` pada `INSTALLED_APPS`, di bawah `'program'`:

```python
INSTALLED_APPS = [
    # ...
    'program',
    'web',
]
```

Jangan lupa koma.

---

## 5. Menaruh Asset Template ke Folder Static

1. Ekstrak template (mis. MediCloud dari ThemeWagon).
2. Buat folder `assets` berisi `css`, `js`, `images`, `scss`.
3. Copy folder `assets` ke **`program/program/static/`**.

Hasil:

```
program/program/static/assets/
    ├── index.css
    ├── js/index.js
    ├── images/
    └── scss/
```

Pastikan `settings.py` sudah menunjuk ke sana (bawaan installer):

```python
STATICFILES_DIRS = (
    os.path.join(BASE_DIR, 'program', 'static'),
)
```

> Kesalahan umum: menaruh `assets` di `program/static/` (satu tingkat di atas). Akibatnya semua `/static/assets/...` jadi **404**.

---

## 6. Membuat Parent Template `themes/home.html`

Copy seluruh isi `index.html` template ke `program/program/templates/themes/home.html`, lalu ubah:

**a. Tambahkan load tag di paling atas**

```django
{% load cms_tags sekizai_tags %}
{% load static %}
```

**b. Tambahkan `render_block` untuk CSS** tepat di bawah `</title>`:

```django
<title>Nama Situs</title>
{% render_block "css" %}
```

**c. Ubah path asset menjadi `{% static %}`**

```django
<link rel="stylesheet" href="{% static 'assets/index.css' %}">
<script src="{% static 'assets/js/index.js' %}"></script>
<img src="{% static 'assets/images/logo.svg' %}" alt="Logo">
```

Aturan: yang berupa **file lokal** dibungkus `{% static %}`. Yang berupa **URL eksternal** (CDN, `https://...`) dibiarkan.

**d. Tambahkan block konten di tengah** — di bawah `</nav>`:

```django
  {% cms_toolbar %}
  {% block content %}{% endblock %}
```

**e. Tambahkan `render_block` untuk JS** sebelum `</body>`:

```django
  {% render_block "js" %}
</body>
```

**f. Tambahkan link halaman baru di navbar**

```django
<li class="nav-item"><a href="{% url 'kontak' %}" class="nav-link">Kontak</a></li>
```

---

## 7. Membuat Child Template `themes/main.html`

Isi `main.html`:

```django
{% extends "themes/home.html" %}
{% load static %}
{% load cms_tags %}
{% block content %}

{% if is_home %}

    <!-- Seluruh konten halaman asli (hero, fitur, harga, faq, dst.) -->

{% else %}
<div class="">
    <div class="content mt-5">
        {% placeholder "content" %}
    </div>
</div>
{% endif %}
{% endblock %}
```

Penjelasan:

- `{% extends %}` **harus baris pertama** file child.
- Blok `is_home` → tampilkan konten landing page penuh.
- Blok `else` → tampilkan placeholder CMS, dipakai halaman yang dibuat lewat admin.

---

## 8. Membuat Halaman Kontak `themes/kontak.html`

```django
{% extends "themes/home.html" %}
{% load static %}
{% load cms_tags %}
{% block content %}

{% endblock %}
```

Karena blok kosong, halaman kontak tetap menampilkan navbar dan footer warisan, tanpa konten tengah.

Isi konten bisa ditambah HTML biasa atau `{% placeholder "content" %}`.

---

## 9. Mengatur `views.py`

`web/views.py`:

```python
from django.shortcuts import render


def home_view(request):
    return render(request, "themes/main.html", {
        'is_home': True,
    })


def kontak_view(request):
    return render(request, 'themes/kontak.html', {
    })
```

`is_home: True` adalah penanda yang dipakai `{% if is_home %}` di `main.html`.

---

## 10. Mengatur `urls.py`

`program/urls.py`:

```python
from django.conf import settings
from django.conf.urls.i18n import i18n_patterns
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from web.views import home_view, kontak_view

admin.autodiscover()

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", home_view, name="home"),
    path("kontak/", kontak_view, name="kontak"),
]

urlpatterns += i18n_patterns(
    path("", include("cms.urls")),
)

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
```

Penting:

- Rute `""` dan `"kontak/"` diletakkan **sebelum** `i18n_patterns`, supaya tidak direbut routing Django CMS.
- `i18n_patterns` tidak boleh dihapus.

Buat juga `web/urls.py` sederhana (opsional, untuk kelengkapan aplikasi):

```python
from django.contrib import admin
from django.urls import path

urlpatterns = [
    path('admin/', admin.site.urls),
]
```

---

## 11. Menjalankan dan Menguji

```bat
python manage.py makemigrations
python manage.py migrate
python manage.py runserver
```

Buka browser:

| URL | Hasil yang benar |
|---|---|
| `http://127.0.0.1:8000/` | Landing page lengkap (hero, fitur, harga, faq) |
| `http://127.0.0.1:8000/kontak/` | Navbar + footer tampil, konten tengah kosong |
| `http://127.0.0.1:8000/admin/` | Halaman login admin |

Cek cepat respons:

```bat
curl -s -o NUL -w "%{http_code}" http://127.0.0.1:8000/
curl -s -o NUL -w "%{http_code}" http://127.0.0.1:8000/static/assets/index.css
```

Keduanya harus `200`.

---

## 12. Daftar File yang Diubah atau Dibuat

| No | File | Lokasi | Tindakan |
|---|---|---|---|
| 1 | `settings.py` | `program/program/` | Tambah `'web'` di `INSTALLED_APPS` |
| 2 | `home.html` | `program/program/templates/themes/` | Dibuat (parent) + load tag, static, block, render_block, link navbar |
| 3 | `main.html` | `program/program/templates/themes/` | Dibuat (child) |
| 4 | `kontak.html` | `program/program/templates/themes/` | Dibuat (child) |
| 5 | `views.py` | `program/web/` | `home_view`, `kontak_view` |
| 6 | `urls.py` | `program/program/` | Route `""` dan `"kontak/"` |
| 7 | `assets/` | `program/program/static/` | Copy dari template |

---

## 13. Troubleshooting

| Gejala | Penyebab | Perbaikan |
|---|---|---|
| `TemplateDoesNotExist: themes/home.html` | File/folder salah tempat atau salah eja | Pastikan `templates/themes/home.html` ada; cek `DIRS` di settings |
| Semua `/static/assets/...` 404 | `assets` tidak di `program/program/static/` | Pindahkan ke lokasi yang sesuai `STATICFILES_DIRS` |
| `--use-tz: expected one argument` | Opsi butuh nilai | Tulis `--use-tz=yes` |
| `UnknownSchemeError: Scheme '://'` | `--db` bukan URL valid | Pakai `--db=sqlite://localhost/project.db` |
| `pkg_resources is deprecated` | Versi setuptools terlalu baru | `pip install "setuptools<81"` (peringatan saja, tidak fatal) |
| Halaman `/kontak/` kosong tanpa navbar | Child tidak memakai `{% extends %}` | Pastikan `{% extends "themes/home.html" %}` di baris pertama |
| Navbar/footer tampil ganda | Konten child menyalin ulang navbar | Hapus; navbar/footer hanya di parent |
| `NoReverseMatch: 'kontak'` | Nama route beda/`name=` lupa | Cek `path("kontak/", kontak_view, name="kontak")` |
| Gambar tidak muncul | Path `./assets/...` belum diubah | Ganti ke `{% static 'assets/...' %}` |

---

## 14. Prinsip Singkat

1. Tulis kerangka **sekali** di parent.
2. Child hanya mendefinisikan `{% block content %}`.
3. Ubah hanya di parent → semua halaman ikut berubah.
4. Asset selalu lewat `{% static %}`; URL eksternal dibiarkan.
5. `{% extends %}` wajib di baris pertama child.