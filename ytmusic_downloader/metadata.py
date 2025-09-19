import requests
from mutagen.id3 import ID3, APIC, TIT2, TPE1, TALB, TRCK
from mutagen.mp3 import MP3

def embed_metadata(file_path, title, artist, album=None, thumbnail_url=None):
    """
    Embeds metadata (title, artist, album, and album art) into an MP3 file.
    """
    try:
        audio = MP3(file_path, ID3=ID3)
        
        # Add ID3 tag if it doesn't exist
        if audio.tags is None:
            audio.add_tags()

        audio.tags.add(TIT2(encoding=3, text=title))
        audio.tags.add(TPE1(encoding=3, text=artist))
        if album:
            audio.tags.add(TALB(encoding=3, text=album))
        
        # Embed album art if thumbnail URL is provided
        if thumbnail_url:
            try:
                # Try to get higher quality image by modifying URL parameters
                high_quality_url = thumbnail_url
                if '=' in thumbnail_url:
                    # YouTube thumbnails often accept size parameters
                    # Try to get a larger version (maxresdefault or high quality)
                    base_url = thumbnail_url.split('=')[0]
                    high_quality_url = f"{base_url}=w1200-h1200-l90-rj"  # High quality, cropped
                
                response = requests.get(high_quality_url, timeout=15, headers={
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
                })
                
                # If high quality fails, try original URL
                if response.status_code != 200:
                    response = requests.get(thumbnail_url, timeout=15, headers={
                        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
                    })
                
                response.raise_for_status()
                
                # Determine image format from content type and URL
                content_type = response.headers.get('content-type', '').lower()
                if 'jpeg' in content_type or 'jpg' in content_type or 'jpg' in thumbnail_url.lower():
                    mime_type = 'image/jpeg'
                elif 'png' in content_type or 'png' in thumbnail_url.lower():
                    mime_type = 'image/png'
                elif 'webp' in content_type or 'webp' in thumbnail_url.lower():
                    mime_type = 'image/webp'
                else:
                    # Default to jpeg, most thumbnails are jpeg
                    mime_type = 'image/jpeg'
                
                # Only embed if we got a reasonable amount of data (avoid tiny/corrupt images)
                if len(response.content) > 1000:  # At least 1KB
                    audio.tags.add(APIC(
                        encoding=3,           # UTF-8
                        mime=mime_type,       # Image mime type
                        type=3,               # 3 is for the cover (front)
                        desc='Cover',
                        data=response.content
                    ))
                else:
                    print(f"\nWarning: Thumbnail too small ({len(response.content)} bytes), skipping album art for {file_path}")
                
            except requests.exceptions.RequestException as e:
                print(f"\nWarning: Failed to download album art from {thumbnail_url}: {e}")
            except Exception as e:
                print(f"\nWarning: Failed to embed album art for {file_path}: {e}")

        audio.save()
        
    except Exception as e:
        print(f"\nWarning: Metadata embedding failed for {file_path}: {e}")
        # Don't fail the entire download just because metadata failed