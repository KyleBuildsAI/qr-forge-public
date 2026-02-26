"""Setup configuration for QR Forge."""

from setuptools import setup, find_packages
from pathlib import Path

readme = Path(__file__).parent / "README.md"
long_description = readme.read_text() if readme.exists() else ""

setup(
    name="qr-forge",
    version="0.1.0",
    description="Generate styled QR codes with custom colors, logos, and shapes via API or web UI",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="OpenClaw",
    license="MIT",
    packages=find_packages(),
    include_package_data=True,
    package_data={
        "": ["templates/*.html"],
    },
    python_requires=">=3.10",
    install_requires=[
        "qrcode[pil]>=7.4",
        "Pillow>=10.0",
        "fastapi>=0.110",
        "uvicorn>=0.29",
        "python-multipart>=0.0.9",
        "typer>=0.12",
    ],
    entry_points={
        "console_scripts": [
            "qr-forge=qr_forge.cli:app",
        ],
    },
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Multimedia :: Graphics",
    ],
)
