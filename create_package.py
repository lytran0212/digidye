#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script để tạo gói đóng gói ứng dụng DigiDye
"""

import os
import sys
import subprocess
import shutil
from PIL import Image

def convert_icon_to_ico(input_path, output_path):
    """Chuyển đổi file PNG thành ICO cho Windows"""
    try:
        # Mở file icon
        img = Image.open(input_path)
        
        # Đảm bảo kích thước phù hợp (16x16, 32x32, 48x48, 64x64, 128x128, 256x256)
        sizes = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
        imgs = [img.resize(size, Image.Resampling.LANCZOS) for size in sizes]
        
        # Lưu với định dạng ICO
        imgs[0].save(output_path, format='ICO', sizes=[(img.width, img.height) for img in imgs])
        
        print(f"Đã chuyển đổi icon thành {output_path}")
        return output_path
    except Exception as e:
        print(f"Lỗi khi chuyển đổi icon: {e}")
        return None

def main():
    """
    Hàm chính để tạo gói đóng gói
    """
    # Đường dẫn
    current_dir = os.path.dirname(os.path.abspath(__file__))
    icon_path = os.path.join(current_dir, 'attached_assets', 'icon.png')
    ico_path = os.path.join(current_dir, 'attached_assets', 'icon.ico')
    
    # Chuyển đổi icon
    if os.path.exists(icon_path):
        if not os.path.exists(ico_path):
            convert_icon_to_ico(icon_path, ico_path)
        icon_option = f"--icon={icon_path}"
    else:
        print("Không tìm thấy file icon.png!")
        icon_option = ""
    
    # Tạo thư mục builds nếu chưa tồn tại
    build_dir = os.path.join(current_dir, 'builds')
    if not os.path.exists(build_dir):
        os.makedirs(build_dir)
    
    # Mảng chứa tùy chọn cho PyInstaller
    pyinstaller_options = [
        "pyinstaller",
        "--name=DigiDye",
        "--windowed",  # Không hiển thị cửa sổ console
        "--onedir",    # Tạo một thư mục chứa tất cả các file
        "--clean",     # Xóa bộ nhớ cache cũ
        f"--distpath={build_dir}",  # Thư mục đầu ra
        "--add-data=samples:samples",  # Thêm thư mục samples
        "--add-data=attached_assets:attached_assets",  # Thêm thư mục attached_assets
    ]
    
    # Thêm tùy chọn icon nếu có
    if icon_option:
        pyinstaller_options.append(icon_option)
    
    # Thêm đường dẫn file chính
    pyinstaller_options.append("run_app.py")
    
    # Chạy PyInstaller để tạo gói
    print("Đang tạo gói đóng gói...")
    print("Lệnh:", " ".join(pyinstaller_options))
    
    try:
        result = subprocess.run(
            pyinstaller_options,
            check=True,
            cwd=current_dir,
            capture_output=True,
            text=True
        )
        print("Kết quả:")
        print(result.stdout)
        
        if result.returncode == 0:
            print("\nĐã tạo gói đóng gói thành công!")
            print(f"Đường dẫn: {os.path.join(build_dir, 'DigiDye')}")
        else:
            print("\nCó lỗi khi tạo gói đóng gói:")
            print(result.stderr)
    except subprocess.CalledProcessError as e:
        print(f"Lỗi khi chạy PyInstaller: {e}")
        print("Chi tiết lỗi:")
        print(e.stdout)
        print(e.stderr)
    except Exception as e:
        print(f"Lỗi không xác định: {e}")

if __name__ == "__main__":
    print("=================================================")
    print(" DigiDye Package Creator - Công cụ tạo gói đóng gói")
    print("=================================================")
    main()