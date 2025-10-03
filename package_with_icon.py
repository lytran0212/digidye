#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Công cụ đóng gói đơn giản cho ứng dụng DigiDye với icon tùy chỉnh
"""

import os
import sys
import subprocess
from PIL import Image

def convert_to_ico(png_path, ico_path):
    """Chuyển đổi PNG sang ICO cho Windows"""
    img = Image.open(png_path)
    
    # Tạo các kích thước biểu tượng khác nhau
    sizes = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
    icons = []
    
    for size in sizes:
        icons.append(img.resize(size, Image.Resampling.LANCZOS))
    
    # Lưu file ICO
    icons[0].save(ico_path, format='ICO', sizes=[(i.width, i.height) for i in icons])
    print(f"Đã chuyển đổi {png_path} thành {ico_path}")

def generate_commands():
    """Tạo lệnh đóng gói cho các hệ điều hành khác nhau"""
    # Đường dẫn hiện tại
    current_dir = os.path.abspath(os.path.dirname(__file__))
    
    # Đường dẫn icon
    png_icon = os.path.join(current_dir, "attached_assets", "icon.png")
    ico_icon = os.path.join(current_dir, "attached_assets", "icon.ico")
    
    # Tạo file ICO nếu đang trên Windows
    if sys.platform == 'win32' and os.path.exists(png_icon):
        convert_to_ico(png_icon, ico_icon)
        icon_path = ico_icon
    else:
        icon_path = png_icon
    
    # Tách ký tự cho add-data (Windows dùng ; và Unix dùng :)
    separator = ';' if sys.platform == 'win32' else ':'
    
    # Lệnh cơ bản
    cmd_base = [
        "pyinstaller",
        "--name=DigiDye",
        "--windowed",
        "--clean",
        "--noconfirm",
        f"--add-data=attached_assets{separator}attached_assets",
        f"--add-data=samples{separator}samples",
        "--hidden-import=numpy",
        "--hidden-import=PIL",
        "--hidden-import=sklearn",
        "--hidden-import=scipy",
        "--hidden-import=sklearn.cluster",
        "--hidden-import=scipy.spatial",
        f"--icon={icon_path}",
        "run_app.py"
    ]
    
    # Lệnh đầy đủ dành cho Windows (CMD)
    windows_cmd = " ^".join([
        "pyinstaller --name=DigiDye --windowed --clean --noconfirm",
        "--add-data=attached_assets;attached_assets",
        "--add-data=samples;samples",
        "--hidden-import=numpy",
        "--hidden-import=PIL",
        "--hidden-import=sklearn",
        "--hidden-import=scipy",
        "--hidden-import=sklearn.cluster",
        "--hidden-import=scipy.spatial",
        f"--icon={ico_icon}",
        "run_app.py"
    ])
    
    # Lệnh đầy đủ dành cho macOS/Linux (Bash)
    unix_cmd = " \\\n  ".join([
        "pyinstaller --name=DigiDye --windowed --clean --noconfirm",
        "--add-data=attached_assets:attached_assets",
        "--add-data=samples:samples",
        "--hidden-import=numpy",
        "--hidden-import=PIL",
        "--hidden-import=sklearn",
        "--hidden-import=scipy",
        "--hidden-import=sklearn.cluster",
        "--hidden-import=scipy.spatial",
        f"--icon={png_icon}",
        "run_app.py"
    ])
    
    return {
        "base_cmd": cmd_base,
        "windows_cmd": windows_cmd,
        "unix_cmd": unix_cmd
    }

def print_instructions():
    """In hướng dẫn đóng gói ứng dụng"""
    commands = generate_commands()
    
    print("=" * 70)
    print("  HƯỚNG DẪN ĐÓNG GÓI ỨNG DỤNG DIGIDYE VỚI PYINSTALLER")
    print("=" * 70)
    
    print("\nĐể đóng gói ứng dụng trên máy tính của bạn, hãy làm theo các bước sau:")
    
    print("\n1. Cài đặt PyInstaller:")
    print("   pip install pyinstaller pillow numpy scikit-learn scipy pyqt5")
    
    print("\n2. Chạy lệnh đóng gói phù hợp với hệ điều hành của bạn:")
    
    print("\n   WINDOWS (Sao chép toàn bộ lệnh này vào Command Prompt):")
    print("   " + "-" * 60)
    print("   " + commands["windows_cmd"])
    
    print("\n   LINUX/MACOS (Sao chép toàn bộ lệnh này vào Terminal):")
    print("   " + "-" * 60)
    print("   " + commands["unix_cmd"])
    
    print("\n3. Sau khi hoàn tất, ứng dụng đóng gói sẽ nằm trong thư mục 'dist/DigiDye'")
    print("   Windows: dist\\DigiDye\\DigiDye.exe")
    print("   macOS:   dist/DigiDye.app")
    print("   Linux:   dist/DigiDye/DigiDye")
    
    print("\n" + "=" * 70)
    print("  LƯU Ý QUAN TRỌNG KHI ĐÓNG GÓI")
    print("=" * 70)
    
    print("\n• Đảm bảo rằng bạn đã cài đặt đủ các thư viện phụ thuộc trước khi đóng gói.")
    print("• Nếu gặp lỗi, hãy thử thêm '--debug=all' vào lệnh để xem thông tin chi tiết.")
    print("• Để xem lỗi console khi chạy ứng dụng, hãy thay '--windowed' bằng '--console'.")
    print("• Trên Windows, hãy đảm bảo icon đã được chuyển đổi sang định dạng .ico")
    
    print("\nBạn cũng có thể chạy script này để tự động đóng gói:")
    print("   python package_with_icon.py --package")
    
    print("\n" + "=" * 70)

def run_packaging():
    """Thực hiện đóng gói ứng dụng"""
    commands = generate_commands()
    
    print("Đang bắt đầu đóng gói ứng dụng DigiDye...")
    print("Lệnh thực thi: " + " ".join(commands["base_cmd"]))
    
    try:
        subprocess.run(commands["base_cmd"], check=True)
        print("\nĐóng gói thành công!")
        print(f"Ứng dụng đã được đóng gói trong thư mục: {os.path.abspath('dist/DigiDye')}")
    except subprocess.CalledProcessError as e:
        print(f"\nLỗi khi đóng gói: {e}")
    except Exception as e:
        print(f"\nLỗi không xác định: {e}")

def main():
    """Hàm chính của script"""
    if len(sys.argv) > 1 and sys.argv[1] == "--package":
        run_packaging()
    else:
        print_instructions()

if __name__ == "__main__":
    main()