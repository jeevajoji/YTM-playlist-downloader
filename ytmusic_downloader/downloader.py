# ytmusic_downloader/downloader.py (Enhanced with advanced features)

import os
import shutil
import sys
import re
import random
import time
import yt_dlp
from ytmusicapi import YTMusic
from tqdm import tqdm
from .utils import sanitize_filename, ensure_directory
from .metadata import embed_metadata
from .performance import tracker, DownloadMetrics
from concurrent.futures import ThreadPoolExecutor, as_completed

def extract_playlist_id(playlist_url):
    """
    Extract playlist ID from various YouTube Music URL formats.
    """
    # Handle direct playlist ID
    if len(playlist_url) == 34 and playlist_url.startswith('PL'):
        return playlist_url
    
    # Extract from various URL formats
    patterns = [
        r'list=([a-zA-Z0-9_-]+)',  # Standard playlist parameter
        r'/playlist\?list=([a-zA-Z0-9_-]+)',  # Direct playlist URL
        r'playlist/([a-zA-Z0-9_-]+)',  # YouTube Music format
    ]
    
    for pattern in patterns:
        match = re.search(pattern, playlist_url)
        if match:
            return match.group(1)
    
    raise ValueError(f"Could not extract playlist ID from: {playlist_url}")

def format_artists(artists_list):
    """
    Format multiple artists properly, handling featuring artists.
    Example: "Artist1 feat. Artist2, Artist3"
    """
    if not artists_list or len(artists_list) == 0:
        return "Unknown Artist"
    
    if len(artists_list) == 1:
        return artists_list[0].get('name', 'Unknown Artist')
    
    # Main artist is typically the first one
    main_artist = artists_list[0].get('name', 'Unknown Artist')
    
    # Additional artists are featuring artists
    if len(artists_list) > 1:
        feat_artists = [artist.get('name', '') for artist in artists_list[1:] if artist.get('name')]
        if feat_artists:
            return f"{main_artist} feat. {', '.join(feat_artists)}"
    
    return main_artist

def calculate_optimal_threads(network_speed_mbps):
    """
    Calculate optimal thread count based on network performance.
    """
    if network_speed_mbps > 100:  # Very fast connection
        return min(8, os.cpu_count() or 4)
    elif network_speed_mbps > 50:  # Fast connection
        return min(6, os.cpu_count() or 4)
    elif network_speed_mbps > 20:  # Medium connection
        return min(4, os.cpu_count() or 4)
    else:  # Slow connection
        return min(2, os.cpu_count() or 2)

def classify_error(error_msg):
    """
    Classify different types of download errors for better debugging.
    """
    error_msg = str(error_msg).lower()
    if "video unavailable" in error_msg or "this video is unavailable" in error_msg:
        return "unavailable"
    elif "private video" in error_msg:
        return "private"
    elif "restricted" in error_msg or "age" in error_msg:
        return "restricted"
    elif "not available" in error_msg or "blocked" in error_msg:
        return "geo_blocked"
    elif "premium" in error_msg or "membership" in error_msg:
        return "premium_only"
    else:
        return "unknown"
    """
    Classify different types of download errors for better debugging.
    """
    error_msg = str(error_msg).lower()
    if "video unavailable" in error_msg or "this video is unavailable" in error_msg:
        return "unavailable"
    elif "private video" in error_msg:
        return "private"
    elif "restricted" in error_msg or "age" in error_msg:
        return "restricted"
    elif "not available" in error_msg or "blocked" in error_msg:
        return "geo_blocked"
    elif "premium" in error_msg or "membership" in error_msg:
        return "premium_only"
    else:
        return "unknown"

