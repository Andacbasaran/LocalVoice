<div align="center">

<img src="assets/app_icon.png" alt="LocalVoice Logo" width="96" height="96" />

# 🎙️ LocalVoice — %100 Çevrimdışı, 0 MB VRAM Yapay Zeka Sesli Okuma & Sesli Kitap Stüdyosu

**🇹🇷 Türkçe (Aktif)** · **🇬🇧 [English README](README.md)** · **[💻 Uyumluluk Matrisi](COMPATIBILITY.md)** · **[🤝 Katkıda Bulunma](CONTRIBUTING.md)** · **[🛡️ Güvenlik](SECURITY.md)** · **[📜 Değişiklik Günlüğü](CHANGELOG.md)**

**PDF, EPUB, Markdown, HTML makaleleri ve pano metinlerini %100 CPU (`0 MB VRAM`) ile doğal çevrimdışı sese veya bölüm işaretli `.m4b` / `.mp3` / `.wav` sesli kitaplara dönüştürün — abonelik yok, katı Air-Gapped gizlilik modu, SQLite WAL + FTS5 kütüphanesi, Uyku Zamanlayıcısı, SHA-256 Otomatik Güncelleyici ve Windows x64, macOS Apple Silicon ve Linux için Studio 2.0 PyQt6 arayüzü.**

