import os
from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QCheckBox, QScrollArea, QWidget, QSizePolicy


class WelcomeDialog(QDialog):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowTitle("Welcome to DigiDye")
        self.resize(600, 500)

        # Main layout
        main_layout = QVBoxLayout()

        # Title
        title_label = QLabel("Chào mừng đến với DigiDye")
        title_label.setAlignment(Qt.AlignCenter)
        font = QtGui.QFont()
        font.setFamily("Joystix Monospace")
        font.setPointSize(14)
        font.setBold(True)
        title_label.setFont(font)
        title_label.setStyleSheet("color: rgb(195, 155, 188);")
        main_layout.addWidget(title_label)

        # Scroll area for instructions
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QtWidgets.QFrame.NoFrame)

        scroll_content = QWidget()
        scroll_layout = QVBoxLayout(scroll_content)

        # Instructions section title
        instructions_title = QLabel("Hướng dẫn sử dụng:")
        font = QtGui.QFont()
        font.setFamily("Joystix Monospace")
        font.setPointSize(11)
        font.setBold(True)
        instructions_title.setFont(font)
        instructions_title.setStyleSheet("color: rgb(233, 204, 235);")
        scroll_layout.addWidget(instructions_title)

        # Add instructions
        self.add_section(scroll_layout, "Tổng quan", [
            "Ứng dụng này giúp bạn tạo và chỉnh sửa pixel art từ hình ảnh có sẵn.",
            "Sử dụng các công cụ vẽ để chỉnh sửa từng pixel theo ý muốn."
        ])

        self.add_section(scroll_layout, "Công cụ vẽ", [
            "Bút vẽ (Pencil): Vẽ từng pixel bằng cách nhấp chuột.",
            "Cọ vẽ (Brush): Tô nhiều pixel cùng lúc.",
            "Thùng sơn (Bucket Fill): Tô toàn bộ vùng có cùng màu bằng một màu mới.",
            "Eyedropper (Lấy màu): Chọn màu từ ảnh để tiếp tục tô.",
            "Minimap: Hiển thị toàn cảnh và cho phép di chuyển nhanh đến vùng khác."
        ])

        self.add_section(scroll_layout, "Phím tắt và thao tác chuột", [
            "Click chuột: Vẽ pixel hoặc sử dụng công cụ được chọn.",
            "Kéo chuột: Vẽ liên tục khi sử dụng bút vẽ hoặc bàn chải.",
            "Cuộn chuột: Phóng to/thu nhỏ canvas.",
            "Nút '100%': Đặt lại kích thước zoom về 100%.",
            "Chế độ kéo/tô: Chuyển đổi giữa chế độ vẽ và di chuyển canvas."
        ])

        self.add_section(scroll_layout, "Bảng màu", [
            "Click vào màu trong bảng màu để chọn màu vẽ.",
            "Nút 'xô': Thêm màu tùy chỉnh vào bảng màu.",
            "Grayscale: Chuyển đổi hiển thị giữa màu và thang độ xám."
        ])

        self.add_section(scroll_layout, "Lưu trữ và Thư viện", [
            "Lưu dự án: Lưu trạng thái hiện tại vào thư viện dự án.",
            "Thư viện: Xem và mở các dự án đã lưu trước đó.",
            "Download: Tải hình ảnh về máy dưới dạng PNG hoặc JPG."
        ])

        # Add content to scroll area
        scroll_area.setWidget(scroll_content)
        main_layout.addWidget(scroll_area)

        # Do not show again checkbox
        bottom_layout = QHBoxLayout()
        self.dont_show_again = QCheckBox(
            "Không hiển thị lại thông báo này khi khởi động")
        bottom_layout.addWidget(self.dont_show_again)

        # Close button
        close_button = QPushButton("Đóng")
        close_button.setStyleSheet(
            "background-color: rgb(233, 204, 235); color: white;")
        close_button.clicked.connect(self.close_dialog)
        bottom_layout.addWidget(close_button)

        main_layout.addLayout(bottom_layout)

        self.setLayout(main_layout)

        # Center on parent
        if parent:
            self.move(parent.rect().center() - self.rect().center())

        # Check if we should show this dialog
        self.settings_file = os.path.join(
            os.path.dirname(os.path.abspath(__file__)), "settings.ini")

        if os.path.exists(self.settings_file):
            try:
                with open(self.settings_file, 'r') as f:
                    if "show_welcome=False" in f.read():
                        self.close()
            except:
                pass

    def add_section(self, layout, title, bullet_points):
        """Add a section with title and bullet points to the layout"""
        section_title = QLabel(title)
        font = QtGui.QFont()
        font.setFamily("Joystix Monospace")
        font.setPointSize(9)
        font.setBold(True)
        section_title.setFont(font)
        section_title.setStyleSheet("color: rgb(202, 145, 178);")
        layout.addWidget(section_title)

        for point in bullet_points:
            point_label = QLabel(f"• {point}")
            point_label.setWordWrap(True)
            layout.addWidget(point_label)

        # Add spacing after section
        layout.addSpacing(10)

    def close_dialog(self):
        """Close dialog and save preference if checkbox is checked"""
        if self.dont_show_again.isChecked():
            try:
                with open(self.settings_file, 'w') as f:
                    f.write("show_welcome=False")
            except:
                pass
        self.accept()
