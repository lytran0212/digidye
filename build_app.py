#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Công cụ đóng gói ứng dụng DigiDye
Script này sẽ sử dụng PyInstaller để tạo gói đóng gói ứng dụng với icon và tất cả các tài nguyên cần thiết
"""

import os
import sys
import subprocess
import shutil
from PIL import Image

def convert_png_to_ico(png_path, ico_path):
    """Chuyển đổi file PNG thành ICO cho Windows"""
    try:
        # Mở file icon
        img = Image.open(png_path)
        
        # Đảm bảo kích thước phù hợp cho icon
        sizes = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
        icons = []
        for size in sizes:
            icons.append(img.resize(size, Image.Resampling.LANCZOS))
        
        # Lưu thành file ICO
        icons[0].save(ico_path, format='ICO', sizes=[(icon.width, icon.height) for icon in icons])
        print(f"Đã chuyển đổi icon PNG sang ICO: {ico_path}")
        return ico_path
    except Exception as e:
        print(f"Lỗi khi chuyển đổi icon: {e}")
        return None

def create_executable():
    """Tạo gói thực thi từ ứng dụng DigiDye"""
    # Đường dẫn hiện tại
    current_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Đảm bảo các thư mục cần thiết tồn tại
    samples_dir = os.path.join(current_dir, 'samples')
    if not os.path.exists(samples_dir):
        os.makedirs(samples_dir)
        print(f"Đã tạo thư mục samples: {samples_dir}")
    
    # Đường dẫn tới icon
    png_icon_path = os.path.join(current_dir, 'attached_assets', 'icon.png')
    ico_icon_path = os.path.join(current_dir, 'attached_assets', 'icon.ico')
    
    # Kiểm tra xem icon png có tồn tại không
    if not os.path.exists(png_icon_path):
        print(f"Không tìm thấy file icon: {png_icon_path}")
        icon_param = ""
    else:
        # Tạo icon ICO nếu đang ở Windows
        if sys.platform == 'win32':
            if not os.path.exists(ico_icon_path):
                icon_path = convert_png_to_ico(png_icon_path, ico_icon_path)
            else:
                icon_path = ico_icon_path
        else:
            icon_path = png_icon_path
            
        icon_param = f"--icon={icon_path}"
    
    # Đặt tên cho ứng dụng đầu ra
    app_name = "DigiDye"
    
    # Tạo thư mục dist nếu chưa tồn tại
    dist_dir = os.path.join(current_dir, 'dist')
    if not os.path.exists(dist_dir):
        os.makedirs(dist_dir)
    
    # Tạo lệnh PyInstaller với đường dẫn đầy đủ cho add-data
    attached_assets_path = os.path.join(current_dir, 'attached_assets')
    samples_path = os.path.join(current_dir, 'samples')
    
    # Xác định cách phân tách tùy thuộc vào hệ điều hành
    separator = ';' if sys.platform == 'win32' else ':'
    
    # Tạo lệnh PyInstaller
    pyinstaller_cmd = [
        'pyinstaller',
        '--name=' + app_name,
        '--windowed',          # Không hiển thị cửa sổ console
        '--noconfirm',         # Không hỏi khi ghi đè
        '--clean',             # Xóa các file cache cũ
        f'--add-data={attached_assets_path}{separator}attached_assets',  # Thêm thư mục tài nguyên
        f'--add-data={samples_path}{separator}samples',                 # Thêm thư mục mẫu
        '--hidden-import=numpy',
        '--hidden-import=PIL',
        '--hidden-import=sklearn',
        '--hidden-import=scipy',
        '--hidden-import=sklearn.cluster',
        '--hidden-import=scipy.spatial',
    ]
    
    # Thêm icon nếu có
    if icon_param:
        pyinstaller_cmd.append(icon_param)
    
    # Thêm tệp chạy chính
    pyinstaller_cmd.append('run_app.py')
    
    # Hiển thị lệnh sẽ thực thi
    print("Đang thực hiện lệnh:")
    print(" ".join(pyinstaller_cmd))
    
    # Thực thi lệnh PyInstaller
    try:
        result = subprocess.run(
            pyinstaller_cmd,
            check=True,
            cwd=current_dir,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        # Hiển thị kết quả
        print("\n===== KẾT QUẢ =====")
        if result.returncode == 0:
            print("Đã đóng gói thành công!")
            print(f"Đường dẫn đến ứng dụng: {os.path.join(dist_dir, app_name)}")
            
            # Hiển thị cách chạy ứng dụng
            if sys.platform == 'win32':
                exe_path = os.path.join(dist_dir, app_name, app_name + '.exe')
                print(f"Để chạy ứng dụng: {exe_path}")
            elif sys.platform == 'darwin':
                app_path = os.path.join(dist_dir, app_name + '.app')
                print(f"Để chạy ứng dụng: open {app_path}")
            else:
                exe_path = os.path.join(dist_dir, app_name, app_name)
                print(f"Để chạy ứng dụng: {exe_path}")
        else:
            print("Có lỗi khi đóng gói:")
            print(result.stderr)
    except subprocess.CalledProcessError as e:
        print(f"Lỗi khi chạy PyInstaller: {e}")
        print("\nSulỗi chi tiết:")
        print(e.stdout)
        print(e.stderr)
    except Exception as e:
        print(f"Lỗi không xác định: {e}")

def main():
    print("=" * 50)
    print("DigiDye - Công cụ đóng gói ứng dụng")
    print("=" * 50)
    print("Đang chuẩn bị đóng gói ứng dụng DigiDye...")
    
    create_executable()

if __name__ == "__main__":
    main()