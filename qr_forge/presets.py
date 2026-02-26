"""Preset QR data templates for common use cases."""

from __future__ import annotations

from typing import Optional
from urllib.parse import quote


def wifi(
    ssid: str,
    password: str,
    security: str = "WPA",
    hidden: bool = False,
) -> str:
    """Generate a WiFi network QR code data string.

    Args:
        ssid: Network name.
        password: Network password.
        security: Security type (WPA, WEP, or nopass).
        hidden: Whether the network is hidden.

    Returns:
        WiFi QR code formatted string.
    """
    hidden_flag = "true" if hidden else "false"
    escaped_ssid = _escape_special(ssid)
    escaped_pass = _escape_special(password)
    return f"WIFI:S:{escaped_ssid};T:{security};P:{escaped_pass};H:{hidden_flag};;"


def vcard(
    first_name: str,
    last_name: str,
    *,
    phone: Optional[str] = None,
    email: Optional[str] = None,
    organization: Optional[str] = None,
    title: Optional[str] = None,
    url: Optional[str] = None,
    address: Optional[str] = None,
    note: Optional[str] = None,
) -> str:
    """Generate a vCard 3.0 QR code data string.

    Args:
        first_name: Contact first name.
        last_name: Contact last name.
        phone: Phone number.
        email: Email address.
        organization: Company or organization name.
        title: Job title.
        url: Website URL.
        address: Physical address.
        note: Additional note.

    Returns:
        vCard formatted string.
    """
    lines = [
        "BEGIN:VCARD",
        "VERSION:3.0",
        f"N:{last_name};{first_name}",
        f"FN:{first_name} {last_name}",
    ]
    if organization:
        lines.append(f"ORG:{organization}")
    if title:
        lines.append(f"TITLE:{title}")
    if phone:
        lines.append(f"TEL:{phone}")
    if email:
        lines.append(f"EMAIL:{email}")
    if url:
        lines.append(f"URL:{url}")
    if address:
        lines.append(f"ADR:{address}")
    if note:
        lines.append(f"NOTE:{note}")
    lines.append("END:VCARD")
    return "\n".join(lines)


def url(link: str) -> str:
    """Generate a URL QR code data string.

    Ensures the URL has a scheme prefix.

    Args:
        link: The URL to encode.

    Returns:
        Properly formatted URL string.
    """
    if not link.startswith(("http://", "https://", "ftp://")):
        link = f"https://{link}"
    return link


def email(
    address: str,
    subject: Optional[str] = None,
    body: Optional[str] = None,
) -> str:
    """Generate a mailto QR code data string.

    Args:
        address: Recipient email address.
        subject: Email subject line.
        body: Email body text.

    Returns:
        Mailto URI string.
    """
    mailto = f"mailto:{address}"
    params = []
    if subject:
        params.append(f"subject={quote(subject)}")
    if body:
        params.append(f"body={quote(body)}")
    if params:
        mailto += "?" + "&".join(params)
    return mailto


def sms(
    phone: str,
    message: Optional[str] = None,
) -> str:
    """Generate an SMS QR code data string.

    Args:
        phone: Recipient phone number.
        message: Pre-filled message text.

    Returns:
        SMS URI string.
    """
    sms_uri = f"sms:{phone}"
    if message:
        sms_uri += f"?body={quote(message)}"
    return sms_uri


def _escape_special(value: str) -> str:
    """Escape special characters for WiFi QR strings.

    Args:
        value: The string to escape.

    Returns:
        Escaped string safe for WiFi QR encoding.
    """
    for char in ("\\", ";", ",", '"', ":"):
        value = value.replace(char, f"\\{char}")
    return value
