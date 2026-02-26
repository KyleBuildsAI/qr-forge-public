"""Core QR code generation with custom styling."""

from __future__ import annotations

import io
from pathlib import Path
from typing import Optional, Union

import qrcode
from qrcode.constants import ERROR_CORRECT_L, ERROR_CORRECT_H
from qrcode.image.styledpil import StyledPilImage
from qrcode.image.styles.moduledrawers.pil import (
    SquareModuleDrawer,
    RoundedModuleDrawer,
    CircleModuleDrawer,
    GappedSquareModuleDrawer,
    VerticalBarsDrawer,
    HorizontalBarsDrawer,
)
from PIL import Image, ImageDraw


MODULE_DRAWERS = {
    "square": SquareModuleDrawer,
    "rounded": RoundedModuleDrawer,
    "circle": CircleModuleDrawer,
    "gapped": GappedSquareModuleDrawer,
    "vertical": VerticalBarsDrawer,
    "horizontal": HorizontalBarsDrawer,
}


def generate_qr(
    data: str,
    *,
    fg_color: str = "#000000",
    bg_color: str = "#ffffff",
    size: int = 400,
    logo: Optional[Union[str, Path, Image.Image]] = None,
    module_style: str = "square",
    border: int = 4,
) -> Image.Image:
    """Generate a styled QR code and return it as a PIL Image.

    Args:
        data: The content to encode in the QR code.
        fg_color: Foreground (module) color as hex string.
        bg_color: Background color as hex string.
        size: Output image size in pixels (square).
        logo: Optional center logo as file path or PIL Image.
        module_style: Module drawing style (square, rounded, circle, gapped,
                      vertical, horizontal).
        border: Quiet zone border width in modules.

    Returns:
        PIL Image containing the styled QR code.
    """
    error_correction = ERROR_CORRECT_H if logo else ERROR_CORRECT_L

    qr = qrcode.QRCode(
        version=None,
        error_correction=error_correction,
        box_size=10,
        border=border,
    )
    qr.add_data(data)
    qr.make(fit=True)

    drawer_cls = MODULE_DRAWERS.get(module_style, SquareModuleDrawer)

    img = qr.make_image(
        image_factory=StyledPilImage,
        module_drawer=drawer_cls(),
        back_color=bg_color,
        fill_color=fg_color,
    ).convert("RGBA")

    img = img.resize((size, size), Image.LANCZOS)

    if logo is not None:
        img = _embed_logo(img, logo)

    return img


def _embed_logo(
    qr_img: Image.Image,
    logo: Union[str, Path, Image.Image],
) -> Image.Image:
    """Embed a centered logo onto the QR code image.

    The logo is resized to occupy at most 25% of the QR code area so that
    the high error correction level can compensate for the obscured modules.

    Args:
        qr_img: The base QR code image (RGBA).
        logo: Path to a logo image file or an already-loaded PIL Image.

    Returns:
        The QR code image with the logo composited at the center.
    """
    if isinstance(logo, (str, Path)):
        logo_img = Image.open(logo).convert("RGBA")
    else:
        logo_img = logo.convert("RGBA")

    qr_width, qr_height = qr_img.size
    max_logo_size = int(qr_width * 0.25)

    logo_w, logo_h = logo_img.size
    scale = min(max_logo_size / logo_w, max_logo_size / logo_h)
    new_w = int(logo_w * scale)
    new_h = int(logo_h * scale)
    logo_img = logo_img.resize((new_w, new_h), Image.LANCZOS)

    # Create a white rounded rectangle background for the logo
    padding = 8
    bg_size = (new_w + padding * 2, new_h + padding * 2)
    bg = Image.new("RGBA", bg_size, (255, 255, 255, 255))
    bg_draw = ImageDraw.Draw(bg)
    bg_draw.rounded_rectangle(
        [0, 0, bg_size[0] - 1, bg_size[1] - 1],
        radius=10,
        fill=(255, 255, 255, 255),
    )

    # Center position for background
    bg_x = (qr_width - bg_size[0]) // 2
    bg_y = (qr_height - bg_size[1]) // 2

    # Paste background then logo
    qr_img.paste(bg, (bg_x, bg_y), bg)
    logo_x = (qr_width - new_w) // 2
    logo_y = (qr_height - new_h) // 2
    qr_img.paste(logo_img, (logo_x, logo_y), logo_img)

    return qr_img


def image_to_bytes(img: Image.Image, fmt: str = "png") -> bytes:
    """Convert a PIL Image to bytes in the specified format.

    Args:
        img: The PIL Image to convert.
        fmt: Output format (png or svg). SVG falls back to PNG.

    Returns:
        Image data as bytes.
    """
    buffer = io.BytesIO()
    if fmt.lower() == "svg":
        # SVG output is not natively supported by PIL; return PNG with a note
        img.save(buffer, format="PNG")
    else:
        img.save(buffer, format="PNG")
    buffer.seek(0)
    return buffer.read()


def save_qr(
    img: Image.Image,
    output_path: Union[str, Path],
    fmt: str = "png",
) -> Path:
    """Save a QR code image to disk.

    Args:
        img: The QR code PIL Image.
        output_path: Destination file path.
        fmt: Image format (png).

    Returns:
        Path to the saved file.
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(str(output_path), format=fmt.upper() if fmt.lower() != "svg" else "PNG")
    return output_path
