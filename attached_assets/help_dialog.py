from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTabWidget, QWidget, QScrollArea


class HelpDialog(QDialog):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowTitle("Trợ giúp")
        self.resize(650, 550)

        # Main layout
        main_layout = QVBoxLayout()

        # Title
        title_label = QLabel("Hướng dẫn DigiDye")
        title_label.setAlignment(Qt.AlignCenter)
        font = QtGui.QFont()
        font.setFamily("Joystix Monospace")
        font.setPointSize(16)
        font.setBold(True)
        title_label.setFont(font)
        title_label.setStyleSheet("color: rgb(195, 155, 188);")
        main_layout.addWidget(title_label)

        # Tab widget
        tab_widget = QTabWidget()

        # Create tabs
        tool_tab = self.create_tools_tab()
        styles_tab = self.create_styles_tab()
        usage_tab = self.create_usage_tab()
        library_tab = self.create_library_tab()
        shortcuts_tab = self.create_shortcuts_tab()

        # Add tabs to widget
        tab_widget.addTab(tool_tab, "Công cụ")
        tab_widget.addTab(styles_tab, "Phong cách")
        tab_widget.addTab(usage_tab, "Hướng dẫn")
        tab_widget.addTab(library_tab, "Thư viện")
        tab_widget.addTab(shortcuts_tab, "Phím tắt")

        main_layout.addWidget(tab_widget)

        # Close button
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        close_button = QPushButton("Đóng")
        close_button.setStyleSheet(
            "background-color: rgb(233, 204, 235); color: white;")
        close_button.clicked.connect(self.accept)
        close_button.setFixedWidth(100)
        button_layout.addWidget(close_button)

        main_layout.addLayout(button_layout)

        self.setLayout(main_layout)

    def create_scrollable_content(self):
        """Create a scrollable content area"""
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QtWidgets.QFrame.NoFrame)

        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.setAlignment(Qt.AlignTop)

        scroll_area.setWidget(content_widget)
        return scroll_area, content_layout

    def create_tools_tab(self):
        """Create the tools tab content"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        scroll_area, content_layout = self.create_scrollable_content()

        # Tools section header
        header = QLabel("Công cụ vẽ")
        header.setStyleSheet("color: rgb(233, 204, 235);")
        font = QtGui.QFont()
        font.setFamily("Joystix Monospace")
        font.setPointSize(12)
        font.setBold(True)
        header.setFont(font)
        content_layout.addWidget(header)

        # Tools descriptions
        tools = [
            ("Bút vẽ (Pencil)",
             "Vẽ từng pixel một. Click chuột để vẽ, hoặc kéo để vẽ liên tục. Đây là công cụ cơ bản nhất để chỉnh sửa chi tiết."
             ),
            ("Cọ vẽ (Brush)",
             "Tô nhiều pixel cùng lúc. Công cụ này vẽ với bán kính lớn hơn, giúp tô nhanh các vùng lớn."
             ),
            ("Thùng sơn (Bucket Fill)",
             "Tô toàn bộ vùng có cùng màu bằng một màu mới. Rất hữu ích khi muốn thay đổi màu của một vùng lớn."
             ),
            ("Eyedropper (Lấy màu)",
             "Chọn màu từ ảnh để tiếp tục tô. Nhấp vào một pixel trên canvas để lấy màu của nó."
             ),
            ("Minimap",
             "Hiển thị và điều hướng toàn bộ canvas. Nhấp vào vùng bạn muốn đến trên minimap."
             )
        ]

        for tool_name, description in tools:
            tool_title = QLabel(tool_name)
            tool_title.setStyleSheet("color: rgb(202, 145, 178);")
            font = QtGui.QFont()
            font.setFamily("Joystix Monospace")
            font.setPointSize(9)
            font.setBold(True)
            tool_title.setFont(font)
            content_layout.addWidget(tool_title)

            desc_label = QLabel(description)
            desc_label.setWordWrap(True)
            content_layout.addWidget(desc_label)
            content_layout.addSpacing(10)

        layout.addWidget(scroll_area)
        return tab

    def create_styles_tab(self):
        """Create the styles tab content"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        scroll_area, content_layout = self.create_scrollable_content()

        # Styles section header
        header = QLabel("Phong cách Pixel Art")
        header.setStyleSheet("color: rgb(233, 204, 235);")
        font = QtGui.QFont()
        font.setFamily("Joystix Monospace")
        font.setPointSize(12)
        font.setBold(True)
        header.setFont(font)
        content_layout.addWidget(header)

        # Style descriptions
        styles = [
            ("Normal",
             "Phong cách mặc định, giữ nguyên số màu và chi tiết của ảnh gốc sau khi chuyển thành pixel art."
             ),
        ]

        for style_name, description in styles:
            style_title = QLabel(style_name)
            style_title.setStyleSheet("color: rgb(202, 145, 178);")
            font = QtGui.QFont()
            font.setFamily("Joystix Monospace")
            font.setPointSize(9)
            font.setBold(True)
            style_title.setFont(font)
            content_layout.addWidget(style_title)

            desc_label = QLabel(description)
            desc_label.setWordWrap(True)
            content_layout.addWidget(desc_label)
            content_layout.addSpacing(10)

        # Mood palettes section
        mood_header = QLabel("Bảng màu theo tâm trạng")
        mood_header.setStyleSheet("color: rgb(233, 204, 235);")
        font = QtGui.QFont()
        font.setFamily("Joystix Monospace")
        font.setPointSize(12)
        font.setBold(True)
        mood_header.setFont(font)
        content_layout.addWidget(mood_header)

        mood_intro = QLabel(
            "Khi nhập ảnh, bạn có thể chọn bảng màu dựa trên tâm trạng:")
        mood_intro.setWordWrap(True)
        content_layout.addWidget(mood_intro)

        moods = [
            ("Happy",
             "Màu sắc tươi sáng, rực rỡ tạo cảm giác vui vẻ và năng động."),
            ("Sad",
             "Màu xanh dương, xám và tối tạo cảm giác buồn bã, trầm lắng."),
            ("Energetic",
             "Màu nóng và rực rỡ như đỏ, cam, vàng tạo cảm giác năng lượng."),
            ("Calm", "Màu nhẹ nhàng, pastel tạo cảm giác yên bình, thư thái."),
            ("Vintage", "Màu đất, nâu và be tạo cảm giác cổ điển, hoài niệm.")
        ]

        for mood_name, description in moods:
            mood_label = QLabel(f"• {mood_name}: {description}")
            mood_label.setWordWrap(True)
            content_layout.addWidget(mood_label)

        layout.addWidget(scroll_area)
        return tab

    def create_usage_tab(self):
        """Create the usage tab content"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        scroll_area, content_layout = self.create_scrollable_content()

        # Usage section header
        header = QLabel("Cách sử dụng")
        header.setStyleSheet("color: rgb(233, 204, 235);")
        font = QtGui.QFont()
        font.setFamily("Joystix Monospace")
        font.setPointSize(12)
        font.setBold(True)
        header.setFont(font)
        content_layout.addWidget(header)

        # Basic workflow
        workflow_title = QLabel("Quy trình cơ bản")
        workflow_title.setStyleSheet("color: rgb(202, 145, 178);")
        font = QtGui.QFont()
        font.setFamily("Joystix Monospace")
        font.setPointSize(9)
        font.setBold(True)
        workflow_title.setFont(font)
        content_layout.addWidget(workflow_title)

        steps = [
            "1. Nhấp nút 'Chọn Ảnh' để mở một hình ảnh từ máy tính.",
            "2. Chọn tâm trạng cho bảng màu và phong cách pixel.",
            "3. Sử dụng công cụ vẽ để chỉnh sửa pixel art.",
            "4. Nhấp vào màu trong bảng màu để chọn màu vẽ.",
            "5. Lưu dự án vào thư viện hoặc tải xuống thành file ảnh."
        ]

        for step in steps:
            step_label = QLabel(step)
            step_label.setWordWrap(True)
            content_layout.addWidget(step_label)

        content_layout.addSpacing(10)

        # Features section
        features_title = QLabel("Tính năng")
        features_title.setStyleSheet("color: rgb(202, 145, 178);")
        font = QtGui.QFont()
        font.setFamily("Joystix Monospace")
        font.setPointSize(9)
        font.setBold(True)
        features_title.setFont(font)
        content_layout.addWidget(features_title)

        features = [
            ("Grayscale", "Chuyển đổi hiển thị giữa màu sắc và thang độ xám."),
            ("Hiển thị số", "Hiện/ẩn số thứ tự màu trên các pixel."),
            ("Phóng to/thu nhỏ",
             "Sử dụng nút '+'/'-' hoặc cuộn chuột để điều chỉnh mức zoom."),
            ("Kích thước pixel",
             "Điều chỉnh kích thước pixel với nút '+'/'-'."),
            ("Thêm màu", "Thêm màu tùy chỉnh vào bảng màu với nút 'xô'."),
            ("Cỗ Máy Thời Gian", "Đặt lại canvas về trạng thái ban đầu."),
            ("Minimap", "Hiển thị và điều hướng canvas bằng bản đồ thu nhỏ.")
        ]

        for feature, description in features:
            feature_label = QLabel(f"• {feature}: {description}")
            feature_label.setWordWrap(True)
            content_layout.addWidget(feature_label)

        layout.addWidget(scroll_area)
        return tab

    def create_library_tab(self):
        """Create the library tab content"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        scroll_area, content_layout = self.create_scrollable_content()

        # Library section header
        header = QLabel("Thư viện dự án")
        header.setStyleSheet("color: rgb(233, 204, 235);")
        font = QtGui.QFont()
        font.setFamily("Joystix Monospace")
        font.setPointSize(12)
        font.setBold(True)
        header.setFont(font)
        content_layout.addWidget(header)

        # Library description
        desc = QLabel(
            "Thư viện dự án cho phép bạn lưu trữ và quản lý các tác phẩm pixel art. Các dự án được lưu với toàn bộ thông tin như bảng màu, trạng thái pixel và cài đặt khác để có thể tiếp tục chỉnh sửa sau này."
        )
        desc.setWordWrap(True)
        content_layout.addWidget(desc)
        content_layout.addSpacing(10)

        # Library features
        features_title = QLabel("Chức năng thư viện")
        features_title.setStyleSheet("color: rgb(202, 145, 178);")
        font = QtGui.QFont()
        font.setFamily("Joystix Monospace")
        font.setPointSize(9)
        font.setBold(True)
        features_title.setFont(font)
        content_layout.addWidget(features_title)

        features = [
            ("Lưu dự án",
             "Nhấp nút 'Lưu dự án' để lưu trạng thái hiện tại vào thư viện. Bạn có thể đặt tên cho dự án."
             ),
            ("Mở thư viện",
             "Nhấp nút 'Thư viện' để xem danh sách các dự án đã lưu."),
            ("Chọn dự án",
             "Nhấp vào hình thu nhỏ của dự án trong thư viện để mở và tiếp tục chỉnh sửa."
             ),
            ("Xóa dự án",
             "Nhấp nút 'Xóa' bên cạnh dự án để xóa nó khỏi thư viện.")
        ]

        for feature, description in features:
            feature_label = QLabel(f"• {feature}: {description}")
            feature_label.setWordWrap(True)
            content_layout.addWidget(feature_label)

        layout.addWidget(scroll_area)
        return tab

    def create_shortcuts_tab(self):
        """Create the shortcuts tab content"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        scroll_area, content_layout = self.create_scrollable_content()

        # Shortcuts section header
        header = QLabel("Phím tắt và thao tác")
        header.setStyleSheet("color: rgb(233, 204, 235);")
        font = QtGui.QFont()
        font.setFamily("Joystix Monospace")
        font.setPointSize(12)
        font.setBold(True)
        header.setFont(font)
        content_layout.addWidget(header)

        # Mouse actions
        mouse_title = QLabel("Thao tác chuột")
        mouse_title.setStyleSheet("color: rgb(202, 145, 178);")
        font = QtGui.QFont()
        font.setFamily("Joystix Monospace")
        font.setPointSize(9)
        font.setBold(True)
        mouse_title.setFont(font)
        content_layout.addWidget(mouse_title)

        mouse_actions = [
            "• Nhấp chuột: Áp dụng công cụ vẽ hiện tại lên canvas.",
            "• Kéo chuột: Vẽ liên tục khi sử dụng bút vẽ hoặc bàn chải.",
            "• Cuộn chuột: Phóng to/thu nhỏ canvas.",
            "• Kéo trong chế độ kéo: Di chuyển canvas khi đã phóng to."
        ]

        for action in mouse_actions:
            action_label = QLabel(action)
            action_label.setWordWrap(True)
            content_layout.addWidget(action_label)

        content_layout.addSpacing(10)

        # Button actions
        button_title = QLabel("Chức năng nút")
        button_title.setStyleSheet("color: rgb(202, 145, 178);")
        font = QtGui.QFont()
        font.setFamily("Joystix Monospace")
        font.setPointSize(9)
        font.setBold(True)
        button_title.setFont(font)
        content_layout.addWidget(button_title)

        button_actions = [
            "• Nút '+'/'-': Điều chỉnh kích thước pixel.",
            "• Nút '100%': Đặt lại tỷ lệ zoom về 100%.",
            "• Chế độ kéo/tô: Chuyển đổi giữa chế độ vẽ và di chuyển canvas.",
            "• Hide/Show Numbers: Ẩn/hiện số thứ tự màu trên các pixel.",
            "• Minimap: Di chuyển viewport bằng cách nhấp vào vùng mong muốn."
        ]

        for action in button_actions:
            action_label = QLabel(action)
            action_label.setWordWrap(True)
            content_layout.addWidget(action_label)

        layout.addWidget(scroll_area)
        return tab
