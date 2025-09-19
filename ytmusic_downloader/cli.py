# ytmusic_downloader/cli.py (Updated)

import argparse
from . import downloader
from .__init__ import __version__

def main():
    parser = argparse.ArgumentParser(
        description="Download a YouTube Music playlist in high-quality MP3 format."
    )
    parser.add_argument(
        "playlist_id", 
        help="The ID or full URL of the YouTube Music playlist."
    )
    parser.add_argument(
        "-o", "--output", 
        default="./music", 
        help="The folder where songs will be saved (default: ./music)."
    )
    # Add a new argument for threads
    parser.add_argument(
        "-t", "--threads",
        type=int,
        default=4,  # Reduced default to be more conservative
        help="Number of simultaneous downloads (default: 4)."
    )
    parser.add_argument(
        "-q", "--quality",
        choices=["128", "192", "256", "320"],
        default="320",
        help="Audio quality in kbps (default: 320)."
    )
    parser.add_argument(
        "--shuffle",
        action="store_true",
        help="Randomize download order to avoid rate limiting patterns."
    )
    parser.add_argument(
        "--no-album-art",
        action="store_true",
        help="Skip downloading and embedding album art."
    )
    parser.add_argument(
        "--export-failed",
        choices=["txt", "json", "csv"],
        help="Export failed downloads to specified format."
    )
    parser.add_argument(
        "--performance-report",
        action="store_true",
        help="Generate detailed performance report after download."
    )
    parser.add_argument(
        '--version', 
        action='version', 
        version=f'%(prog)s {__version__}'
    )
    args = parser.parse_args()

    try:
        # Pass the new arguments to the downloader function
        result = downloader.download_playlist(
            args.playlist_id, 
            args.output, 
            args.threads, 
            not args.no_album_art,
            args.quality,
            args.shuffle
        )
        
        # Handle post-download tasks
        if result and isinstance(result, dict):
            # Export failed downloads if requested
            if args.export_failed and result.get('failed_files'):
                from .export_utils import export_failed_downloads
                export_path = export_failed_downloads(
                    result['failed_files'], 
                    args.output, 
                    args.export_failed
                )
                print(f"\n📄 Failed downloads exported to: {export_path}")
            
            # Generate performance report if requested
            if args.performance_report:
                from .export_utils import generate_performance_report
                report = generate_performance_report(result['metrics'])
                
                report_path = f"{args.output}/performance_report.txt"
                with open(report_path, 'w', encoding='utf-8') as f:
                    f.write(report)
                
                print(f"\n📊 Performance report saved to: {report_path}")
                print("\n" + "="*50)
                print(report)
    except KeyboardInterrupt:
        print("\nDownload interrupted by user.")
    except Exception as e:
        print(f"\nFatal error: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())