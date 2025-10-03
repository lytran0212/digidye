#!/usr/bin/env python3
"""
Simple Pixelate - DigiDye

Tool đơn giản để chuyển đổi hình ảnh thành pixel art và trích xuất bảng màu.
Không phụ thuộc vào các module GUI, phù hợp cho môi trường headless.

Sử dụng: python simple_pixelate.py input_image output_image pixel_size

Ví dụ: python simple_pixelate.py samples/flower.jpg samples/flower_pixelated.png 15
"""

import os
import sys
import numpy as np
from PIL import Image
from sklearn.cluster import KMeans
import argparse


def resize_image(image, max_size=200):
    """Thay đổi kích thước hình ảnh, giữ nguyên tỷ lệ"""
    width, height = image.size
    ratio = min(max_size / width, max_size / height)
    new_width = int(width * ratio)
    new_height = int(height * ratio)
    return image.resize((new_width, new_height), Image.LANCZOS)


def pixelate_image(image, pixel_size=10):
    """Tạo hiệu ứng pixel art"""
    width, height = image.size
    
    # Giảm kích thước và sau đó tăng kích thước lên để tạo hiệu ứng pixelate
    small_image = image.resize(
        (width // pixel_size, height // pixel_size),
        Image.LANCZOS
    )
    
    # Tăng kích thước lên với phương pháp NEAREST để giữ các khối màu
    result = small_image.resize(
        (width, height),
        Image.NEAREST
    )
    
    return result


def extract_palette(image, num_colors=16):
    """Trích xuất bảng màu từ hình ảnh bằng KMeans clustering"""
    # Chuyển đổi hình ảnh thành mảng numpy
    img_array = np.array(image)
    img_array = img_array.reshape((-1, 3))
    
    # Sử dụng KMeans để phân cụm màu sắc
    kmeans = KMeans(n_clusters=num_colors, random_state=42, n_init=10)
    kmeans.fit(img_array)
    
    # Lấy các màu trung tâm cụm
    colors = kmeans.cluster_centers_.astype(int)
    
    return colors


def create_palette_image(colors, tile_size=30, tiles_per_row=8):
    """Tạo hình ảnh hiển thị bảng màu"""
    num_colors = len(colors)
    rows = (num_colors + tiles_per_row - 1) // tiles_per_row
    
    palette_width = tiles_per_row * tile_size
    palette_height = rows * tile_size
    
    palette_image = Image.new('RGB', (palette_width, palette_height), color='white')
    pixels = palette_image.load()
    
    for i, color in enumerate(colors):
        row = i // tiles_per_row
        col = i % tiles_per_row
        
        # Vẽ ô màu
        for x in range(col * tile_size, (col + 1) * tile_size):
            for y in range(row * tile_size, (row + 1) * tile_size):
                if x < palette_width and y < palette_height:
                    pixels[x, y] = tuple(color)
    
    return palette_image


def main():
    """Chức năng chính"""
    parser = argparse.ArgumentParser(description='Simple Pixel Art Generator')
    parser.add_argument('input_file', help='Input image file')
    parser.add_argument('output_file', help='Output image file')
    parser.add_argument('pixel_size', type=int, help='Pixel size (1-50)')
    parser.add_argument('--max_colors', type=int, default=16, help='Maximum colors in palette (default: 16)')
    parser.add_argument('--max_size', type=int, default=200, help='Maximum image dimension (default: 200)')
    
    args = parser.parse_args()
    
    # Kiểm tra file đầu vào
    if not os.path.exists(args.input_file):
        print(f"Error: Input file '{args.input_file}' not found")
        return 1
    
    # Đọc hình ảnh
    try:
        original_image = Image.open(args.input_file).convert('RGB')
    except Exception as e:
        print(f"Error opening image: {e}")
        return 1
    
    # Xử lý hình ảnh
    resized_image = resize_image(original_image, args.max_size)
    pixelated_image = pixelate_image(resized_image, args.pixel_size)
    
    # Trích xuất bảng màu
    palette = extract_palette(pixelated_image, args.max_colors)
    palette_image = create_palette_image(palette)
    
    # Lưu các kết quả
    try:
        pixelated_image.save(args.output_file)
        
        # Tạo tên file cho bảng màu
        palette_file = os.path.splitext(args.output_file)[0] + "_palette.png"
        palette_image.save(palette_file)
        
        print(f"Success! Pixelated image saved to: {args.output_file}")
        print(f"Color palette saved to: {palette_file}")
        print(f"Extracted {len(palette)} colors:")
        
        for i, color in enumerate(palette):
            print(f"  Color {i+1}: RGB{tuple(color)}")
            
    except Exception as e:
        print(f"Error saving results: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())