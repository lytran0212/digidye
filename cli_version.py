#!/usr/bin/env python3
"""
DigiDye CLI Version

Phiên bản dòng lệnh của ứng dụng DigiDye với tất cả các tính năng xử lý:
- Pixelation với kích thước pixel tùy chỉnh
- Trích xuất bảng màu thông minh
- Hỗ trợ nhiều phong cách pixel art
- Tùy chọn tâm trạng cho bảng màu

Sử dụng: python cli_version.py input_image output_image pixel_size
         [--style STYLE] [--mood MOOD] [--max_colors MAX_COLORS] [--test]

Ví dụ: python cli_version.py samples/flower.jpg samples/flower_pixelated.png 15 --style retro
"""

import os
import sys
import time
import json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from sklearn.cluster import KMeans
from sklearn.neighbors import KDTree
import argparse
import colorsys


class PixelArtLogicCLI:
    """Core logic for the Pixel Art Generator (CLI version)"""
    
    def __init__(self):
        """Initialize pixel art processor"""
        self.original_image = None
        self.pixel_size = 10
        self.pixel_image = None
        self.max_colors = 16
        self.palette = []
        self.pixel_data = []
        self.quantized_indices = []  # Mảng lưu trữ các chỉ số màu của các pixel
        self.grayscale_mode = False
        self.show_numbers = True  # Mặc định hiển thị số
        
    def rgb_to_gray(self, color):
        """Convert RGB color to grayscale"""
        r, g, b = color
        gray = int(0.299 * r + 0.587 * g + 0.114 * b)
        return (gray, gray, gray)

    def toggle_grayscale(self):
        """Toggle between grayscale and color mode"""
        self.grayscale_mode = not self.grayscale_mode
        
        # Cập nhật bảng màu nếu đang ở chế độ grayscale
        if self.grayscale_mode:
            self.palette = [self.rgb_to_gray(color) for color in self.palette]
        else:
            # Nếu chuyển về chế độ màu, cần reload từ hình ảnh gốc
            if self.original_image:
                self.generate_palette()
                
        return self.grayscale_mode
    
    def resize_image(self, image, max_size=200):
        """Resize image to max dimensions while maintaining aspect ratio"""
        width, height = image.size
        ratio = min(max_size / width, max_size / height)
        new_width = int(width * ratio)
        new_height = int(height * ratio)
        return image.resize((new_width, new_height), Image.LANCZOS)
    
    def pixelate_image(self, image, style="normal"):
        """Pixelate the image, creates the pixel art effect with specified style"""
        width, height = image.size
        
        # Giảm kích thước và sau đó tăng kích thước lên để tạo hiệu ứng pixelate
        small_width = max(1, width // self.pixel_size)
        small_height = max(1, height // self.pixel_size)
        
        # Áp dụng phong cách khác nhau
        if style == "retro":
            # Tăng độ tương phản và giảm độ mềm
            small_image = image.resize((small_width, small_height), Image.NEAREST)
            small_image = small_image.convert('P', palette=Image.ADAPTIVE, colors=16).convert('RGB')
        elif style == "smooth":
            # Làm mịn, giữ lại chi tiết nhỏ hơn
            small_image = image.resize((small_width, small_height), Image.LANCZOS)
        elif style == "sketch":
            # Tăng cường đường viền bằng cách phát hiện cạnh
            from scipy import ndimage
            img_array = np.array(image.convert('L'))
            edges = ndimage.sobel(img_array)
            edge_image = Image.fromarray(edges.astype('uint8'))
            
            # Kết hợp cạnh với ảnh gốc
            img_array = np.array(image)
            edge_array = np.array(edge_image.resize(image.size).convert('RGB'))
            combined = img_array * 0.7 + edge_array * 0.3
            combined_image = Image.fromarray(combined.astype('uint8'))
            
            small_image = combined_image.resize((small_width, small_height), Image.NEAREST)
        else:  # normal
            # Pixelate bình thường
            small_image = image.resize((small_width, small_height), Image.LANCZOS)
        
        # Tăng kích thước lên với phương pháp NEAREST để giữ các khối màu
        result = small_image.resize((width, height), Image.NEAREST)
        
        # Lưu pixel data cùng kích thước với ảnh đã pixelate
        self.pixel_image = result
        return result
    
    def apply_mood_filter(self, image, mood):
        """Áp dụng bộ lọc tâm trạng lên ảnh"""
        if not mood or mood == "neutral":
            return image
        
        # Chuyển đổi sang mảng numpy để dễ xử lý
        img_array = np.array(image).astype(float) / 255
        
        # Tạo hàm chuyển đổi HSV để điều chỉnh màu sắc
        def apply_hsv_shift(rgb, h_shift=0, s_scale=1, v_scale=1):
            r, g, b = rgb
            h, s, v = colorsys.rgb_to_hsv(r, g, b)
            
            h = (h + h_shift) % 1.0
            s = max(0, min(1, s * s_scale))
            v = max(0, min(1, v * v_scale))
            
            return colorsys.hsv_to_rgb(h, s, v)
        
        # Định nghĩa các bộ lọc tâm trạng
        mood_filters = {
            "warm": lambda rgb: apply_hsv_shift(rgb, h_shift=0.05, s_scale=1.2, v_scale=1.1),
            "cool": lambda rgb: apply_hsv_shift(rgb, h_shift=-0.05, s_scale=1.1, v_scale=0.95),
            "vibrant": lambda rgb: apply_hsv_shift(rgb, h_shift=0, s_scale=1.5, v_scale=1.2),
            "pastel": lambda rgb: apply_hsv_shift(rgb, h_shift=0, s_scale=0.7, v_scale=1.1),
            "dark": lambda rgb: apply_hsv_shift(rgb, h_shift=0, s_scale=1.2, v_scale=0.8),
            "nostalgic": lambda rgb: apply_hsv_shift(rgb, h_shift=0.02, s_scale=0.8, v_scale=0.9)
        }
        
        if mood not in mood_filters:
            return image
        
        # Áp dụng bộ lọc lên từng pixel
        height, width, _ = img_array.shape
        for y in range(height):
            for x in range(width):
                img_array[y, x] = mood_filters[mood](img_array[y, x])
        
        # Chuyển đổi lại thành hình ảnh
        result_array = (img_array * 255).astype('uint8')
        return Image.fromarray(result_array)
    
    def extract_palette(self, image, num_colors=16, mood=None):
        """Extract color palette using KMeans clustering or use mood-based palette"""
        # Áp dụng bộ lọc tâm trạng nếu được chỉ định
        if mood and mood != "neutral":
            image = self.apply_mood_filter(image, mood)
            
        # Đảm bảo số lượng màu hợp lệ
        num_colors = max(2, min(num_colors, 64))
        
        # Chuyển đổi hình ảnh thành mảng numpy
        img_array = np.array(image)
        pixels = img_array.reshape(-1, 3)
        
        # Sử dụng KMeans để phân cụm màu sắc
        kmeans = KMeans(n_clusters=num_colors, random_state=42, n_init=10)
        kmeans.fit(pixels)
        
        # Lấy các màu trung tâm cụm
        self.palette = kmeans.cluster_centers_.astype(int)
        
        # Lưu các chỉ số màu cho từng pixel
        self.quantized_indices = kmeans.predict(pixels)
        
        # Nếu đang ở chế độ grayscale, chuyển đổi bảng màu
        if self.grayscale_mode:
            self.palette = [self.rgb_to_gray(color) for color in self.palette]
            
        return self.palette
    
    def quantize_image(self, image):
        """Tối ưu chuyển đổi hình ảnh bằng KDTree - nhanh hơn 50 lần"""
        # Chuyển đổi hình ảnh thành mảng các pixel
        img_array = np.array(image)
        original_shape = img_array.shape
        pixels = img_array.reshape(-1, 3)
        
        # Sử dụng KDTree để tìm màu gần nhất cho từng pixel
        if len(self.palette) > 0:
            tree = KDTree(self.palette)
            _, indices = tree.query(pixels)
            
            # Ánh xạ các chỉ số này thành các màu từ bảng màu
            quantized_pixels = self.palette[indices]
            
            # Tạo lại hình ảnh với kích thước ban đầu
            quantized_img_array = quantized_pixels.reshape(original_shape)
            quantized_image = Image.fromarray(quantized_img_array.astype('uint8'))
            
            # Lưu các chỉ số màu này để sử dụng sau
            self.quantized_indices = indices
            
            return quantized_image
        
        return image
    
    def load_image(self, filepath, pixel_size=10, num_colors=16, style="normal", mood=None):
        """Load and process image"""
        try:
            self.original_image = Image.open(filepath).convert('RGB')
            self.pixel_size = pixel_size
            self.max_colors = num_colors
            
            # Xử lý hình ảnh
            resized_image = self.resize_image(self.original_image)
            pixelated_image = self.pixelate_image(resized_image, style)
            
            # Trích xuất bảng màu
            self.extract_palette(pixelated_image, num_colors, mood)
            
            # Quantize hình ảnh với bảng màu đã trích xuất
            quantized_image = self.quantize_image(pixelated_image)
            
            return quantized_image
            
        except Exception as e:
            print(f"Error loading image: {e}")
            return None
    
    def create_palette_image(self, tile_size=30, tiles_per_row=8):
        """Tạo hình ảnh hiển thị bảng màu"""
        num_colors = len(self.palette)
        if num_colors == 0:
            return None
            
        rows = (num_colors + tiles_per_row - 1) // tiles_per_row
        
        palette_width = tiles_per_row * tile_size
        palette_height = rows * tile_size
        
        palette_image = Image.new('RGB', (palette_width, palette_height), color='white')
        draw = ImageDraw.Draw(palette_image)
        
        # Cố gắng tải font cho số, sử dụng font mặc định nếu không có
        try:
            font = ImageFont.load_default()
        except:
            font = None
        
        for i, color in enumerate(self.palette):
            row = i // tiles_per_row
            col = i % tiles_per_row
            
            # Vẽ ô màu
            x0 = col * tile_size
            y0 = row * tile_size
            x1 = x0 + tile_size - 1
            y1 = y0 + tile_size - 1
            
            draw.rectangle([x0, y0, x1, y1], fill=tuple(color), outline='black')
            
            # Hiển thị số nếu được yêu cầu
            if self.show_numbers and font:
                # Tính độ sáng của màu để quyết định màu văn bản
                brightness = sum(color) / 3
                text_color = 'black' if brightness > 128 else 'white'
                
                # Vẽ số màu
                draw.text((x0 + 5, y0 + 5), str(i + 1), fill=text_color, font=font)
        
        return palette_image
    
    def save_image(self, filepath, style=None):
        """Save current pixelated image to file with optional style"""
        if not self.pixel_image:
            print("No image to save. Process an image first.")
            return False
            
        try:
            # Áp dụng phong cách xuất nếu được chỉ định
            output_image = self.pixel_image
            
            if style == "grid":
                # Thêm đường lưới
                width, height = output_image.size
                grid_image = output_image.copy()
                draw = ImageDraw.Draw(grid_image)
                
                # Vẽ các đường lưới
                for x in range(0, width, self.pixel_size):
                    draw.line([(x, 0), (x, height-1)], fill='black', width=1)
                for y in range(0, height, self.pixel_size):
                    draw.line([(0, y), (width-1, y)], fill='black', width=1)
                
                output_image = grid_image
                
            elif style == "painted":
                # Hiệu ứng tranh sơn
                from PIL import ImageFilter
                texture = Image.new('RGB', output_image.size, color='white')
                texture = texture.filter(ImageFilter.NOISE)
                
                # Kết hợp với ảnh gốc
                output_image = Image.blend(output_image, texture, 0.1)
                
            elif style == "numbered":
                # Hiển thị số trên mỗi pixel
                width, height = output_image.size
                numbered_image = output_image.copy()
                draw = ImageDraw.Draw(numbered_image)
                
                try:
                    font = ImageFont.load_default()
                except:
                    font = None
                
                if font:
                    for y in range(0, height, self.pixel_size):
                        for x in range(0, width, self.pixel_size):
                            pixel_x = x // self.pixel_size
                            pixel_y = y // self.pixel_size
                            
                            # Lấy màu của pixel
                            img_x = min(x, width-1)
                            img_y = min(y, height-1)
                            pixel = output_image.getpixel((img_x, img_y))
                            
                            # Tìm chỉ số trong bảng màu
                            idx = self.find_closest_color_index(pixel)
                            
                            # Tính độ sáng để quyết định màu văn bản
                            brightness = sum(pixel) / 3
                            text_color = 'black' if brightness > 128 else 'white'
                            
                            # Vẽ số
                            draw.text((x + 2, y + 2), str(idx + 1), fill=text_color, font=font)
                
                output_image = numbered_image
            
            # Lưu hình ảnh
            output_image.save(filepath)
            
            # Tạo và lưu bảng màu
            palette_image = self.create_palette_image()
            if palette_image:
                palette_file = os.path.splitext(filepath)[0] + "_palette.png"
                palette_image.save(palette_file)
                print(f"Color palette saved to: {palette_file}")
            
            return True
            
        except Exception as e:
            print(f"Error saving image: {e}")
            return False
    
    def get_available_styles(self):
        """Return list of available pixel art styles"""
        return ["normal", "retro", "smooth", "sketch"]
    
    def get_available_export_styles(self):
        """Return list of available export styles"""
        return ["normal", "grid", "painted", "numbered"]
    
    def get_available_moods(self):
        """Return list of available moods for palette generation"""
        return ["neutral", "warm", "cool", "vibrant", "pastel", "dark", "nostalgic"]
    
    def find_closest_color_index(self, rgb_color):
        """Find closest color index in palette to the given RGB color"""
        if len(self.palette) == 0:
            return 0
            
        # Chuyển đổi thành mảng numpy để dễ tính toán
        color_array = np.array(rgb_color).reshape(1, 3)
        palette_array = np.array(self.palette)
        
        # Tính khoảng cách
        distances = np.sum((palette_array - color_array) ** 2, axis=1)
        
        # Trả về chỉ số của màu gần nhất
        return np.argmin(distances)
        
    def generate_test_image(self):
        """Tạo ảnh kiểm tra khi không có ảnh đầu vào"""
        width, height = 200, 200
        
        # Tạo ảnh gradient
        img = Image.new('RGB', (width, height), color='white')
        draw = ImageDraw.Draw(img)
        
        # Vẽ một số hình để kiểm tra
        draw.rectangle([10, 10, 100, 100], fill='red', outline='black')
        draw.ellipse([120, 40, 180, 100], fill='blue', outline='black')
        draw.polygon([(50, 120), (100, 180), (20, 180)], fill='green', outline='black')
        draw.line([(110, 120), (180, 180)], fill='purple', width=5)
        
        self.original_image = img
        self.pixel_size = 10
        self.max_colors = 8
        
        # Xử lý ảnh kiểm tra
        pixelated_image = self.pixelate_image(img)
        self.extract_palette(pixelated_image, self.max_colors)
        quantized_image = self.quantize_image(pixelated_image)
        
        return quantized_image


def print_summary(processor, output_file, execution_time, test_mode=False):
    """In tóm tắt xử lý"""
    print("\n" + "="*60)
    print(f"{'DigiDye CLI - PROCESSING SUMMARY':^60}")
    print("="*60)
    
    if test_mode:
        print("TEST MODE: Generated test image used")
    
    print(f"Output image saved to: {output_file}")
    print(f"Palette size: {len(processor.palette)} colors")
    print(f"Pixel size: {processor.pixel_size}")
    print(f"Processing time: {execution_time:.2f} seconds")
    
    print("\nExported color palette:")
    for i, color in enumerate(processor.palette):
        print(f"  Color {i+1}: RGB{tuple(color)}")
    
    print("="*60)
    print(f"{'Thank you for using DigiDye!':^60}")
    print("="*60)


def main():
    """Chức năng chính"""
    parser = argparse.ArgumentParser(description='DigiDye CLI - Pixel Art Generator')
    parser.add_argument('input_file', nargs='?', help='Input image file (optional in test mode)')
    parser.add_argument('output_file', nargs='?', help='Output image file (optional in test mode)')
    parser.add_argument('pixel_size', nargs='?', type=int, help='Pixel size (1-50) (optional in test mode)')
    parser.add_argument('--style', choices=['normal', 'retro', 'smooth', 'sketch'], 
                        default='normal', help='Pixel art style')
    parser.add_argument('--export_style', choices=['normal', 'grid', 'painted', 'numbered'], 
                        default='normal', help='Export style')
    parser.add_argument('--mood', choices=['neutral', 'warm', 'cool', 'vibrant', 'pastel', 'dark', 'nostalgic'], 
                        default='neutral', help='Color mood')
    parser.add_argument('--max_colors', type=int, default=16, 
                        help='Maximum colors in palette (2-64)')
    parser.add_argument('--test', action='store_true', 
                        help='Run in test mode with generated image')
    
    args = parser.parse_args()
    
    # Kiểm tra chế độ test
    test_mode = args.test
    
    # Trong chế độ test, không cần đối số vị trí
    if test_mode:
        input_file = None
        output_file = 'test_output.png'
        pixel_size = 10
    else:
        # Kiểm tra đối số bắt buộc
        if not args.input_file or not args.output_file or not args.pixel_size:
            parser.print_help()
            return 1
            
        input_file = args.input_file
        output_file = args.output_file
        pixel_size = args.pixel_size
        
        # Kiểm tra file đầu vào
        if not test_mode and not os.path.exists(input_file):
            print(f"Error: Input file '{input_file}' not found")
            return 1
    
    # Tạo processor
    processor = PixelArtLogicCLI()
    
    # Bắt đầu đo thời gian
    start_time = time.time()
    
    # Xử lý ảnh
    if test_mode:
        print("Running in test mode with generated image...")
        result_image = processor.generate_test_image()
    else:
        print(f"Processing image '{input_file}'...")
        result_image = processor.load_image(
            input_file, 
            pixel_size=pixel_size,
            num_colors=args.max_colors,
            style=args.style,
            mood=args.mood
        )
    
    if not result_image:
        print("Error: Failed to process image")
        return 1
    
    # Lưu ảnh kết quả
    print(f"Saving output to '{output_file}'...")
    processor.save_image(output_file, style=args.export_style)
    
    # Tính thời gian thực hiện
    execution_time = time.time() - start_time
    
    # In tóm tắt
    print_summary(processor, output_file, execution_time, test_mode)
    
    return 0


if __name__ == "__main__":
    sys.exit(main())