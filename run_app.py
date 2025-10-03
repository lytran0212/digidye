#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys
import os
import importlib.util
import platform
from PyQt5 import QtWidgets, QtCore, QtGui

# Kiểm tra chế độ headless (không có GUI)
HEADLESS_MODE = os.environ.get('QT_QPA_PLATFORM') == 'offscreen'

# Kiểm tra đường dẫn hiện tại để xác định vị trí của các module
current_dir = os.path.dirname(os.path.abspath(__file__))
is_in_attached_assets = os.path.basename(current_dir) == 'attached_assets'

# Thử tìm các module trong thư mục hiện tại hoặc 'attached_assets'
try:
    if is_in_attached_assets:
        # Đang ở trong thư mục attached_assets
        from btlha_Copy import Ui_MainWindow
        from pixel_art_connector import PixelArtConnector
        from welcome_dialog import WelcomeDialog
    else:
        # Đang ở thư mục gốc
        from attached_assets.btlha_Copy import Ui_MainWindow
        from attached_assets.pixel_art_connector import PixelArtConnector
        from attached_assets.welcome_dialog import WelcomeDialog
except ImportError as e:
    print(f"Không thể tìm thấy các module cần thiết: {e}")
    print("Vui lòng đảm bảo tất cả các file đã được tải về đúng vị trí.")
    sys.exit(1)

class HeadlessInfoDisplay(QtWidgets.QMainWindow):
    """Hiển thị thông tin khi ở chế độ headless (không có GUI đầy đủ)"""
    def __init__(self):
        super().__init__()
        self.setWindowTitle("DigiDye - Headless Mode")
        self.central_widget = QtWidgets.QWidget()
        self.setCentralWidget(self.central_widget)
        self.layout = QtWidgets.QVBoxLayout(self.central_widget)
        
        # Thông báo chính
        self.main_label = QtWidgets.QLabel("DigiDye")
        self.main_label.setAlignment(QtCore.Qt.AlignCenter)
        font = QtGui.QFont()
        font.setPointSize(24)
        font.setBold(True)
        self.main_label.setFont(font)
        self.layout.addWidget(self.main_label)
        
        # Thông tin môi trường
        self.env_info = QtWidgets.QLabel(f"Hệ điều hành: {platform.system()} {platform.release()}")
        self.env_info.setAlignment(QtCore.Qt.AlignCenter)
        self.layout.addWidget(self.env_info)
        
        # Hướng dẫn
        self.info_text = QtWidgets.QTextEdit()
        self.info_text.setReadOnly(True)
        self.info_text.setHtml("""
        <h2 style="text-align:center;">Ứng dụng đang chạy ở chế độ headless</h2>
        <p>Ứng dụng DigiDye đang chạy ở chế độ headless. 
        Ở chế độ này, bạn không thể tương tác trực tiếp với giao diện người dùng.</p>
        
        <h3>Để sử dụng đầy đủ ứng dụng:</h3>
        <ol>
            <li>Tải mã nguồn về máy tính cá nhân của bạn</li>
            <li>Cài đặt Python và PyQt5</li>
            <li>Chạy ứng dụng theo hướng dẫn trong README</li>
        </ol>
        
        <h3>Tính năng chính:</h3>
        <ul>
            <li>Tạo pixel art từ hình ảnh thông thường</li>
            <li>Các công cụ vẽ và chỉnh sửa trực quan</li>
            <li>Bảng màu tự động và tùy chỉnh</li>
            <li>Lưu và tải các dự án</li>
        </ul>
        """)
        self.layout.addWidget(self.info_text)

def main():
    """
    Điểm khởi đầu cho ứng dụng DigiDye
    
    Hàm này khởi tạo ứng dụng, thiết lập giao diện người dùng,
    và bắt đầu vòng lặp sự kiện chính.
    """
    # Đảm bảo thư mục projects tồn tại
    if is_in_attached_assets:
        projects_dir = os.path.join(current_dir, "projects")
    else:
        projects_dir = os.path.join(current_dir, "attached_assets", "projects")
    
    if not os.path.exists(projects_dir):
        os.makedirs(projects_dir)
    
    # Tạo ứng dụng
    app = QtWidgets.QApplication(sys.argv)
    
    # Kiểm tra xem chúng ta có đang ở chế độ headless không
    if HEADLESS_MODE:
        # Chế độ headless - hiển thị thông tin
        print("Ứng dụng đang chạy ở chế độ headless (không có GUI đầy đủ)")
        window = HeadlessInfoDisplay()
        window.resize(800, 600)
        window.show()
    else:
        # Chế độ GUI đầy đủ
        # Tạo UI
        ui = Ui_MainWindow()
        
        # Tạo và hiển thị cửa sổ chính
        window = PixelArtConnector(ui)
        window.setWindowTitle("DigiDye")
        window.setMinimumSize(1491, 898)  # Kích thước khớp với UI mới
        window.resize(1491, 898)
        
        # Hiển thị hộp thoại chào mừng khi khởi động
        welcome = WelcomeDialog(window)
        welcome.show()
        
        # Hiển thị cửa sổ chính
        window.show()
    
    # Chạy ứng dụng
    sys.exit(app.exec_())

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"Lỗi khi chạy ứng dụng: {e}")
        print("Xảy ra lỗi không mong muốn khi khởi động ứng dụng.")
