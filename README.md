<div align="center">

# 🔳 BlipBox

**A cute little QR code generator.**
Turn text, links, Wi-Fi details, emails, phone numbers and contact cards into crisp, downloadable QR codes.

<p>
  <img src="https://img.shields.io/badge/Python-3.8%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Pillow-Imaging-8A2BE2?style=for-the-badge" alt="Pillow">
  <img src="https://img.shields.io/badge/qrcode-Generator-000000?style=for-the-badge" alt="qrcode">
</p>
<p>
  <img src="https://img.shields.io/badge/Tkinter-Desktop%20GUI-2E8B57?style=for-the-badge&logo=python&logoColor=white" alt="Tkinter">
  <img src="https://img.shields.io/badge/Streamlit-Web%20UI-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Streamlit">
  <img src="https://img.shields.io/badge/CLI-argparse-4D4D4D?style=for-the-badge&logo=gnubash&logoColor=white" alt="CLI">
</p>
<p>
  <img src="https://img.shields.io/badge/License-MIT-yellow?style=flat-square" alt="License: MIT">
  <img src="https://img.shields.io/badge/PRs-welcome-brightgreen?style=flat-square" alt="PRs welcome">
  <img src="https://img.shields.io/badge/Difficulty-Easy-blue?style=flat-square" alt="Difficulty: Easy">
  <img src="https://img.shields.io/badge/Made%20with-%E2%99%A5-ff69b4?style=flat-square" alt="Made with love">
</p>

[Features](#-features) •
[Quick start](#-quick-start) •
[Usage](#-usage) •
[Project structure](#-project-structure) •
[Roadmap](#-roadmap)

</div>

---

## ✨ Features

| | Feature | Details |
|---|---|---|
| 📝 | **Text & URL input** | Bare domains like `example.com` automatically get `https://` |
| 👀 | **Live preview** | See the code before you save it |
| 💾 | **PNG export** | One click download as a PNG image |
| 🛡️ | **Input validation** | Handles empty, oversized, or invalid input with clear messages instead of crashing |
| 🎨 | **Custom colors** | Pick any foreground and background color |
| 🖼️ | **Center logo** | Drop a small image in the middle (error correction auto-raised to **H**) |
| ⚙️ | **Size, border & error correction** | Tune box size, quiet-zone border, and L / M / Q / H recovery levels |
| 📶 | **Wi-Fi codes** | Scan to join a network (WPA, WEP, open, hidden) |
| ✉️ | **Email, phone & contact cards** | `mailto:`, `tel:` and vCard payloads |
| 📦 | **Batch mode** | One QR per line, bundled into a single ZIP |

## 🧰 Tech stack

| Tool | Role |
|---|---|
| ![Python](https://img.shields.io/badge/-Python-3776AB?logo=python&logoColor=white&style=flat-square) | Language |
| ![qrcode](https://img.shields.io/badge/-qrcode-000000?style=flat-square) | QR matrix generation |
| ![Pillow](https://img.shields.io/badge/-Pillow-8A2BE2?style=flat-square) | Image handling, colors, logo overlay |
| ![Tkinter](https://img.shields.io/badge/-Tkinter-2E8B57?logo=python&logoColor=white&style=flat-square) | Desktop interface |
| ![Streamlit](https://img.shields.io/badge/-Streamlit-FF4B4B?logo=streamlit&logoColor=white&style=flat-square) | Web interface (optional) |

## 🚀 Quick start

```bash
# 1. Clone the repo
git clone https://github.com/<your-username>/blipbox.git
cd blipbox

# 2. (Optional) create a virtual environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt
```

> 💡 **Linux users:** Tkinter may need `sudo apt install python3-tk`.
> Streamlit is only needed for the web UI and can be skipped if you only use the desktop app or CLI.

## 🎮 Usage

BlipBox has three front-ends that share the same core engine.

| Interface | Command |
|---|---|
| 🖥️ Desktop app | `python gui.py` |
| 🌐 Web app | `streamlit run streamlit_app.py` |
| ⌨️ Command line | `python cli.py "https://example.com" -o site.png` |

### Command-line examples

```bash
# Simple link
python cli.py "https://example.com" -o site.png

# Custom colors, size and error correction
python cli.py "hello" --fg "#1a73e8" --bg white --box-size 12 --border 2 --ec Q

# QR with a logo in the middle
python cli.py "https://example.com" --logo logo.png

# Wi-Fi network (SSID then password)
python cli.py --wifi MyNetwork MyPassword

# Batch: one QR per line of a text file -> ZIP
python cli.py --batch links.txt --zip codes.zip
```

### Use it as a library

```python
import qr_core as qc

img = qc.generate_qr("https://example.com", fill_color="#6C4DF6", back_color="white")
qc.save_png(img, "my-code.png")

wifi = qc.wifi_payload("MyNetwork", "MyPassword", security="WPA")
qc.save_png(qc.generate_qr(wifi), "wifi.png")
```

## 🗂️ Project structure

```text
blipbox/
├── qr_core.py          # Core logic: validation, payloads, image, ZIP
├── gui.py              # Tkinter desktop app
├── streamlit_app.py    # Streamlit web app
├── cli.py              # Command-line interface
├── requirements.txt    # Dependencies
├── LICENSE
└── README.md
```

## 🧪 Error correction cheat sheet

| Level | Recovers | Best for |
|---|---|---|
| **L** | ~7% | Clean, small codes |
| **M** | ~15% | Everyday default |
| **Q** | ~25% | Printed or slightly worn codes |
| **H** | ~30% | Codes with a logo in the center |

## 🗺️ Roadmap

- [x] Text / URL to QR with PNG export
- [x] Custom colors, size, border, error correction
- [x] Center logo
- [x] Wi-Fi, email, phone and contact-card payloads
- [x] Batch generation to ZIP
- [ ] SVG export
- [ ] Rounded-dot and gradient QR styles
- [ ] Unit tests and GitHub Actions CI

## 🤝 Contributing

Ideas and pull requests are welcome!

1. Fork the repo
2. Create a branch: `git checkout -b feature/my-idea`
3. Commit your changes: `git commit -m "Add my idea"`
4. Push: `git push origin feature/my-idea`
5. Open a Pull Request

## 📄 License

Released under the [MIT License](LICENSE).

<div align="center">

Made with 💜 and a lot of little squares.

</div>
