<div align="center">

<img src="assets/app_icon.png" alt="LocalVoice Logo" width="96" height="96" />

# 🎙️ LocalVoice — %100 Çevrimdışı, 0 MB VRAM AI Metin Okuma & Sesli Kitap Stüdyosu

**🇬🇧 [English README](README.md)** · **🇹🇷 Türkçe (Aktif)** · **[📜 Değişiklik Günlüğü](CHANGELOG.md)**

**Bilgisayarınızdaki PDF, EPUB, Markdown, HTML makaleleri ve panodaki metinleri %100 çevrimdışı, `0 MB VRAM` ile doğal insan sesinde dinleyin veya tek tıkla bölüm işaretli `.m4b` / `.mp3` / `.wav` sesli kitaba dönüştürün — Windows, macOS Apple Silicon ve Linux için Studio 2.0 PyQt6 masaüstü uygulaması.**

[![CI](https://github.com/Andacbasaran/LocalVoice/actions/workflows/ci.yml/badge.svg)](https://github.com/Andacbasaran/LocalVoice/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/Andacbasaran/LocalVoice?style=flat-square&color=F97316)](https://github.com/Andacbasaran/LocalVoice/releases/latest)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![PyQt6](https://img.shields.io/badge/Arayüz-Studio_2.0_(PyQt6)-41CD52?style=flat-square&logo=qt&logoColor=white)](https://pypi.org/project/PyQt6/)
[![VRAM](https://img.shields.io/badge/GPU_/_VRAM-0_MB_(%25100_CPU)-10B981?style=flat-square)](#)
[![Lisans: MIT](https://img.shields.io/badge/Lisans-MIT-F97316?style=flat-square)](LICENSE)

</div>

---

## 🖥️ Studio 2.0 Arayüzü

<div align="center">
  <img src="assets/ui_preview.png" alt="LocalVoice Studio 2.0 — Okuyucu Sahnesi" width="880" />
</div>

<details>
<summary><b>📸 Sesli Kitap Dışa Aktarma Stüdyosu Önizlemesi</b></summary>
<br/>
<div align="center">
  <img src="assets/ui_preview_audiobook.png" alt="LocalVoice Studio 2.0 — Sesli Kitap Stüdyosu" width="860" />
</div>
</details>

---

## ✨ Neden LocalVoice? (v1.0.0 Studio 2.0)

**LocalVoice**; **Speechify**, **ElevenReader** ve **NaturalReader** için geliştirilmiş, gizlilik odaklı, aboneliksiz ve %100 açık kaynaklı masaüstü alternatifidir.

- **📄 Çoklu Doküman Motoru:** `.pdf`, `.epub`, `.md`, `.html` ve `.txt` dosyalarını sürükle-bırak ile açın; otomatik bölüm algılama, kırık PDF tireleme onarımı ve Türkçe/İngilizce kısaltma duyarlı cümle ayrıştırma ile akıcı okuyun.
- **🗣️ Birleşik 0 MB VRAM TTS Motoru:** **Piper ONNX** (Türkçe `DFKI` / `Fahrettin` dahil), **Kokoro ONNX** (82M sinir ağı) ve sıfır indirme gerektiren **Yerel Sistem PCM** yedeği (`macOS say`, `Windows SAPI`, `Linux eSpeak-NG`) + sonraki cümleyi önceden hazırlayan (prefetch) sıfır gecikmeli oynatıcı ve 32-bant canlı FFT spektrum göstergesi.
- **🎧 Tek Tıkla Sesli Kitap Stüdyosu (`.m4b` / `.mp3` / `.wav`):** Seçtiğiniz bölümleri Apple Books ve VLC uyumlu **bölüm işaretli `.m4b`** sesli kitaba, `.mp3` podcast'e veya kayıpsız `.wav` dosyasına dönüştürün.
- **📚 Milisaniye Altı SQLite WAL + FTS5 Kütüphane:** Kaldığınız cümleyi otomatik kaydeder; Türkçe karakter duyarsız arama (`calisiyor` → `çalışıyor`) ile tüm arşivinizi anında tarar.
- **🔤 Özel Telaffuz Sözlüğü:** Teknik terimler ve kısaltmalar (`ONNX`, `SQLite`, `PyQt6`, `FFmpeg`) için özel okunuş kuralları tanımlayın.
- **🛡️ Katı Air-Gapped Gizlilik Kilidi:** Varsayılan olarak aktiftir — siz ses modeli indirmek için açmadıkça **0 dış HTTP isteği** garantisi verir.

---

## 🚀 Hızlı Başlangıç

```bash
git clone https://github.com/Andacbasaran/LocalVoice.git
cd LocalVoice
python3 -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Studio 2.0 arayüzünü demo metinle başlat
python main.py --demo
```

### İsteğe Bağlı Sinir Ağı (ONNX) Motorları
```bash
pip install kokoro-onnx piper-tts
```

### Testler ve Kod Kontrolü
```bash
pytest -v
ruff check .
```

---

## ⌨️ Klavye Kısayolları
| Kısayol | İşlev |
| :--- | :--- |
| `Space` | Oynat / Duraklat |
| `Alt + Sağ` / `Alt + Sol` | Sonraki / Önceki cümle |
| `Ctrl + O` | Dosya Aç (`PDF / EPUB / MD / HTML / TXT`) |
| `Ctrl + Shift + V` | Panodaki metni anında oku |