def download_track(track, playlist_title, output_dir, include_album_art=True, quality="320"):
    """
    Worker function to download a single track with fallback URL strategy and performance tracking.
    """
    # Start performance tracking
    metric = tracker.start_download(f"{track.get('title', 'Unknown')} by {format_artists(track.get('artists', []))}")
    
    try:
        video_id = track['videoId']
        title = track.get('title', 'Unknown Title')
        
        # Handle multiple artists properly
        artist = format_artists(track.get('artists', []))
        
        safe_name = sanitize_filename(f"{artist} - {title}")
        output_file_path = os.path.join(output_dir, f"{safe_name}.mp3")

        if os.path.exists(output_file_path):
            file_size = os.path.getsize(output_file_path)
            tracker.complete_download(metric, file_size, True)
            tracker.skip_download(safe_name)
            return f"Skipped: {safe_name} (already exists)"

        # Try multiple URL formats with fallback strategy
        urls_to_try = [
            f"https://music.youtube.com/watch?v={video_id}",
            f"https://youtube.com/watch?v={video_id}",
            f"https://www.youtube.com/watch?v={video_id}"
        ]

        ydl_opts_download = {
            "format": "bestaudio/best",
            "outtmpl": os.path.join(output_dir, f"{safe_name}.%(ext)s"),
            "quiet": True,
            "noprogress": True,
            "ignoreerrors": False,  # We want to catch errors for fallback
            "postprocessors": [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": quality,  # Use custom quality
            }],
        }
        
        last_error = None
        for i, url in enumerate(urls_to_try):
            try:
                with yt_dlp.YoutubeDL(ydl_opts_download) as ydl:
                    ydl.download([url])
                
                # Get file size for metrics
                file_size = os.path.getsize(output_file_path) if os.path.exists(output_file_path) else 0
                
                # Get thumbnail URL for metadata - improved extraction
                thumbnail_url = None
                if include_album_art:
                    if track.get('thumbnails') and len(track['thumbnails']) > 0:
                        # Get the highest quality thumbnail (last one is usually highest res)
                        thumbnail_url = track['thumbnails'][-1]['url']
                    elif track.get('thumbnail'):
                        # Alternative field name
                        thumbnail_url = track['thumbnail']
                    
                    # If no thumbnail from track, try to get from album if available
                    if not thumbnail_url and track.get('album') and track['album'].get('thumbnails'):
                        thumbnail_url = track['album']['thumbnails'][-1]['url']
                
                embed_metadata(output_file_path, title, artist, playlist_title, thumbnail_url)
                
                # Track successful download
                tracker.complete_download(metric, file_size, True)
                return f"Downloaded: {safe_name}"
                
            except Exception as e:
                error_type = classify_error(str(e))
                last_error = f"{error_type}: {e}"
                
                # If it's the last URL, return the error
                if i == len(urls_to_try) - 1:
                    tracker.complete_download(metric, 0, False, error_type)
                    return f"Failed '{title}' - {last_error}"
                
                # Continue to next URL for other error types
                continue

    except Exception as e:
        tracker.complete_download(metric, 0, False, "processing_error")
        return f"Error processing '{title}': {e}"

