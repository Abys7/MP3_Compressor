import sys
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor, as_completed
from pydub import AudioSegment
from pydub.exceptions import CouldntDecodeError
from tqdm import tqdm

def compress_file(src_path: Path, dest_path: Path, bitrate: str):
    """
    Worker function to compress a single mp3 file.
    """
    try:
        # Load audio using pydub (supports mp3, webm, mp4, etc.)
        audio = AudioSegment.from_file(str(src_path))
        # Ensure destination always has the .mp3 extension
        dest_path = dest_path.with_suffix('.mp3')
        # Export with new bitrate
        # pydub acts as an orchestrator for FFmpeg via system calls internally
        audio.export(str(dest_path), format="mp3", bitrate=bitrate)
        return True, src_path.name, ""
    except CouldntDecodeError:
        return False, src_path.name, "Corrupted or unreadable audio file."
    except Exception as e:
        return False, src_path.name, str(e)

def main():
    print("=== High-Performance MP3 Batch Compressor ===")
    
    # 1. Ask for Source and Destination
    source_input = input("Enter Source directory path: ").strip()
    dest_input = input("Enter Destination directory path: ").strip()
    
    if not source_input or not dest_input:
        print("Error: Paths cannot be empty.")
        sys.exit(1)
        
    source_dir = Path(source_input).resolve()
    dest_dir = Path(dest_input).resolve()
    
    if not source_dir.is_dir():
        print(f"Error: Source directory '{source_dir}' does not exist.")
        sys.exit(1)
        
    if not dest_dir.exists():
        try:
            dest_dir.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            print(f"Error: Cannot create destination directory: {e}")
            sys.exit(1)

    if source_dir == dest_dir:
        print("Error: Source and Destination directories must be different to prevent overwrites.")
        sys.exit(1)

    # 2. Bitrate selection
    print("\nSelect target bitrate:")
    print("1) 128k (Standard Quality)")
    print("2) 96k (Good Balance)")
    print("3) 64k (Maximum Space Saving)")
    
    bitrate_choice = input("Enter your choice (1, 2, or 3): ").strip()
    
    bitrate_map = {"1": "128k", "2": "96k", "3": "64k"}
    bitrate = bitrate_map.get(bitrate_choice)
    
    if not bitrate:
        print("Invalid choice. Defaulting to 128k.")
        bitrate = "128k"

    print(f"\nScanning '{source_dir}' for media files...")
    
    # 3. Pre-flight Logic
    supported_exts = {".mp3", ".webm", ".mp4", ".mkv", ".m4a", ".wav"}
    all_files = list(source_dir.rglob("*"))
    media_files = [f for f in all_files if f.suffix.lower() in supported_exts and f.is_file()]
    total_files = len(media_files)
    
    if total_files == 0:
        print("No supported media files (.mp3, .webm, .mp4, .mkv, etc.) found in the source directory.")
        sys.exit(0)
        
    print(f"Found {total_files} media file(s).")
    
    confirm = input(f"Do you want to proceed with the conversion of {total_files} files? (y/n): ").strip().lower()
    if confirm not in ('y', 'yes'):
        print("Operation cancelled.")
        sys.exit(0)
        
    print(f"\nStarting conversion with {bitrate} bitrate...")
    
    # 4. High-Performance Processing
    success_count = 0
    failure_count = 0
    failures = []
    
    # Prepare arguments for the executor
    tasks = []
    for src_path in media_files:
        # Calculate relative path to maintain folder structure
        try:
            rel_path = src_path.relative_to(source_dir)
            dest_path = dest_dir / rel_path
        except ValueError:
            # Fallback if somehow not relative
            dest_path = dest_dir / src_path.name
        
        # Ensure destination subdirectories exist
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        
        tasks.append((src_path, dest_path, bitrate))
        
    with ProcessPoolExecutor() as executor:
        # Submit all tasks
        futures = {executor.submit(compress_file, src, dst, br): src for src, dst, br in tasks}
        
        # Use tqdm for unified progress tracking (percentage, file count, and ETA)
        with tqdm(total=total_files, desc="Compressing", unit="file") as pbar:
            for future in as_completed(futures):
                success, filename, error_msg = future.result()
                if success:
                    success_count += 1
                else:
                    failure_count += 1
                    failures.append((filename, error_msg))
                    
                pbar.update(1)
                
    print("\n=== Conversion Complete ===")
    print(f"Successfully compressed: {success_count} file(s)")
    if failure_count > 0:
        print(f"Failed to process: {failure_count} file(s) (Skipped)")
        print("\nWarnings:")
        for fname, err in failures:
            print(f"- {fname}: {err}")

if __name__ == "__main__":
    main()
