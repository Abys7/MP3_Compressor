# MP3 Batch Compressor

A high-performance Python-based Command Line Interface (CLI) tool designed to batch compress large libraries of `.mp3` files using multi-processing.

## Project Overview

This tool allows you to significantly reduce the size of your `.mp3` library. It acts as an orchestrator for FFmpeg using `pydub` and multi-processing, executing conversions in parallel for maximum speed. The source files are never modified or deleted, and the original directory structure is replicated in the destination folder. Corrupted files are safely skipped, and an intuitive progress bar ensures you know exactly how long the task will take.

## Prerequisites

Before running this script, ensure you have the following installed on your system:

1. **Python 3.13**: Download from [python.org](https://www.python.org/downloads/) and ensure `python` is added to your system PATH.
2. **FFmpeg**: This tool requires FFmpeg to process audio files.
   - **Windows**: Download a pre-compiled binary from [gyan.dev](https://www.gyan.dev/ffmpeg/builds/) or [BtbN](https://github.com/BtbN/FFmpeg-Builds/releases). Extract it, and add the `bin` folder path to your system's Environment Variables `PATH`.
   - **Linux**: Install via your package manager, e.g., `sudo apt install ffmpeg` or `sudo dnf install ffmpeg`.
   - Verify FFmpeg is working by running `ffmpeg -version` in your terminal.

## Installation

1. Open a terminal or command prompt.
2. Navigate to the project directory where `compressor.py` and `requirements.txt` are located.
3. Install the required Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage Guide

1. Run the compressor script from your terminal:
   ```bash
   python compressor.py
   ```

2. **Source and Destination**:
   - The script will ask for the **Source directory path** containing your `.mp3` files.
   - It will then ask for the **Destination directory path**. It is strictly recommended to use an empty or dedicated folder. *Source and destination directories must be different to prevent accidental overwrites.*

3. **Bitrate Selection**:
   Select one of the following bitrate options based on your needs:
   - `1) 128k`: **Standard** - Good audio quality with decent compression.
   - `2) 96k`: **Good Balance** - Lower quality but saves more space.
   - `3) 64k`: **Maximum Space Saving** - Noticeable drop in audio quality, use only when space is the absolute priority.

4. **Pre-flight Check**:
   The script scans for all `.mp3` files in the source directory and asks for confirmation (e.g., `Do you want to proceed with the conversion of X files? (y/n)`). Enter `y` to start.

5. **Conversion**:
   Watch the progress bar update with the ETA and percentage completion. If any corrupted files are encountered, they are safely skipped and reported at the end.

## Technical Note

This tool leverages Python's `ProcessPoolExecutor` from the `concurrent.futures` module. Unlike sequential loops that only utilize one CPU core, this script launches multiple parallel processes mapping to your processor's available cores. This significantly speeds up the transcoding process, making it ideal for large media libraries.