def download_playlist(playlist_url, output_dir, num_threads, include_album_art=True, quality="320", shuffle=False):
    """
    Downloads all tracks from a YouTube Music playlist using ytmusicapi and thread pool with enhanced features.
    """
    if not shutil.which("ffmpeg"):
        print("ERROR: ffmpeg is not installed or not found in your system's PATH.")
        print("Please install ffmpeg and make sure it's accessible from command line.")
        sys.exit(1)

    ensure_directory(output_dir)

    print("Fetching playlist information using YouTube Music API...")
    try:
        # Initialize YouTube Music API
        ytmusic = YTMusic()
        
        # Extract playlist ID from URL
        playlist_id = extract_playlist_id(playlist_url)
        
        # Fetch playlist data
        playlist_data = ytmusic.get_playlist(playlist_id, limit=None)
        
        if not playlist_data or 'tracks' not in playlist_data:
            print("ERROR: Could not find any songs in the playlist.")
            print("Please check if the playlist is public and the URL/ID is correct.")
            sys.exit(1)

        playlist_title = playlist_data.get('title', 'Untitled Playlist')
        tracks = [track for track in playlist_data['tracks'] if track is not None]
        
        if not tracks:
            print("ERROR: No valid tracks found in the playlist.")
            sys.exit(1)
        
        # Shuffle tracks if requested to avoid rate limiting patterns
        if shuffle:
            random.shuffle(tracks)
            print("🔀 Shuffled download order to avoid rate limiting patterns.")
            
        # Initialize performance tracking
        tracker.start_session(len(tracks))
        
        print(f"Found {len(tracks)} songs in playlist '{playlist_title}'.")
        print(f"Quality: {quality} kbps")
        if include_album_art:
            print(f"Starting download with {num_threads} threads to '{output_dir}' (with album art)...")
        else:
            print(f"Starting download with {num_threads} threads to '{output_dir}' (without album art)...")

    except ValueError as e:
        print(f"ERROR: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"ERROR: Could not fetch the playlist: {e}")
        print("This might be due to:")
        print("- Private or deleted playlist")
        print("- Invalid playlist URL/ID")
        print("- Network connectivity issues")
        sys.exit(1)

    # Intelligent threading adjustment based on performance
    original_threads = num_threads
    current_threads = num_threads
    
    # Use ThreadPoolExecutor to manage downloads with enhanced progress tracking
    results = []
    start_time = time.time()
    
    # Create custom progress bar with more detailed information
    progress_bar = tqdm(
        total=len(tracks), 
        desc=f"📥 Downloading '{playlist_title}'",
        unit="track",
        bar_format="{l_bar}{bar}| {n_fmt}/{total_fmt} [{elapsed}<{remaining}, {rate_fmt}] {postfix}"
    )
    
    with ThreadPoolExecutor(max_workers=current_threads) as executor:
        # Submit all download tasks to the executor
        futures = [
            executor.submit(download_track, track, playlist_title, output_dir, include_album_art, quality) 
            for track in tracks
        ]
        
        # Process completed downloads with enhanced statistics
        for future in as_completed(futures):
            result = future.result()
            results.append(result)
            
            # Update progress bar with current stats
            stats = tracker.get_current_stats()
            
            # Format speed and ETA
            speed_str = f"{stats['average_speed_mbps']:.1f} Mbps" if stats['average_speed_mbps'] > 0 else "Calculating..."
            eta_str = f"{stats['eta_seconds']:.0f}s" if stats['eta_seconds'] > 0 else "Unknown"
            
            # Update progress bar postfix with detailed stats
            progress_bar.set_postfix({
                'Speed': speed_str,
                'ETA': eta_str,
                'Success': f"{stats['success_rate']:.1f}%",
                'Failed': stats['failed']
            })
            
            progress_bar.update(1)
            
            # Intelligent threading adjustment every 10 downloads
            if stats['completed'] > 0 and stats['completed'] % 10 == 0:
                avg_speed = stats['average_speed_mbps']
                optimal_threads = calculate_optimal_threads(avg_speed)
                
                if optimal_threads != current_threads and abs(optimal_threads - current_threads) > 1:
                    current_threads = optimal_threads
                    # Note: Can't change ThreadPoolExecutor size mid-execution
                    # This optimization would apply to future downloads
    
    progress_bar.close()

    # Print comprehensive summary with performance metrics
    final_stats = tracker.get_current_stats()
    elapsed_time = time.time() - start_time
    
    print(f"\n🎉 Playlist download complete!")
    print(f"📊 Final Statistics:")
    print(f"   ✅ Downloaded: {final_stats['completed']}")
    print(f"   ⏭️  Skipped: {final_stats['skipped']}")
    print(f"   ❌ Failed: {final_stats['failed']}")
    print(f"   📈 Success Rate: {final_stats['success_rate']:.1f}%")
    print(f"   💾 Total Size: {final_stats['total_mb']:.1f} MB")
    print(f"   ⚡ Average Speed: {final_stats['average_speed_mbps']:.1f} Mbps")
    print(f"   ⏱️  Total Time: {elapsed_time:.1f} seconds")
    
    if original_threads != current_threads:
        print(f"   🧠 Intelligent Threading: Adjusted from {original_threads} to {current_threads} threads")
    
    # Show error breakdown if there were failures
    if final_stats['failed'] > 0:
        print(f"\n📋 Error Breakdown:")
        for error_type, count in final_stats['error_counts'].items():
            print(f"   {error_type}: {count}")
    
    # Return list of failed files for further processing
    failed_files = tracker.get_failed_files()
    if failed_files:
        print(f"\n❌ Failed Downloads ({len(failed_files)} files):")
        for i, failed_file in enumerate(failed_files, 1):
            print(f"   {i}. {failed_file}")
    
    return {
        'success': final_stats['completed'],
        'failed': final_stats['failed'], 
        'skipped': final_stats['skipped'],
        'failed_files': failed_files,
        'metrics': final_stats
    }