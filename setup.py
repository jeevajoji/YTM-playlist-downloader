from setuptools import setup, find_packages

setup(
    name="ytmusic-downloader",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "ytmusicapi",
        "yt-dlp",
        "mutagen",
        "ffmpeg-python",
        "tqdm",
    ],
    entry_points={
        "console_scripts": [
            "ytmusic-download=ytmusic_downloader.cli:main"
        ]
    },
)