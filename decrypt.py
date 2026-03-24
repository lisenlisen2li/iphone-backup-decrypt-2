"""
iPhone Backup Decryptor & Extractor
Author: [lisenlisen2li]
Date: 2026-03-24
Description: A tool to fully decrypt and extract encrypted iPhone backups 
             made via Finder/iTunes, featuring App Domain mapping.
"""

__version__ = "1.0.0"

from pathlib import Path
from iOSbackup import iOSbackup
import argparse
import os
import sys

parser = argparse.ArgumentParser(description="iPhone Backup Decryptor CLI")
parser.add_argument("-b", "--backup", help="Path to the encrypted backup folder (UDID).", required=True)
parser.add_argument("-p", "--password", help="Password of the encrypted backup.", required=True)
parser.add_argument("-o", "--output", help="Output directory path", default="full_extraction")

args = parser.parse_args()

folder_name = args.backup.strip()
password = args.password.strip()
output_path = Path(args.output)
script_dir = Path(__file__).parent.resolve()

# Set output path
if output_path:
    output_path = Path(output_path)
else:
    output_path = script_dir / "full_extraction"

try:
    print(f"Reading backup from {script_dir} and deriving decryption key...")
    temp_backup = iOSbackup(udid=folder_name, cleartextpassword=password, backuproot=script_dir)
    
    derived_key = temp_backup.getDecryptionKey()
    if not derived_key:
        print("Error: Failed to derive decryption key. Check the password and try again.")
        sys.exit(1)
        
    print(f"Derived key: {derived_key[:10]}...")

    print("Initializing decryption filesystem...")
    backup = iOSbackup(udid=folder_name, derivedkey=derived_key, backuproot=script_dir)
    
    # Create output directory
    try:
        output_path.mkdir(parents=True, exist_ok=True)
        print(f"Output directory is ready: {output_path}")
    except Exception as e:
        print(f"Error: Failed to create output directory: {e}")
        sys.exit(1)
    
    print(f"Starting full extraction to: {output_path}")
    
    # Get all files
    try:
        all_files = backup.getBackupFilesList()
        total = len(all_files)
        print(f"Found {total} files")
    except Exception as e:
        print(f"Error: Failed to retrieve file list: {e}")
        sys.exit(1)
    
    if total == 0:
        print("Warning: No files found in the backup.")
        sys.exit(0)

    # Build domain -> app name mapping (attempt to read Info.plist per app)
    try:
        import plistlib
        from io import BytesIO
        import json

        domains_map = {}
        domains = backup.getDomains() or []

        for domain in domains:
            app_name = None
            bundle_id = None
            if domain.startswith('AppDomain-'):
                bundle_id = domain.split('AppDomain-', 1)[1]

            # try to find an Info.plist for this domain in the manifest
            for entry in all_files:
                if not isinstance(entry, dict):
                    continue
                if entry.get('domain') != domain:
                    continue
                rel = entry.get('relativePath')
                if not rel:
                    continue
                if rel.endswith('Info.plist') or rel.endswith('/Info.plist'):
                    try:
                        data = backup.getRelativePathDecryptedData(rel)
                        if not data:
                            continue
                        pl = plistlib.loads(data)
                        app_name = pl.get('CFBundleDisplayName') or pl.get('CFBundleName') or pl.get('CFBundleExecutable')
                        if not bundle_id:
                            bundle_id = pl.get('CFBundleIdentifier')
                        break
                    except Exception:
                        continue

            domains_map[domain] = {'bundle_id': bundle_id, 'app_name': app_name}

        # write mapping to output
        try:
            with open(output_path / 'domains_map.json', 'w', encoding='utf-8') as f:
                json.dump(domains_map, f, ensure_ascii=False, indent=2)
            print(f"Wrote domain mapping to: {output_path / 'domains_map.json'}")
        except Exception as e:
            print(f"Warning: Could not write domain mapping file: {e}")
    except Exception as e:
        print(f"Warning: Failed to build domain mapping: {e}")
    
    # Decrypt and export files
    success_count = 0
    error_count = 0
    
    for i, file in enumerate(all_files):
        try:
            # file can be a dict with 'relativePath' key or a string
            relative_path = file.get('relativePath') if isinstance(file, dict) else file
            if not relative_path:
                raise ValueError('missing relativePath')

            dest = output_path / Path(relative_path)
            # ensure parent directory exists
            dest.parent.mkdir(parents=True, exist_ok=True)

            # Use targetFolder + targetName to recreate original path
            backup.getFileDecryptedCopy(relativePath=relative_path, targetName=dest.name, targetFolder=str(dest.parent))
            success_count += 1

            # Print progress every 50 files
            if (i + 1) % 50 == 0 or (i + 1) == total:
                progress_pct = ((i + 1) / total) * 100
                print(f"\rProgress: {i + 1}/{total} ({progress_pct:.1f}%) - Success: {success_count}, Failed: {error_count}")
        except Exception as e:
            error_count += 1
            # Only print error for first few failures to avoid spam
            if error_count <= 5:
                print(f"Warning: Could not export file {relative_path if 'relative_path' in locals() else 'unknown'}: {str(e)[:200]}")
            continue

    # Final summary
    print(f"\nDone.")
    print(f"   Total: {total} items")
    print(f"   Successful: {success_count}")
    print(f"   Failed: {error_count}")
    if error_count > 5:
        print(f"   (Omitted {error_count - 5} additional error messages)")
    print(f"   Location: {output_path}")


except KeyboardInterrupt:
    print("\n\nOperation cancelled by user.")
    sys.exit(1)
except Exception as e:
    print(f"Error: An exception occurred: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)