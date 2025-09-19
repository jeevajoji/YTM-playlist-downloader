# Copilot Instructions for ytmusic-downloader

## Project Overview
- **Purpose:** Download entire YouTube Music playlists as high-quality MP3s via a CLI.
- **Main Flow:**
  - User runs CLI (`ytmusic_downloader/cli.py`) with a playlist ID or URL.
  - Playlist is fetched using `ytmusicapi` for proper YouTube Music API integration.
  - Each track is downloaded with `yt-dlp` using fallback URL strategy (YouTube Music → YouTube).
  - Metadata and album art are embedded using `mutagen` and `requests`.

## Key Components
- `ytmusic_downloader/cli.py`: Enhanced CLI with quality selection, shuffle, and reporting options.
- `ytmusic_downloader/downloader.py`: Core orchestration with intelligent threading, performance tracking, and multiple artists support.
- `ytmusic_downloader/utils.py`: Filename sanitization and directory creation helpers.
- `ytmusic_downloader/metadata.py`: Enhanced metadata embedding with high-quality album art.
- `ytmusic_downloader/performance.py`: Real-time performance tracking, metrics, and ETA calculations.
- `ytmusic_downloader/export_utils.py`: Failed downloads export and performance reporting utilities.

## Developer Workflows
- **Install dependencies:**
  ```bash
  pip install -e .
  ```
- **Run the CLI:**
  ```bash
  # Basic usage
  python -m ytmusic_downloader.cli <playlist_id_or_url> --output <output_folder>
  
  # Advanced usage with all features
  python -m ytmusic_downloader.cli <playlist_id> \
    --quality 320 \
    --threads 4 \
    --shuffle \
    --performance-report \
    --export-failed json
  
  # Skip album art for faster downloads
  python -m ytmusic_downloader.cli <playlist_id> --no-album-art --quality 192
  ```
- **Debugging:**
  - Detailed error classification (unavailable, private, restricted, geo_blocked, premium_only).
  - Download summary shows counts of downloaded/skipped/failed tracks.
  - Fallback URL strategy tries YouTube Music → YouTube → www.YouTube.
  - Album art embedding with high-quality image fetching and format detection.

## Critical Patterns & Solutions
- **URL Fallback Strategy:**
  - Always try YouTube Music URLs first, fallback to regular YouTube if that fails.
  - This solves "video not found" issues for tracks that exist on YouTube but not YouTube Music.
- **Proper API Usage:**
  - Use `ytmusicapi.get_playlist()` for reliable playlist fetching, not yt-dlp flat extraction.
  - Extract `videoId` from ytmusicapi response, not generic `id` field.
- **Error Handling:**
  - Classify errors by type for better debugging and user feedback.
  - Never fail entire download for single track failures.
- **Performance Features:**
  - Custom audio quality selection (128/192/256/320 kbps).
  - Shuffle download order to avoid rate limiting patterns.
  - Real-time download speed display and ETA calculations.
  - Intelligent threading adjustment based on network performance.
  - Multiple artists support with proper featuring artist formatting.
  - Comprehensive performance metrics and failed downloads tracking.
- **Album Art Enhancement:**
  - Automatically downloads and embeds high-quality album art from YouTube Music.
  - Supports multiple image formats (JPEG, PNG, WebP) with proper MIME type detection.
  - Tries higher resolution images when available (w1200-h1200 quality).
  - Optional `--no-album-art` flag to skip album art for faster downloads.
  - Fallback from track thumbnails to album art when available.
- **Advanced Features:**
  - Export failed downloads in TXT/JSON/CSV formats.
  - Generate detailed performance reports with recommendations.
  - Progress visualization with real-time statistics.
  - Thread count optimization based on network speed.

## Integration Points
- **ytmusicapi:** Primary API for fetching playlist metadata and track info.
- **yt-dlp:** Downloads audio with multiple URL fallback strategy.
- **mutagen:** Embeds metadata and album art with proper MIME type detection.
- **requests:** Downloads album art with improved error handling and User-Agent headers.
- **tqdm:** Progress bar for multi-threaded downloads.

## Common Issues & Solutions
- **"Videos not found":** Fixed by proper ytmusicapi usage + URL fallback strategy.
- **Rate limiting:** Use conservative thread count (4 default) and proper error handling.
- **Private/restricted content:** Error classification helps identify the specific issue.
- **Metadata failures:** Non-fatal warnings, don't stop the download process.

## Example: Adding New Features
- **New CLI options:** Add to `cli.py` argument parser and pass to `downloader.py`.
- **New metadata fields:** Update `embed_metadata()` in `metadata.py` with proper ID3 tags.
- **New error types:** Add to `classify_error()` function in `downloader.py`.

## References
- See `downloader.py` for the main workflow and error handling patterns.
- See `requirements.txt` for all dependencies including ytmusicapi.
- See `utils.py` and `metadata.py` for helper functions and conventions.

---
**Update this file if you change major workflows, dependencies, or conventions.**
