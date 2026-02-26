"""Allow running qr_forge as a module: python -m qr_forge."""

from .cli import app

if __name__ == "__main__":
    app()
