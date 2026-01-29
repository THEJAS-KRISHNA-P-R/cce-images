# 360° Panoramic Image Optimizer

A robust Python script to optimize panoramic images for Flutter navigation apps by converting to WebP format, stripping EXIF metadata, and automating GitHub pushes.

## Features

- ✅ **WebP Conversion**: Convert JPG/PNG to WebP with quality=80
- ✅ **EXIF Stripping**: Remove all metadata (GPS, camera info) for privacy
- ✅ **Batch Processing**: Recursively process entire directories
- ✅ **Git Automation**: Auto-commit and push to GitHub
- ✅ **Progress Reporting**: Real-time console output with statistics
- ✅ **Error Handling**: Graceful handling of corrupted files

## Quick Start

### Installation

```bash
pip install -r requirements.txt
```

### Basic Usage

```bash
# Optimize images and push to GitHub
python optimize_images.py

# Test without pushing
python optimize_images.py --no-push

# Custom quality setting
python optimize_images.py --quality 85
```

## Results

**Test Run Statistics:**
- **Processed**: 147 images
- **Original Size**: 334.21 MB
- **Optimized Size**: 114.08 MB
- **Savings**: 220.12 MB (65.9% reduction)

## Command-Line Options

| Option | Description | Default |
|--------|-------------|---------|
| `--quality` | WebP quality (0-100) | 80 |
| `--branch` | Git branch to push to | main |
| `--no-push` | Skip Git push | False |
| `--no-replace` | Keep original files | False |
| `--output` | Output directory | (replaces originals) |
| `--commit-message` | Custom commit message | Auto-generated |

## Usage Examples

```bash
# Production run
python optimize_images.py

# Test run
python optimize_images.py --no-push

# Higher quality
python optimize_images.py --quality 90

# Different branch
python optimize_images.py --branch develop

# Keep originals
python optimize_images.py --output ./optimized --no-replace

# Custom commit
python optimize_images.py --commit-message "Optimize images for v2.0"
```

## Requirements

- Python 3.7+
- Pillow >= 10.0.0
- Git (for automation)

## License

MIT
