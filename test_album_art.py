#!/usr/bin/env python3
"""
Test script to verify album art embedding functionality.
"""

import os
import sys
from ytmusic_downloader.metadata import embed_metadata

def test_album_art_embedding():
    """Test album art embedding with a sample image URL."""
    
    print("Testing album art embedding functionality...")
    
    # Create a test MP3 file (you'll need to have an actual MP3 file to test)
    test_file = "test_output.mp3"
    
    if not os.path.exists(test_file):
        print(f"Please create a test MP3 file named '{test_file}' to test album art embedding.")
        print("You can create one by downloading a single track first.")
        return False
    
    # Test with a sample YouTube thumbnail URL
    sample_thumbnail = "https://i.ytimg.com/vi/dQw4w9WgXcQ/maxresdefault.jpg"
    
    try:
        embed_metadata(
            test_file,
            title="Test Song",
            artist="Test Artist",
            album="Test Album",
            thumbnail_url=sample_thumbnail
        )
        print(f"✓ Successfully embedded metadata and album art in {test_file}")
        return True
        
    except Exception as e:
        print(f"✗ Failed to embed album art: {e}")
        return False

if __name__ == "__main__":
    test_album_art_embedding()