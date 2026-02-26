"""FastAPI application for QR code generation."""

from __future__ import annotations

import io
from typing import Optional

from fastapi import FastAPI, File, Form, Query, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse, StreamingResponse
from PIL import Image

from . import __version__
from .generator import generate_qr, image_to_bytes
from .presets import wifi as wifi_preset, vcard as vcard_preset, url as url_preset

app = FastAPI(
    title="QR Forge",
    description="Generate styled QR codes with custom colors, logos, and shapes.",
    version=__version__,
)

WEB_UI_HTML = None


def _load_web_ui() -> str:
    """Load the web UI HTML template, with fallback paths."""
    from pathlib import Path

    candidates = [
        Path(__file__).parent.parent / "templates" / "index.html",
        Path(__file__).parent / "templates" / "index.html",
    ]
    for path in candidates:
        if path.exists():
            return path.read_text()
    return "<html><body><h1>QR Forge</h1><p>Web UI template not found.</p></body></html>"


@app.get("/", response_class=HTMLResponse)
async def web_ui():
    """Serve the web-based QR code generator UI."""
    global WEB_UI_HTML
    if WEB_UI_HTML is None:
        WEB_UI_HTML = _load_web_ui()
    return HTMLResponse(content=WEB_UI_HTML)


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "ok", "version": __version__}


@app.post("/generate")
async def generate(
    data: str = Form(..., description="Content to encode in the QR code"),
    fg_color: str = Form("#000000", description="Foreground color (hex)"),
    bg_color: str = Form("#ffffff", description="Background color (hex)"),
    size: int = Form(400, ge=100, le=2000, description="Image size in pixels"),
    module_style: str = Form("square", description="Module style: square, rounded, circle, gapped"),
    border: int = Form(4, ge=1, le=10, description="Quiet zone border width"),
    format: str = Form("png", description="Output format: png or svg"),
    logo: Optional[UploadFile] = File(None, description="Optional center logo image"),
):
    """Generate a styled QR code image.

    Accepts form data with QR content, styling options, and an optional logo
    file. Returns the generated QR code as a PNG image stream.
    """
    logo_img = None
    if logo is not None and logo.filename:
        logo_bytes = await logo.read()
        if logo_bytes:
            logo_img = Image.open(io.BytesIO(logo_bytes))

    img = generate_qr(
        data,
        fg_color=fg_color,
        bg_color=bg_color,
        size=size,
        logo=logo_img,
        module_style=module_style,
        border=border,
    )

    img_bytes = image_to_bytes(img, fmt=format)
    media_type = "image/png"

    return StreamingResponse(
        io.BytesIO(img_bytes),
        media_type=media_type,
        headers={"Content-Disposition": f"inline; filename=qr-forge.{format}"},
    )


@app.get("/presets/wifi")
async def preset_wifi(
    ssid: str = Query(..., description="WiFi network name"),
    password: str = Query(..., description="WiFi password"),
    security: str = Query("WPA", description="Security type: WPA, WEP, nopass"),
    hidden: bool = Query(False, description="Whether the network is hidden"),
):
    """Generate WiFi QR code data string from parameters."""
    qr_data = wifi_preset(ssid, password, security=security, hidden=hidden)
    return JSONResponse({"data": qr_data, "preset": "wifi"})


@app.get("/presets/vcard")
async def preset_vcard(
    first_name: str = Query(..., description="First name"),
    last_name: str = Query(..., description="Last name"),
    phone: Optional[str] = Query(None, description="Phone number"),
    email: Optional[str] = Query(None, description="Email address"),
    organization: Optional[str] = Query(None, description="Organization"),
    title: Optional[str] = Query(None, description="Job title"),
    url: Optional[str] = Query(None, description="Website URL"),
):
    """Generate vCard QR code data string from parameters."""
    qr_data = vcard_preset(
        first_name,
        last_name,
        phone=phone,
        email=email,
        organization=organization,
        title=title,
        url=url,
    )
    return JSONResponse({"data": qr_data, "preset": "vcard"})


@app.get("/presets/url")
async def preset_url(
    link: str = Query(..., description="URL to encode"),
):
    """Generate URL QR code data string."""
    qr_data = url_preset(link)
    return JSONResponse({"data": qr_data, "preset": "url"})
