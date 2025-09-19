"""
Utility functions for managing failed downloads and exports.
"""

import json
import csv
from datetime import datetime
from typing import List, Dict

def export_failed_downloads(failed_files: List[str], output_dir: str, format: str = "txt") -> str:
    """
    Export failed downloads to a file in specified format.
    
    Args:
        failed_files: List of failed download filenames
        output_dir: Directory to save the export file
        format: Export format ("txt", "json", "csv")
    
    Returns:
        Path to the exported file
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    if format == "txt":
        filename = f"failed_downloads_{timestamp}.txt"
        filepath = f"{output_dir}/{filename}"
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(f"Failed Downloads - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("=" * 50 + "\n\n")
            
            for i, failed_file in enumerate(failed_files, 1):
                f.write(f"{i}. {failed_file}\n")
                
    elif format == "json":
        filename = f"failed_downloads_{timestamp}.json"
        filepath = f"{output_dir}/{filename}"
        
        data = {
            "timestamp": datetime.now().isoformat(),
            "total_failed": len(failed_files),
            "failed_files": failed_files
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            
    elif format == "csv":
        filename = f"failed_downloads_{timestamp}.csv"
        filepath = f"{output_dir}/{filename}"
        
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(["Index", "Failed_File", "Timestamp"])
            
            for i, failed_file in enumerate(failed_files, 1):
                writer.writerow([i, failed_file, datetime.now().isoformat()])
    
    return filepath

def create_retry_playlist(failed_files: List[str], original_playlist_id: str) -> str:
    """
    Create a text file with commands to retry failed downloads.
    
    Args:
        failed_files: List of failed download filenames
        original_playlist_id: Original playlist ID/URL
    
    Returns:
        Content for retry script
    """
    retry_commands = []
    
    for failed_file in failed_files:
        # Extract potential search terms from filename
        # This is a basic implementation - could be enhanced with better parsing
        search_term = failed_file.replace(" feat. ", " ").replace(" - ", " ")
        
        # Create a comment with the failed file for reference
        retry_commands.append(f"# Failed: {failed_file}")
        retry_commands.append(f"# You may need to search manually for: {search_term}")
        retry_commands.append("")
    
    header = [
        "# Retry Script for Failed Downloads",
        f"# Original playlist: {original_playlist_id}",
        f"# Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"# Total failed downloads: {len(failed_files)}",
        "",
        "# Manual search suggestions:",
        ""
    ]
    
    return "\n".join(header + retry_commands)

def generate_performance_report(metrics: Dict) -> str:
    """
    Generate a detailed performance report.
    
    Args:
        metrics: Performance metrics dictionary
    
    Returns:
        Formatted performance report
    """
    report = [
        "📊 DOWNLOAD PERFORMANCE REPORT",
        "=" * 40,
        "",
        f"📅 Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "",
        "📈 SUMMARY STATISTICS:",
        f"   Total Tracks: {metrics.get('total_tracks', 0)}",
        f"   ✅ Completed: {metrics.get('completed', 0)}",
        f"   ⏭️  Skipped: {metrics.get('skipped', 0)}",
        f"   ❌ Failed: {metrics.get('failed', 0)}",
        f"   📊 Success Rate: {metrics.get('success_rate', 0):.1f}%",
        "",
        "⚡ PERFORMANCE METRICS:",
        f"   💾 Total Downloaded: {metrics.get('total_mb', 0):.1f} MB",
        f"   🚀 Average Speed: {metrics.get('average_speed_mbps', 0):.1f} Mbps",
        "",
    ]
    
    # Add error breakdown if available
    error_counts = metrics.get('error_counts', {})
    if error_counts:
        report.extend([
            "🚨 ERROR BREAKDOWN:",
        ])
        for error_type, count in error_counts.items():
            report.append(f"   {error_type}: {count}")
        report.append("")
    
    # Add failed files list
    failed_files = metrics.get('failed_files', [])
    if failed_files:
        report.extend([
            f"❌ FAILED DOWNLOADS ({len(failed_files)} files):",
        ])
        for i, failed_file in enumerate(failed_files[:10], 1):  # Show first 10
            report.append(f"   {i}. {failed_file}")
        
        if len(failed_files) > 10:
            report.append(f"   ... and {len(failed_files) - 10} more")
        report.append("")
    
    report.extend([
        "💡 RECOMMENDATIONS:",
        "   - For failed downloads, try running again with --shuffle",
        "   - Consider reducing --threads if many failures occurred",
        "   - Check network connection for low success rates",
        "",
        "🔧 TROUBLESHOOTING:",
        "   - Rate limiting: Use --shuffle and lower thread count",
        "   - Geo-blocking: Consider using a VPN",
        "   - Premium content: Some tracks may require YouTube Premium",
        ""
    ])
    
    return "\n".join(report)