[![Resmi Web Sitesi](https://img.shields.io/badge/🌐_Resmi_Web_Sitesi-localvoice.andacbasaran.com-F97316?style=for-the-badge)](https://localvoice.andacbasaran.com)
[![Windows İndir](https://img.shields.io/badge/⬇️_Windows_x64-LocalVoice.exe_(v1.0.0)-2563EB?style=for-the-badge&logo=windows&logoColor=white)](https://localvoice.andacbasaran.com/downloads/LocalVoice.exe)
[![macOS İndir](https://img.shields.io/badge/⬇️_macOS_Apple_Silicon-LocalVoice--macOS.dmg_(v1.0.0)-18181B?style=for-the-badge&logo=apple&logoColor=white)](https://localvoice.andacbasaran.com/downloads/LocalVoice-macOS.dmg)
[![Linux İndir](https://img.shields.io/badge/⬇️_Linux_x86__64-LocalVoice--Linux.tar.gz_(v1.0.0)-E95420?style=for-the-badge&logo=linux&logoColor=white)](https://localvoice.andacbasaran.com/downloads/LocalVoice-Linux.tar.gz)
[![GitHub Releases](https://img.shields.io/badge/📦_Tüm_Sürümler-Win_%2F_macOS_%2F_Linux-4F46E5?style=for-the-badge&logo=github&logoColor=white)](https://github.com/Andacbasaran/LocalVoice/releases/latest)

[![CI](https://github.com/Andacbasaran/LocalVoice/actions/workflows/ci.yml/badge.svg)](https://github.com/Andacbasaran/LocalVoice/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/Andacbasaran/LocalVoice?style=flat-square&color=F97316)](https://github.com/Andacbasaran/LocalVoice/releases/latest)
[![VRAM](https://img.shields.io/badge/GPU_/_VRAM-0_MB_(%25100_CPU)-10B981?style=flat-square)](#)
[![License: MIT](https://img.shields.io/badge/Lisans-MIT-FB923C?style=flat-square)](LICENSE)

</div>

---

## ✨ Neden LocalVoice? (v1.0.0 Studio 2.0)

**LocalVoice**, **Speechify**, **ElevenReader** ve **NaturalReader** için gizlilik odaklı, %100 açık kaynak ve ücretsiz bir masaüstü alternatifidir.

- **📄 Çoklu Belge Motoru:** `.pdf`, `.epub`, `.md`, `.html` ve `.txt` dosyalarını sürükle-bırak ile veya `Ctrl+Shift+V` ile panodan anında okuyun; otomatik bölüm algılama ve PDF satır sonu tireleme onarımı dahil.
- **🗣️ 0 MB VRAM Birleşik TTS Hattı:** **Piper ONNX** (yerel Türkçe & İngilizce nöral sesler), **Kokoro ONNX** (82M nöral İngilizce) ve indirme gerektirmeyen **Yerleşik OS PCM** (`macOS say`, `Windows SAPI`, `Linux eSpeak-NG`) desteği + canlı 32 bant FFT spektrum göstergesi.
- **🎧 Tek Tıkla Sesli Kitap Stüdyosu (`.m4b` / `.mp3` / `.wav`):** Seçili bölümleri Apple Books ve VLC uyumlu bölüm işaretli `.m4b`, evrensel `.mp3` veya kayıpsız `.wav` sesli kitaba dönüştürün.
- **📚 SQLite WAL + FTS5 Kütüphane & Uyku Zamanlayıcısı:** Kaldığınız cümleyi otomatik yer imler, Türkçe karakter duyarsız FTS5 arama (`calisiyor` → `çalışıyor`) sunar, kütüphaneyi JSON olarak dışa aktarır ve 15–60 dk **Uyku Zamanlayıcısı** içerir.
- **🔤 Özel Telaffuz Sözlüğü:** Teknik terimler ve kısaltmalar (`ONNX`, `SQLite`, `PyQt6`, `FFmpeg`) için anlık (~9.4 µs) okunuş kuralları.
- **🛡️ Katı Air-Gapped Kilidi & SHA-256 Güncelleyici:** Varsayılan olarak **0 dış HTTP isteği** garantiler; yalnızca siz izin verdiğinizde ses modeli indirir veya SHA-256 doğrulamalı GitHub Release güncellemesi yapar.

---

## 🖥️ Studio 2.0 Arayüzü

<div align="center">
  <img src="assets/ui_preview.png" alt="LocalVoice Studio 2.0 — Okuyucu" width="880" />
</div>

<details>
<summary><b>📸 Diğer Ekranlar (Sesli Kitap Dışa Aktarıcı · Ayarlar, Güncelleyici &amp; Donanım Telemetrisi)</b></summary>
<br/>
<div align="center">
  <img src="assets/ui_preview_audiobook.png" alt="LocalVoice Studio 2.0 — Sesli Kitap Stüdyosu" width="860" />
  <br/><br/>
  <img src="assets/ui_preview_settings.png" alt="LocalVoice Studio 2.0 — Ayarlar ve Telemetri" width="860" />
</div>
</details>

---

## 🚀 İndirme ve Kurulum

### Windows (x64 — Windows 10 / 11)
- **Kurulum Dosyası (Önerilen):** [**LocalVoice.exe**](https://localvoice.andacbasaran.com/downloads/LocalVoice.exe) (`LocalVoice-Setup-v1.0.0-Windows-x64.exe`) dosyasını indirin (Türkçe ve İngilizce kurulum sihirbazı destekli).
- **Taşınabilir ZIP:** [GitHub Releases](https://github.com/Andacbasaran/LocalVoice/releases/latest) üzerinden `LocalVoice-Portable-v1.0.0-Windows-x64.zip` paketini çıkarıp doğrudan `LocalVoice.exe` çalıştırın.
- **Paket Yöneticileri:** [`packaging/winget/`](packaging/winget/) ve [`packaging/scoop/`](packaging/scoop/) manifestleri hazırdır.

### macOS (Apple Silicon M1–M4)
- **Yerel DMG (Önerilen):** [**LocalVoice-macOS.dmg**](https://localvoice.andacbasaran.com/downloads/LocalVoice-macOS.dmg) (`LocalVoice-v1.0.0-macOS-arm64.dmg`) dosyasını indirip **LocalVoice.app** uygulamasını `Applications` klasörüne sürükleyin.
- **Homebrew Cask:** [`packaging/homebrew/localvoice.rb`](packaging/homebrew/localvoice.rb) hazır.
- *İlk açılış ipucu:* Gatekeeper imzasız açık kaynak uyarısı verirse Terminal'de çalıştırın:
  ```bash
  xattr -cr "/Applications/LocalVoice.app"
  ```

### Linux (x86_64)
- **Taşınabilir Paket:** [**LocalVoice-Linux.tar.gz**](https://localvoice.andacbasaran.com/downloads/LocalVoice-Linux.tar.gz) paketini indirip çıkarın ve `./LocalVoice/LocalVoice` ile çalıştırın.
- **Önerilen Sistem Paketleri:** `sudo apt install libportaudio2 ffmpeg espeak-ng`

---

## 📊 Performans Ölçümleri

<div align="center">
  <img src="assets/benchmark_chart.png" alt="LocalVoice Performans Grafiği" width="880" />
</div>

| Aşama | Ölçülen Süre | Açıklama |
| :--- | :---: | :--- |
| **Telaffuz Sözlüğü Genişletme** | **9.4 µs** | Kelime sınırına duyarlı kısaltma/terim kuralları |
| **Çok Bölümlü Belge Ayrıştırma** | **0.46 ms** | PDF tireleme onarımı + kısaltma duyarlı cümle bölme |
| **SQLite WAL + FTS5 Arama (1.200 belge)** | **1.65 ms** | Türkçe karakter duyarsız anlık kütüphane araması |
| **WAV Sesli Kitap Birleştirme** | **1.64 ms** | Çok bölümlü 22.05 kHz kayıpsız PCM çıktı |
| **GPU / VRAM Kullanımı** | **0 MB** | %100 CPU — oyun ve IDE'lerle sıfır çakışma |

---

## 📜 Lisans

[MIT Lisansı](LICENSE) altında açık kaynak olarak sunulmuştur. Geliştirici: [Andaç Başaran](https://andacbasaran.com).
