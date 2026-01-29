#!/usr/bin/env python3
"""
360° Panoramic Image Optimization Script
Converts images to WebP format, strips EXIF metadata, and pushes to GitHub
"""

import os
import sys
import subprocess
from pathlib import Path
from datetime import datetime
from PIL import Image
import argparse


class ImageOptimizer:
    """Handles batch image optimization and Git automation"""
    
    def __init__(self, repo_path, quality=80, replace=True, branch='main'):
        self.repo_path = Path(repo_path)
        self.quality = quality
        self.replace = replace
        self.branch = branch
        self.stats = {
            'processed': 0,
            'skipped': 0,
            'errors': 0,
            'original_size': 0,
            'optimized_size': 0
        }
        
    def strip_exif_and_convert(self, input_path, output_path):
        """
        Convert image to WebP format and strip all EXIF metadata
        
        Args:
            input_path: Path to source image
            output_path: Path to save optimized WebP image
            
        Returns:
            tuple: (success: bool, original_size: int, new_size: int)
        """
        try:
            # Open image
            with Image.open(input_path) as img:
                # Get original file size
                original_size = input_path.stat().st_size
                
                # Convert to RGB if necessary (WebP doesn't support all modes)
                if img.mode in ('RGBA', 'LA', 'P'):
                    # For images with transparency, preserve it
                    if img.mode == 'P':
                        img = img.convert('RGBA')
                elif img.mode not in ('RGB', 'RGBA'):
                    img = img.convert('RGB')
                
                # Save as WebP without any metadata (strips EXIF automatically)
                img.save(
                    output_path,
                    'WEBP',
                    quality=self.quality,
                    method=6,  # Slowest but best compression
                    exif=b'',  # Explicitly remove EXIF data
                )
                
                # Get new file size
                new_size = output_path.stat().st_size
                
                return True, original_size, new_size
                
        except Exception as e:
            print(f"❌ Error processing {input_path.name}: {str(e)}")
            return False, 0, 0
    
    def process_directory(self, source_dir, output_dir=None):
        """
        Recursively process all images in a directory
        
        Args:
            source_dir: Directory containing source images
            output_dir: Optional output directory (if replace=False)
        """
        source_path = Path(source_dir)
        
        if not source_path.exists():
            print(f"❌ Source directory not found: {source_dir}")
            return
        
        # Supported input formats
        image_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif'}
        
        # Find all images recursively
        image_files = []
        for ext in image_extensions:
            image_files.extend(source_path.rglob(f'*{ext}'))
            image_files.extend(source_path.rglob(f'*{ext.upper()}'))
        
        total_files = len(image_files)
        print(f"\n📁 Found {total_files} images to process in {source_dir}")
        print("=" * 60)
        
        for idx, input_path in enumerate(image_files, 1):
            # Skip if already WebP
            if input_path.suffix.lower() == '.webp':
                print(f"⏭️  [{idx}/{total_files}] Skipping (already WebP): {input_path.name}")
                self.stats['skipped'] += 1
                continue
            
            # Determine output path
            if self.replace or output_dir is None:
                output_path = input_path.with_suffix('.webp')
            else:
                # Maintain directory structure in output folder
                rel_path = input_path.relative_to(source_path)
                output_path = Path(output_dir) / rel_path.with_suffix('.webp')
                output_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Process image
            print(f"🔄 [{idx}/{total_files}] Processing: {input_path.name}")
            success, orig_size, new_size = self.strip_exif_and_convert(input_path, output_path)
            
            if success:
                self.stats['processed'] += 1
                self.stats['original_size'] += orig_size
                self.stats['optimized_size'] += new_size
                
                reduction = ((orig_size - new_size) / orig_size * 100) if orig_size > 0 else 0
                print(f"   ✅ Saved: {orig_size/1024:.1f}KB → {new_size/1024:.1f}KB ({reduction:.1f}% reduction)")
                
                # Delete original if replacing
                if self.replace and output_path != input_path:
                    try:
                        input_path.unlink()
                        print(f"   🗑️  Deleted original: {input_path.name}")
                    except Exception as e:
                        print(f"   ⚠️  Could not delete original: {str(e)}")
            else:
                self.stats['errors'] += 1
    
    def print_summary(self):
        """Print processing summary statistics"""
        print("\n" + "=" * 60)
        print("📊 PROCESSING SUMMARY")
        print("=" * 60)
        print(f"✅ Successfully processed: {self.stats['processed']}")
        print(f"⏭️  Skipped (already WebP): {self.stats['skipped']}")
        print(f"❌ Errors: {self.stats['errors']}")
        
        if self.stats['original_size'] > 0:
            total_reduction = self.stats['original_size'] - self.stats['optimized_size']
            reduction_pct = (total_reduction / self.stats['original_size']) * 100
            
            print(f"\n💾 Storage Savings:")
            print(f"   Original size:  {self.stats['original_size']/1024/1024:.2f} MB")
            print(f"   Optimized size: {self.stats['optimized_size']/1024/1024:.2f} MB")
            print(f"   Saved:          {total_reduction/1024/1024:.2f} MB ({reduction_pct:.1f}% reduction)")
        print("=" * 60)
    
    def git_push_changes(self, commit_message=None):
        """
        Stage, commit, and push changes to GitHub
        
        Args:
            commit_message: Optional custom commit message
        """
        try:
            os.chdir(self.repo_path)
            
            # Check if git repo exists
            result = subprocess.run(['git', 'status'], capture_output=True, text=True)
            if result.returncode != 0:
                print("❌ Not a git repository or git not installed")
                return False
            
            print("\n🔧 Git Automation")
            print("=" * 60)
            
            # Stage all changes
            print("📝 Staging changes...")
            subprocess.run(['git', 'add', '.'], check=True)
            
            # Create commit message
            if commit_message is None:
                timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                commit_message = f"Optimize images to WebP format - {timestamp}"
            
            # Commit changes
            print(f"💬 Committing: {commit_message}")
            result = subprocess.run(
                ['git', 'commit', '-m', commit_message],
                capture_output=True,
                text=True
            )
            
            if result.returncode != 0:
                if 'nothing to commit' in result.stdout:
                    print("ℹ️  No changes to commit")
                    return True
                else:
                    print(f"❌ Commit failed: {result.stderr}")
                    return False
            
            # Push to remote
            print(f"🚀 Pushing to remote ({self.branch})...")
            result = subprocess.run(
                ['git', 'push', 'origin', self.branch],
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                print("✅ Successfully pushed to GitHub!")
                return True
            else:
                print(f"❌ Push failed: {result.stderr}")
                print("💡 You may need to push manually or check your credentials")
                return False
                
        except subprocess.CalledProcessError as e:
            print(f"❌ Git command failed: {str(e)}")
            return False
        except Exception as e:
            print(f"❌ Unexpected error: {str(e)}")
            return False


def main():
    """Main execution function"""
    parser = argparse.ArgumentParser(
        description='Optimize 360° panoramic images and push to GitHub',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Process images and push to GitHub
  python optimize_images.py
  
  # Dry run without Git push
  python optimize_images.py --no-push
  
  # Custom quality setting
  python optimize_images.py --quality 85
  
  # Process to output directory (keep originals)
  python optimize_images.py --output ./optimized --no-replace
        """
    )
    
    parser.add_argument(
        '--repo-path',
        default='.',
        help='Path to Git repository (default: current directory)'
    )
    parser.add_argument(
        '--quality',
        type=int,
        default=80,
        help='WebP quality setting 0-100 (default: 80)'
    )
    parser.add_argument(
        '--branch',
        default='main',
        help='Git branch to push to (default: main)'
    )
    parser.add_argument(
        '--no-replace',
        action='store_true',
        help='Keep original files (requires --output)'
    )
    parser.add_argument(
        '--output',
        help='Output directory for optimized images'
    )
    parser.add_argument(
        '--no-push',
        action='store_true',
        help='Skip Git push (only optimize images)'
    )
    parser.add_argument(
        '--commit-message',
        help='Custom Git commit message'
    )
    
    args = parser.parse_args()
    
    # Validate arguments
    if args.no_replace and not args.output:
        print("❌ Error: --no-replace requires --output to be specified")
        sys.exit(1)
    
    # Initialize optimizer
    optimizer = ImageOptimizer(
        repo_path=args.repo_path,
        quality=args.quality,
        replace=not args.no_replace,
        branch=args.branch
    )
    
    print("🎨 360° Panoramic Image Optimizer")
    print("=" * 60)
    print(f"📂 Repository: {Path(args.repo_path).absolute()}")
    print(f"🎯 Quality: {args.quality}")
    print(f"🔄 Replace originals: {not args.no_replace}")
    print(f"🌿 Branch: {args.branch}")
    
    # Process directories
    base_path = Path(args.repo_path) / 'CCE MAP'
    
    if not base_path.exists():
        print(f"\n❌ Error: 'CCE MAP' directory not found in {args.repo_path}")
        sys.exit(1)
    
    # Process Buildings
    buildings_path = base_path / 'Buildings'
    if buildings_path.exists():
        optimizer.process_directory(buildings_path, args.output)
    
    # Process Outsides
    outsides_path = base_path / 'Outsides'
    if outsides_path.exists():
        optimizer.process_directory(outsides_path, args.output)
    
    # Print summary
    optimizer.print_summary()
    
    # Git automation
    if not args.no_push and optimizer.stats['processed'] > 0:
        optimizer.git_push_changes(args.commit_message)
    elif args.no_push:
        print("\n⏭️  Skipping Git push (--no-push flag set)")
    else:
        print("\nℹ️  No images processed, skipping Git push")
    
    print("\n✨ Done!")


if __name__ == '__main__':
    main()
