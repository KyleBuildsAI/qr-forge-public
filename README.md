# QR Forge

AI-assisted prototype &middot; [Download source](https://github.com/KyleBuildsAI/qr-forge-public/archive/refs/heads/main.zip)

Run the setup commands from the extracted project folder in a Python virtual environment.

Generate styled QR codes with custom colors, logos, and shapes via API, CLI, or web UI.

## Features

- Custom foreground and background colors
- Embed a center logo with automatic sizing and error correction
- Multiple module styles: square, rounded, circle, gapped, vertical bars, horizontal bars
- Preset templates for WiFi, vCard, URL, email, and SMS
- FastAPI web server with interactive web UI
- Command-line interface for scripting and automation

## Installation

```bash
pip install -r requirements.txt
pip install -e .
```

## Quick Start

### CLI

Generate a simple QR code:

```bash
qr-forge generate "https://example.com" -o example.png
```

Generate a styled QR code with custom colors and a logo:

```bash
qr-forge generate "https://example.com" \
    --color "#1e3a5f" \
    --bg "#f0f8ff" \
    --style rounded \
    --logo logo.png \
    --size 600 \
    -o styled.png
```

Generate a WiFi QR code:

```bash
qr-forge wifi --ssid "MyNetwork" --password "secret123"
```

Generate a vCard QR code:

```bash
qr-forge vcard --first John --last Doe --phone "+1555123456" --email john@example.com
```

### API Server

Start the server:

```bash
qr-forge serve --port 8000
```

Or run directly:

```bash
python -m qr_forge
```

### API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/` | Web UI for interactive QR code generation |
| `GET` | `/health` | Health check |
| `POST` | `/generate` | Generate a QR code image |
| `GET` | `/presets/wifi` | Generate WiFi QR data string |
| `GET` | `/presets/vcard` | Generate vCard QR data string |
| `GET` | `/presets/url` | Generate URL QR data string |

### Generate Endpoint

`POST /generate` accepts multipart form data:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `data` | string | (required) | Content to encode |
| `fg_color` | string | `#000000` | Foreground color (hex) |
| `bg_color` | string | `#ffffff` | Background color (hex) |
| `size` | int | `400` | Image size in pixels (100-2000) |
| `module_style` | string | `square` | Module style |
| `border` | int | `4` | Quiet zone width (1-10) |
| `format` | string | `png` | Output format |
| `logo` | file | (none) | Optional center logo image |

### Python Library

```python
from qr_forge.generator import generate_qr, save_qr
from qr_forge.presets import wifi, vcard

# Simple QR code
img = generate_qr("https://example.com", fg_color="#1a1a2e", module_style="rounded")
save_qr(img, "output.png")

# WiFi QR code with logo
data = wifi("MyNetwork", "password123")
img = generate_qr(data, logo="logo.png", size=600)
save_qr(img, "wifi.png")

# vCard
data = vcard("Jane", "Smith", phone="+15551234567", email="jane@example.com")
img = generate_qr(data)
save_qr(img, "contact.png")
```

## Module Styles

| Style | Description |
|-------|-------------|
| `square` | Standard square modules (default) |
| `rounded` | Modules with rounded corners |
| `circle` | Circular modules |
| `gapped` | Square modules with gaps between them |
| `vertical` | Vertical bar modules |
| `horizontal` | Horizontal bar modules |

## Presets

| Preset | Description | Example |
|--------|-------------|---------|
| WiFi | Network connection QR | `wifi("SSID", "pass", security="WPA")` |
| vCard | Contact information | `vcard("John", "Doe", phone="+1555...")` |
| URL | Website link | `url("example.com")` |
| Email | Mailto link | `email("to@ex.com", subject="Hi")` |
| SMS | SMS message | `sms("+1555...", message="Hello")` |

## License

MIT
