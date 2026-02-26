"""Command-line interface for QR Forge."""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import typer

from . import __version__

app = typer.Typer(
    name="qr-forge",
    help="Generate styled QR codes with custom colors, logos, and shapes.",
    add_completion=False,
)


def version_callback(value: bool):
    if value:
        typer.echo(f"qr-forge {__version__}")
        raise typer.Exit()


@app.callback()
def main(
    version: bool = typer.Option(
        False,
        "--version",
        "-v",
        help="Show version and exit.",
        callback=version_callback,
        is_eager=True,
    ),
):
    """QR Forge - Generate styled QR codes from the command line."""
    pass


@app.command()
def generate(
    data: str = typer.Argument(..., help="Content to encode in the QR code"),
    output: Path = typer.Option(
        "qr-output.png",
        "-o",
        "--output",
        help="Output file path.",
    ),
    color: str = typer.Option(
        "#000000",
        "--color",
        "-c",
        help="Foreground color (hex).",
    ),
    bg: str = typer.Option(
        "#ffffff",
        "--bg",
        help="Background color (hex).",
    ),
    size: int = typer.Option(
        400,
        "--size",
        "-s",
        help="Image size in pixels.",
        min=100,
        max=2000,
    ),
    logo: Optional[Path] = typer.Option(
        None,
        "--logo",
        "-l",
        help="Path to a center logo image.",
        exists=True,
    ),
    style: str = typer.Option(
        "square",
        "--style",
        help="Module style: square, rounded, circle, gapped, vertical, horizontal.",
    ),
    border: int = typer.Option(
        4,
        "--border",
        help="Quiet zone border width in modules.",
        min=1,
        max=10,
    ),
):
    """Generate a QR code image from arbitrary data."""
    from .generator import generate_qr, save_qr

    img = generate_qr(
        data,
        fg_color=color,
        bg_color=bg,
        size=size,
        logo=logo,
        module_style=style,
        border=border,
    )
    saved = save_qr(img, output)
    typer.echo(f"QR code saved to {saved}")


@app.command()
def wifi(
    ssid: str = typer.Option(..., "--ssid", help="WiFi network name."),
    password: str = typer.Option(..., "--password", help="WiFi password."),
    security: str = typer.Option("WPA", "--security", help="Security type: WPA, WEP, nopass."),
    hidden: bool = typer.Option(False, "--hidden", help="Whether the network is hidden."),
    output: Path = typer.Option("wifi-qr.png", "-o", "--output", help="Output file path."),
    color: str = typer.Option("#000000", "--color", "-c", help="Foreground color (hex)."),
    bg: str = typer.Option("#ffffff", "--bg", help="Background color (hex)."),
    size: int = typer.Option(400, "--size", "-s", help="Image size in pixels.", min=100, max=2000),
    style: str = typer.Option("square", "--style", help="Module style."),
):
    """Generate a WiFi QR code for easy network sharing."""
    from .generator import generate_qr, save_qr
    from .presets import wifi as wifi_preset

    qr_data = wifi_preset(ssid, password, security=security, hidden=hidden)
    img = generate_qr(qr_data, fg_color=color, bg_color=bg, size=size, module_style=style)
    saved = save_qr(img, output)
    typer.echo(f"WiFi QR code saved to {saved}")
    typer.echo(f"SSID: {ssid} | Security: {security}")


@app.command()
def vcard(
    first_name: str = typer.Option(..., "--first", help="First name."),
    last_name: str = typer.Option(..., "--last", help="Last name."),
    phone: Optional[str] = typer.Option(None, "--phone", help="Phone number."),
    email: Optional[str] = typer.Option(None, "--email", help="Email address."),
    organization: Optional[str] = typer.Option(None, "--org", help="Organization."),
    output: Path = typer.Option("vcard-qr.png", "-o", "--output", help="Output file path."),
    color: str = typer.Option("#000000", "--color", "-c", help="Foreground color (hex)."),
    bg: str = typer.Option("#ffffff", "--bg", help="Background color (hex)."),
    size: int = typer.Option(400, "--size", "-s", help="Image size in pixels.", min=100, max=2000),
):
    """Generate a vCard QR code for contact sharing."""
    from .generator import generate_qr, save_qr
    from .presets import vcard as vcard_preset

    qr_data = vcard_preset(
        first_name, last_name, phone=phone, email=email, organization=organization
    )
    img = generate_qr(qr_data, fg_color=color, bg_color=bg, size=size)
    saved = save_qr(img, output)
    typer.echo(f"vCard QR code saved to {saved}")


@app.command()
def serve(
    host: str = typer.Option("0.0.0.0", "--host", "-h", help="Bind host."),
    port: int = typer.Option(8000, "--port", "-p", help="Bind port."),
    reload: bool = typer.Option(False, "--reload", help="Enable auto-reload for development."),
):
    """Start the QR Forge API server."""
    import uvicorn

    typer.echo(f"Starting QR Forge server on {host}:{port}")
    uvicorn.run(
        "qr_forge.api:app",
        host=host,
        port=port,
        reload=reload,
    )
