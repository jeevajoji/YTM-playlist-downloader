# 🎵 YouTube Music Playlist Downloader

A powerful CLI tool to download entire YouTube Music playlists in high-quality MP3 format with advanced features including real-time progress tracking, intelligent threading, and comprehensive performance metrics.

## ✨ Features

### 🎧 **Audio Quality & Formats**
- **Custom quality selection**: 128, 192, 256, or 320 kbps
- **High-quality MP3 output** with proper metadata
- **Album art embedding** with high-resolution images
- **Multiple artists support** with proper "feat." formatting

### ⚡ **Performance & Optimization**
- **Intelligent threading** that adapts to network performance
- **Shuffle download order** to avoid rate limiting patterns
- **Real-time download speed** display and ETA calculations
- **Performance metrics** with detailed statistics and reports

### 📊 **Progress & Monitoring**
- **Enhanced progress bars** with speed, ETA, and success rate
- **Failed downloads tracking** with export options (TXT/JSON/CSV)
- **Comprehensive error classification** and reporting
- **Performance reports** with optimization recommendations

### 🛡️ **Reliability & Error Handling**
- **URL fallback strategy**: YouTube Music → YouTube → www.YouTube
- **Proper YouTube Music API integration** using ytmusicapi
- **Graceful error handling** that doesn't stop entire downloads
- **Resume capability** for interrupted sessions

---

## 📦 Installation

```bash
git clone https://github.com/yourusername/ytmusic-downloader.git
cd ytmusic-downloader
pip install -e .
```

## 🚀 Usage

### Basic Usage
```bash
python -m ytmusic_downloader.cli PLAYLIST_ID_OR_URL
```

### Advanced Usage
```bash
# High quality with all features
python -m ytmusic_downloader.cli PLrAchXyGU2qRj1jJJyQkpKhWOZjNQ8kLr \
    --output ./my-music \
    --quality 320 \
    --threads 6 \
    --shuffle \
    --performance-report \
    --export-failed json

# Fast download without album art
python -m ytmusic_downloader.cli PLrAchXyGU2qRj1jJJyQkpKhWOZjNQ8kLr \
    --quality 192 \
    --no-album-art \
    --threads 8

# Performance monitoring
python -m ytmusic_downloader.cli PLrAchXyGU2qRj1jJJyQkpKhWOZjNQ8kLr \
    --shuffle \
    --performance-report \
    --export-failed csv
```

## 🎛️ Command Line Options

| Option | Description | Default |
|--------|-------------|---------|
| `playlist_id` | YouTube Music playlist ID or URL | Required |
| `-o, --output` | Output directory for downloaded files | `./music` |
| `-q, --quality` | Audio quality: 128/192/256/320 kbps | `320` |
| `-t, --threads` | Number of simultaneous downloads | `4` |
| `--shuffle` | Randomize download order (avoid rate limiting) | `False` |
| `--no-album-art` | Skip downloading album art for faster speeds | `False` |
| `--export-failed` | Export failed downloads (txt/json/csv) | `None` |
| `--performance-report` | Generate detailed performance report | `False` |

## � Performance Features

### Real-time Monitoring
- **Download speed** in Mbps
- **ETA calculations** based on current performance
- **Success rate** tracking
- **Live statistics** during download

### Intelligent Threading
- **Auto-adjusts** thread count based on network performance
- **Prevents rate limiting** with smart throttling
- **Optimizes** for your connection speed

### Failed Downloads Management
- **Tracks and lists** all failed downloads
- **Export options** in multiple formats
- **Error classification** for better debugging
- **Retry suggestions** and troubleshooting tips

## 📊 Sample Output

```
🔀 Shuffled download order to avoid rate limiting patterns.
Found 25 songs in playlist 'My Favorite Hits'.
Quality: 320 kbps
Starting download with 4 threads to './music' (with album art)...

📥 Downloading 'My Favorite Hits': 100%|████████| 25/25 [02:34<00:00, 0.16track/s] 
Speed: 12.3 Mbps, ETA: 0s, Success: 96.0%, Failed: 1

🎉 Playlist download complete!
📊 Final Statistics:
   ✅ Downloaded: 24
   ⏭️  Skipped: 0
   ❌ Failed: 1
   📈 Success Rate: 96.0%
   💾 Total Size: 156.7 MB
   ⚡ Average Speed: 12.3 Mbps
   ⏱️  Total Time: 154.2 seconds
   🧠 Intelligent Threading: Adjusted from 4 to 6 threads

❌ Failed Downloads (1 files):
   1. Artist Name feat. Another Artist - Song Title
```

## 🔧 Requirements

- **Python 3.7+**
- **ffmpeg** (for audio conversion)
- **Internet connection**

### Dependencies
- `ytmusicapi` - YouTube Music API
- `yt-dlp` - Video/audio downloader
- `mutagen` - Audio metadata handling
- `tqdm` - Progress bars
- `requests` - HTTP requests

## 💡 Pro Tips

- **Use `--shuffle`** for large playlists to avoid rate limiting
- **Lower thread count** if experiencing many failures
- **Use `--no-album-art`** for faster downloads on slow connections
- **Export failed downloads** to retry later manually
- **Generate performance reports** to optimize future downloads

## 🚨 Troubleshooting

### Common Issues
- **Rate limiting**: Use `--shuffle` and reduce `--threads`
- **Geo-blocking**: Some content may be region-restricted
- **Premium content**: Requires YouTube Premium subscription
- **Network issues**: Check internet connection and try again

### Error Types
- `unavailable`: Video no longer exists
- `private`: Private or deleted content
- `restricted`: Age-restricted content
- `geo_blocked`: Region-locked content
- `premium_only`: Requires premium subscription

## 📄 License

This project is for educational purposes only. Please respect YouTube's Terms of Service and copyright laws.

---

**🎵 Happy downloading!** If you find this tool useful, please ⭐ star the repository!
