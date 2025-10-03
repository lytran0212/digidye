import os
import numpy as np
import time
from datetime import datetime, timedelta
from PIL import Image, ImageQt
from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtCore import Qt, QPoint, QRect, QSize, QTimer
from PyQt5.QtGui import QColor, QPainter, QPen, QPixmap, QBrush
from PyQt5.QtWidgets import QFileDialog, QColorDialog, QMessageBox, QDialog, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QPushButton, QGroupBox, QRadioButton, QButtonGroup, QScrollArea, QScrollBar, QProgressBar

from .pixel_art_logic import PixelArtLogic
from .welcome_dialog import WelcomeDialog
from .help_dialog import HelpDialog
from .library_dialog import LibraryDialog


class PaletteUpdateDialog(QDialog):
    """Dialog for asking user if they want to update palette when pixel size changes"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Cập nhật bảng màu?")
        self.resize(400, 200)
        
        # Layout
        layout = QVBoxLayout()
        
        # Description label
        description = QLabel("Kích thước pixel đã thay đổi và bảng màu mới có thể phù hợp hơn với hình ảnh mới. "
                            "Bạn có muốn sử dụng bảng màu mới không?")
        description.setWordWrap(True)
        layout.addWidget(description)
        
        # Note label
        note = QLabel("Lưu ý: Cập nhật bảng màu sẽ ảnh hưởng đến màu sắc của các pixel bạn đã tô.")
        note.setWordWrap(True)
        layout.addWidget(note)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        self.btn_keep = QPushButton("Giữ bảng màu hiện tại")
        self.btn_keep.clicked.connect(self.reject)
        button_layout.addWidget(self.btn_keep)
        
        self.btn_update = QPushButton("Sử dụng bảng màu mới")
        self.btn_update.clicked.connect(self.accept)
        button_layout.addWidget(self.btn_update)
        
        layout.addLayout(button_layout)
        self.setLayout(layout)


class MoodDialog(QDialog):
    """Dialog for selecting mood-based palette when importing an image"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Select Palette Style")
        self.resize(300, 200)
        
        # Layout
        layout = QVBoxLayout()
        
        # Description label
        description = QLabel("Choose a mood for your color palette:")
        layout.addWidget(description)
        
        # Group box for radio buttons
        self.group_box = QGroupBox()
        group_layout = QVBoxLayout()
        
        # Create radio buttons for moods
        self.mood_group = QButtonGroup(self)
        self.radio_buttons = {}
        
        # Set up available moods
        logic = PixelArtLogic()
        moods = logic.get_available_moods()
        
        for i, mood in enumerate(moods):
            radio = QRadioButton(mood.capitalize())
            if i == 0:  # Select "custom" by default
                radio.setChecked(True)
            self.mood_group.addButton(radio, i)
            self.radio_buttons[i] = mood
            group_layout.addWidget(radio)
        
        self.group_box.setLayout(group_layout)
        layout.addWidget(self.group_box)
        
        # Button
        button_layout = QHBoxLayout()
        self.ok_button = QPushButton("OK")
        self.ok_button.clicked.connect(self.accept)
        
        button_layout.addWidget(self.ok_button)
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def get_selected_mood(self):
        """Get the selected mood"""
        return self.radio_buttons.get(self.mood_group.checkedId(), "normal")


class StyleDialog(QDialog):
    """Dialog for selecting style when processing or downloading image"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Apply Style")
        self.resize(300, 150)
        
        # Layout
        layout = QVBoxLayout()
        
        # Description label
        description = QLabel("Choose a pixel art style to apply:")
        layout.addWidget(description)
        
        # Combo box for style selection
        self.style_combo = QComboBox()
        logic = PixelArtLogic()
        styles = logic.get_available_styles()
        for style_name in styles:
            self.style_combo.addItem(style_name)
        layout.addWidget(self.style_combo)
        
        # Buttons
        button_layout = QHBoxLayout()
        self.ok_button = QPushButton("OK")
        self.cancel_button = QPushButton("Cancel")
        self.ok_button.clicked.connect(self.accept)
        self.cancel_button.clicked.connect(self.reject)
        
        button_layout.addWidget(self.ok_button)
        button_layout.addWidget(self.cancel_button)
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def get_selected_style(self):
        """Get the selected style"""
        return self.style_combo.currentText().lower()


class SaveProjectDialog(QDialog):
    """Dialog for saving project to library"""
    def __init__(self, parent=None, project_name="Untitled"):
        super().__init__(parent)
        self.setWindowTitle("Save Project")
        self.resize(300, 150)
        
        # Layout
        layout = QVBoxLayout()
        
        # Description label
        description = QLabel("Enter a name for your project:")
        layout.addWidget(description)
        
        # Project name input
        self.name_input = QtWidgets.QLineEdit()
        self.name_input.setText(project_name)
        layout.addWidget(self.name_input)
        
        # Buttons
        button_layout = QHBoxLayout()
        self.ok_button = QPushButton("Save")
        self.cancel_button = QPushButton("Cancel")
        self.ok_button.clicked.connect(self.accept)
        self.cancel_button.clicked.connect(self.reject)
        
        button_layout.addWidget(self.ok_button)
        button_layout.addWidget(self.cancel_button)
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def get_project_name(self):
        """Get the entered project name"""
        return self.name_input.text()


class PixelArtConnector(QtWidgets.QMainWindow):
    def __init__(self, ui):
        super().__init__()
        self.ui = ui
        self.ui.setupUi(self)
        
        # Đảm bảo cửa sổ lấp đầy màn hình khi maximize
        self.setWindowFlags(Qt.Window)
        
        # Hai phương thức xử lý sự kiện cuộn
        self.horizontal_scroll_pos = 0
        self.vertical_scroll_pos = 0
        
        # Initialize logic
        self.logic = PixelArtLogic()
        
        # Tạo QScrollArea để chứa canvas_area và có thanh trượt
        self.scroll_area = QScrollArea(self)
        self.scroll_area.setGeometry(self.ui.canvas_area.geometry())
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOn)
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOn)
        
        # Tắt sự kiện wheel của QScrollArea để không can thiệp vào canvas_wheel_event
        self.scroll_area.wheelEvent = lambda event: None
        
        # Tạo container widget cho canvas
        self.canvas_container = QtWidgets.QWidget()
        # Kích thước đủ lớn để có thể cuộn, nhưng không quá lớn để tránh vấn đề hiệu suất
        self.canvas_container.setMinimumSize(3000, 3000)  # Kích thước lớn hơn để có thể cuộn
        
        # Thiết lập canvas_area là widget bên trong scroll_area
        self.ui.canvas_area.setParent(self.canvas_container)
        self.ui.canvas_area.setGeometry(0, 0, self.ui.canvas_area.width(), self.ui.canvas_area.height())
        self.scroll_area.setWidget(self.canvas_container)
        
        # Cài đặt cho canvas_area (QWidget)
        self.canvas_pixmap = QPixmap(self.ui.canvas_area.width(), self.ui.canvas_area.height())
        self.canvas_pixmap.fill(Qt.white)
        
        # Tạo thêm minimap area
        self.minimap_area = QtWidgets.QWidget(self)
        self.minimap_area.setGeometry(QtCore.QRect(1240, 440, 180, 140))
        self.minimap_area.setStyleSheet("background-color: rgb(245, 245, 245); border: 1px solid rgb(200, 200, 200);")
        self.minimap_area.setObjectName("minimap_area")
        
        # Pixmap cho minimap
        self.minimap_pixmap = QPixmap(self.minimap_area.width(), self.minimap_area.height())
        self.minimap_pixmap.fill(Qt.white)
        
        # Ghi đè event paint cho minimap
        self.minimap_area.paintEvent = self.paint_minimap
        
        # Ghi đè event mouse press cho minimap để có thể click để di chuyển viewport
        self.minimap_area.mousePressEvent = self.minimap_mouse_press
        
        # Connect buttons to functions
        self.ui.btn_process_image.clicked.connect(self.process_image)
        self.ui.btn_toggle_grayscale.clicked.connect(self.toggle_grayscale)
        self.ui.btn_reset_canvas.clicked.connect(self.reset_canvas)
        self.ui.btn_download_image.clicked.connect(self.download_image)
        self.ui.btn_add_custom_color.clicked.connect(self.add_custom_color)
        self.ui.btn_toggle_pan_mode.clicked.connect(self.toggle_pan_mode)
        self.ui.btn_zoomin.clicked.connect(lambda: self.change_pixel_size(1))
        self.ui.btn_zoomout.clicked.connect(lambda: self.change_pixel_size(-1))
        # Connect toggle numbers button
        self.ui.btn_toggle_numbers.clicked.connect(self.toggle_numbers)
        
        # Connect new buttons
        self.ui.btn_help.clicked.connect(self.show_help)
        self.ui.btn_library.clicked.connect(self.show_library)
        self.ui.btn_save_project.clicked.connect(self.save_project)
        
        # Connect tool buttons
        self.ui.tool_pencil.clicked.connect(lambda: self.set_tool("pencil"))
        self.ui.tool_brush.clicked.connect(lambda: self.set_tool("brush"))
        self.ui.tool_bucket.clicked.connect(lambda: self.set_tool("bucket"))
        self.ui.tool_eyedropper.clicked.connect(lambda: self.set_tool("eyedropper"))
        
        # Initialize state variables
        self.is_panning = False
        self.is_painting = False
        self.palette_labels = []  # Keep track of palette color widgets
        self.pixel_grid = []  # Store references to the pixel rectangles
        self.current_selected_color_idx = None  # Store index of currently selected color
        self.zoom_factor = 1.0  # Zoom factor for canvas
        
        # Thời gian vẽ
        self.painting_start_time = None  # Thời điểm bắt đầu vẽ
        self.is_timer_active = False  # Trạng thái của timer
        self.timer = QTimer(self)  # Timer để cập nhật hiển thị thời gian
        self.timer.timeout.connect(self.update_painting_time)
        self.timer.setInterval(1000)  # Cập nhật mỗi giây
        
        # Tạo progress bar để hiển thị tiến độ tô màu
        self.progress_bar = QProgressBar(self)
        self.progress_bar.setFixedWidth(200)
        self.progress_bar.setFormat("%v/%m ô đã tô")
        self.progress_bar.setTextVisible(True)
        self.statusBar().addPermanentWidget(self.progress_bar)
        self.total_pixels = 0
        self.colored_pixels = 0
        
        # No history for undo/redo - removed
        
        # Connect the scale 100% button
        self.ui.btn_scale_100.clicked.connect(self.reset_zoom)
        
        # Kết nối các thanh cuộn với hành động di chuyển canvas
        self.scroll_area.horizontalScrollBar().valueChanged.connect(self.horizontal_scroll_changed)
        self.scroll_area.verticalScrollBar().valueChanged.connect(self.vertical_scroll_changed)
        
        # Ghi đè các phương thức xử lý sự kiện cho canvas_area
        self.ui.canvas_area.mousePressEvent = self.canvas_mouse_press
        self.ui.canvas_area.mouseMoveEvent = self.canvas_mouse_move
        self.ui.canvas_area.mouseReleaseEvent = self.canvas_mouse_release
        self.ui.canvas_area.wheelEvent = self.canvas_wheel_event
        self.ui.canvas_area.paintEvent = self.paint_canvas
        
        # Set default to color mode (not pan mode)
        self.is_panning = True  # Set to true first so toggle_pan_mode will set it to false
        self.toggle_pan_mode()
        
        # Set tool to pencil by default
        self.current_tool = "pencil"
    
    def paint_canvas(self, event):
            """Paint method for QWidget-based canvas"""
            if not hasattr(self, 'canvas_pixmap'):
                return
                
            painter = QPainter(self.ui.canvas_area)
            
            # Vẽ nền cho canvas area
            background_brush = QBrush(QColor(245, 245, 245))
            painter.fillRect(self.ui.canvas_area.rect(), background_brush)
            
            # Sử dụng vị trí đã được tính toán để căn giữa canvas
            if hasattr(self, 'canvas_position_x') and hasattr(self, 'canvas_position_y') and hasattr(self, 'zoom_factor'):
                # Vẽ pixmap với zoom và căn giữa
                scaled_width = int(self.canvas_pixmap.width() * self.zoom_factor)
                scaled_height = int(self.canvas_pixmap.height() * self.zoom_factor)
                
                # Vẽ một khung nhỏ xung quanh canvas để dễ dàng phân biệt
                border_rect = QRect(
                    int(self.canvas_position_x - 1), 
                    int(self.canvas_position_y - 1), 
                    int(scaled_width + 2), 
                    int(scaled_height + 2)
                )
                painter.setPen(QPen(QColor(200, 200, 200), 1))
                painter.drawRect(border_rect)
                
                # Vẽ pixmap với kích thước đã được scale
                painter.drawPixmap(
                    QRect(int(self.canvas_position_x), int(self.canvas_position_y), int(scaled_width), int(scaled_height)),
                    self.canvas_pixmap,
                    QRect(0, 0, self.canvas_pixmap.width(), self.canvas_pixmap.height())
                )
                
                # Vẽ thông tin zoom ở góc
                zoom_text = f"{int(self.zoom_factor * 100)}%"
                painter.setPen(QPen(QColor(100, 100, 100)))
                painter.drawText(10, 20, zoom_text)
            else:
                # Vẽ bình thường nếu chưa có vị trí
                painter.drawPixmap(0, 0, self.canvas_pixmap)
                
            painter.end()
    
    def process_image(self):
            """Open a file dialog and process the selected image"""
            file_dialog = QFileDialog()
            file_path, _ = file_dialog.getOpenFileName(self, "Chọn ảnh", "", "Image Files (*.png *.jpg *.jpeg *.bmp)")
            
            if file_path:
                try:
                    # Reset toàn bộ dữ liệu trước khi tải ảnh mới
                    # Reset các biến theo dõi pixel
                    self.logic.painted_pixels = {}
                    self.logic.hidden_numbers = {}
                    self.logic.original_image = None
                    self.logic.last_pixelated_img = None
                    
                    # Reset các trạng thái hiển thị và bộ lọc
                    self.logic.is_grayscale = True
                    self.logic.show_numbers = True
                    self.logic.current_mood = "normal"
                    
                    # Reset điểm số và trạng thái thử thách
                    self.user_score = 0
                    self.correct_pixels = 0
                    self.challenge_mode = False
                    
                    # Reset thời gian tô màu
                    self.painting_start_time = None
                    self.is_timer_active = False
                    self.timer.stop()
                    self.statusBar().showMessage("Ảnh mới đã được tải. Bắt đầu tô màu để tính thời gian.")
                    
                    # Reset tiến độ tô màu
                    if hasattr(self, 'progress_bar'):
                        self.progress_bar.setValue(0)
                        self.colored_pixels = 0
                    
                    # Reset painted_pixels_buffer nếu có
                    if hasattr(self, 'painted_pixels_buffer'):
                        self.painted_pixels_buffer = []
                        
                    # Reset công cụ về mặc định
                    self.logic.current_tool = "pencil"
                    self.logic.brush_size = 2
                    
                    # Save image path to be able to reset later
                    self.last_loaded_image_path = file_path
                    
                    # Show mood dialog
                    mood_dialog = MoodDialog(self)
                    if mood_dialog.exec_() == QDialog.Accepted:
                        selected_mood = mood_dialog.get_selected_mood()
                    else:
                        selected_mood = "normal"  # Default to custom if dialog is cancelled
                    
                    # Load and process the image
                    image = Image.open(file_path)
                    # Store original image for later use
                    self.logic.original_image = image
                    
                    # Extract color palette with selected mood
                    self.logic.extract_palette(image, mood=selected_mood)
                    
                    # Pixelate the image with normal style
                    self.logic.last_pixelated_img = self.logic.pixelate_image(image, style="normal")
                    
                    # Display the pixelated image - không cần only_update_painted=True vì đây là lúc mới tải ảnh
                    # Khi tải ảnh mới, nên căn giữa canvas
                    # Thiết lập vị trí mặc định cho canvas ở giữa
                    self.zoom_factor = 1.0  # Reset zoom khi tải ảnh mới
                    h, w = self.logic.last_pixelated_img.shape[:2]
                    self.canvas_real_width = w
                    self.canvas_real_height = h
                    
                    # Tính vị trí để căn giữa canvas
                    self.canvas_position_x = max(0, (self.ui.canvas_area.width() - self.canvas_real_width) // 2)
                    self.canvas_position_y = max(0, (self.ui.canvas_area.height() - self.canvas_real_height) // 2)
                    
                    self.display_pixelated()
                    
                    # Update the color palette UI
                    self.update_palette_ui()
                    
                except Exception as e:
                    QMessageBox.critical(self, "Error", f"Failed to process image: {str(e)}")
        
    def paint_minimap(self, event):
        """Paint method for minimap widget"""
        if not hasattr(self, 'minimap_pixmap') or not hasattr(self, 'canvas_pixmap') or self.logic.last_pixelated_img is None:
            return
            
        painter = QPainter(self.minimap_area)
        
        # Fill background
        painter.fillRect(self.minimap_area.rect(), QColor(245, 245, 245))
        
        # Tính toán tỷ lệ thu nhỏ để vừa vặn với minimap
        minimap_width = self.minimap_area.width() - 10  # Để lại viền 5px mỗi bên
        minimap_height = self.minimap_area.height() - 10
        
        img_width = self.canvas_pixmap.width()
        img_height = self.canvas_pixmap.height()
        
        # Tính tỷ lệ thu nhỏ để vừa vặn với minimap
        scale_x = minimap_width / img_width if img_width > 0 else 1
        scale_y = minimap_height / img_height if img_height > 0 else 1
        scale = min(scale_x, scale_y)
        
        # Kích thước thu nhỏ của ảnh
        scaled_width = int(img_width * scale)
        scaled_height = int(img_height * scale)
        
        # Vị trí để căn giữa ảnh thu nhỏ trong minimap
        x_offset = (self.minimap_area.width() - scaled_width) // 2
        y_offset = (self.minimap_area.height() - scaled_height) // 2
        
        # Vẽ ảnh thu nhỏ
        painter.drawPixmap(
            QRect(x_offset, y_offset, scaled_width, scaled_height),
            self.canvas_pixmap,
            QRect(0, 0, img_width, img_height)
        )
        
        # Vẽ khung view hiển thị (viewport) để biết đang xem phần nào của ảnh
        if hasattr(self, 'canvas_position_x') and hasattr(self, 'canvas_position_y') and hasattr(self, 'zoom_factor'):
            # Kích thước viewport của canvas area
            view_width = self.ui.canvas_area.width()
            view_height = self.ui.canvas_area.height()
            
            # Vùng hiển thị thực tế trên ảnh gốc
            visible_x = -int(self.canvas_position_x / self.zoom_factor) if self.canvas_position_x < 0 else 0
            visible_y = -int(self.canvas_position_y / self.zoom_factor) if self.canvas_position_y < 0 else 0
            visible_width = min(int(view_width / self.zoom_factor), img_width - visible_x)
            visible_height = min(int(view_height / self.zoom_factor), img_height - visible_y)
            
            # Kích thước và vị trí viewport thu nhỏ trên minimap
            mini_visible_x = x_offset + int(visible_x * scale)
            mini_visible_y = y_offset + int(visible_y * scale)
            mini_visible_width = int(visible_width * scale)
            mini_visible_height = int(visible_height * scale)
            
            # Vẽ viewport với viền đỏ
            painter.setPen(QPen(QColor(255, 0, 0), 2))
            painter.drawRect(mini_visible_x, mini_visible_y, mini_visible_width, mini_visible_height)
        
        painter.end()
        
        # Cập nhật minimap khi canvas thay đổi
        self.update_minimap()
    
    def update_minimap(self):
        """Cập nhật minimap khi canvas thay đổi"""
        if hasattr(self, 'minimap_area'):
            self.minimap_area.update()
            
    def horizontal_scroll_changed(self, value):
        """Xử lý sự kiện khi thanh cuộn ngang thay đổi giá trị"""
        # Cập nhật vị trí canvas dựa trên giá trị thanh trượt
        if hasattr(self, 'canvas_position_x'):
            delta = value - self.horizontal_scroll_pos
            self.canvas_position_x -= delta * 5  # Nhân với 5 để di chuyển nhanh hơn
            self.horizontal_scroll_pos = value
            self.ui.canvas_area.update()
            self.update_minimap()
    
    def vertical_scroll_changed(self, value):
        """Xử lý sự kiện khi thanh cuộn dọc thay đổi giá trị"""
        # Cập nhật vị trí canvas dựa trên giá trị thanh trượt
        if hasattr(self, 'canvas_position_y'):
            delta = value - self.vertical_scroll_pos
            self.canvas_position_y -= delta * 5  # Nhân với 5 để di chuyển nhanh hơn
            self.vertical_scroll_pos = value
            self.ui.canvas_area.update()
            self.update_minimap()
            
    def minimap_mouse_press(self, event):
        """Xử lý sự kiện click chuột trên minimap để di chuyển viewport"""
        if not hasattr(self, 'canvas_pixmap') or self.logic.last_pixelated_img is None:
            return
            
        # Tính toán tỷ lệ thu nhỏ để vừa vặn với minimap
        minimap_width = self.minimap_area.width() - 10
        minimap_height = self.minimap_area.height() - 10
        
        img_width = self.canvas_pixmap.width()
        img_height = self.canvas_pixmap.height()
        
        scale_x = minimap_width / img_width if img_width > 0 else 1
        scale_y = minimap_height / img_height if img_height > 0 else 1
        scale = min(scale_x, scale_y)
        
        # Kích thước thu nhỏ của ảnh
        scaled_width = int(img_width * scale)
        scaled_height = int(img_height * scale)
        
        # Vị trí để căn giữa ảnh thu nhỏ trong minimap
        x_offset = (self.minimap_area.width() - scaled_width) // 2
        y_offset = (self.minimap_area.height() - scaled_height) // 2
        
        # Kiểm tra xem click có nằm trong vùng ảnh thu nhỏ không
        if (x_offset <= event.x() <= x_offset + scaled_width and
            y_offset <= event.y() <= y_offset + scaled_height):
            
            # Tính toán vị trí tương ứng trên ảnh gốc
            img_x = (event.x() - x_offset) / scale
            img_y = (event.y() - y_offset) / scale
            
            # Tính toán vị trí mới cho viewport
            view_width = self.ui.canvas_area.width()
            view_height = self.ui.canvas_area.height()
            
            # Tính vị trí trung tâm của viewport trên canvas
            canvas_center_x = img_x * self.zoom_factor
            canvas_center_y = img_y * self.zoom_factor
            
            # Tính vị trí mới để đặt viewport sao cho điểm click nằm giữa viewport
            new_position_x = view_width / 2 - canvas_center_x
            new_position_y = view_height / 2 - canvas_center_y
            
            # Cập nhật vị trí canvas
            self.canvas_position_x = int(new_position_x)
            self.canvas_position_y = int(new_position_y)
            
            # Cập nhật canvas và minimap
            self.ui.canvas_area.update()
            self.update_minimap()
    
    def display_pixelated(self, only_update_painted=False):
        """Display the pixelated image on the canvas
        
        Args:
            only_update_painted: Nếu True, chỉ cập nhật các pixel đã tô, không vẽ lại toàn bộ canvas
                                Tối ưu hiệu suất khi tô màu nhiều lần
        """
        if self.logic.last_pixelated_img is None:
            return
        
        # Cập nhật canvas_pixmap với hình ảnh đã xử lý
        h, w = self.logic.last_pixelated_img.shape[:2]
        
        # Cập nhật tổng số ô cho progress bar
        self.total_pixels = (w // self.logic.pixel_size) * (h // self.logic.pixel_size)
        
        # Tạo QPixmap mới với kích thước thích hợp
        self.canvas_pixmap = QPixmap(w, h)
        self.canvas_pixmap.fill(Qt.white)
        
        # Vẽ các pixel lên pixmap
        painter = QPainter(self.canvas_pixmap)
        painter.setRenderHint(QPainter.Antialiasing, False)
        
        for y in range(0, h, self.logic.pixel_size):
            for x in range(0, w, self.logic.pixel_size):
                # Lấy màu cho pixel này
                color = self.logic.last_pixelated_img[y, x]
                color_idx = np.argmin([np.sum((color - p)**2) for p in self.logic.palette])
                
                # Nếu pixel đã tô màu, dùng màu đã tô (luôn hiển thị màu thật, không áp dụng grayscale)
                grid_x, grid_y = x // self.logic.pixel_size, y // self.logic.pixel_size
                if (grid_x, grid_y) in self.logic.painted_pixels:
                    painted_color_idx = self.logic.painted_pixels[(grid_x, grid_y)]
                    display_color = self.logic.palette[painted_color_idx]
                else:
                    # Với pixel chưa tô, áp dụng grayscale nếu cần
                    if self.logic.is_grayscale:
                        display_color = self.logic.rgb_to_gray(self.logic.palette[color_idx])
                    else:
                        display_color = self.logic.palette[color_idx]
                
                # Vẽ hình chữ nhật pixel - đảm bảo tất cả đều là số nguyên
                painter.fillRect(
                    int(x), int(y), int(self.logic.pixel_size), int(self.logic.pixel_size),
                    QColor(*display_color)
                )
                
                # Vẽ số màu nếu cần
                grid_x, grid_y = x // self.logic.pixel_size, y // self.logic.pixel_size
                should_show_number = self.logic.show_numbers and not self.logic.hidden_numbers.get((grid_x, grid_y), False)
                
                if should_show_number:
                    luminance = 0.299 * display_color[0] + 0.587 * display_color[1] + 0.114 * display_color[2]
                    text_color = Qt.white if luminance < 128 else Qt.black
                    painter.setPen(text_color)
                    # Sử dụng font mặc định với kích thước tỷ lệ với ô pixel
                    font = painter.font()
                    # Đảm bảo font size luôn bằng 1/4 của kích thước pixel, nhưng không nhỏ hơn 4
                    font_size = max(4, self.logic.pixel_size // 4)
                    font.setPointSize(font_size)
                    painter.setFont(font)
                    
                    # Lấy kích thước text để có thể căn giữa text trong ô pixel
                    text = str(color_idx + 1)
                    font_metrics = painter.fontMetrics()
                    text_width = font_metrics.horizontalAdvance(text)
                    text_height = font_metrics.height()
                    
                    # Vẽ text vào chính giữa ô pixel
                    painter.drawText(
                        int(x + (self.logic.pixel_size - text_width) / 2),
                        int(y + (self.logic.pixel_size + text_height) / 2 - font_metrics.descent()),
                        text
                    )
        
        painter.end()
        
        # Lưu kích thước thật của canvas để tính toán căn giữa
        self.canvas_real_width = w
        self.canvas_real_height = h
        
        # Tính toán để căn canvas chính giữa và vừa với khung
        # Chỉ cập nhật vị trí nếu không có thao tác zoom/pan trước đó hoặc đây là lần đầu hiển thị
        if not hasattr(self, 'canvas_position_x') or not hasattr(self, 'canvas_position_y') or only_update_painted == False:
            # Tính toán tỷ lệ zoom để vừa vặn với khung (fit)
            if self.ui.canvas_area.width() > 0 and self.ui.canvas_area.height() > 0:
                scale_x = self.ui.canvas_area.width() / w
                scale_y = self.ui.canvas_area.height() / h
                
                # Sử dụng tỷ lệ nhỏ hơn để đảm bảo toàn bộ hình ảnh hiển thị trong khung
                if not hasattr(self, 'auto_fit_done') and False:  # Tạm thời tắt auto fit để người dùng có thể kiểm soát
                    self.zoom_factor = min(scale_x, scale_y) * 0.9  # Giảm một chút để có viền
                    self.auto_fit_done = True
            
            # Căn giữa canvas trong widget area
            if hasattr(self, 'zoom_factor') and self.zoom_factor != 1.0:
                # Nếu có zoom, tính toán vị trí với kích thước đã được zoom
                w_zoomed = w * self.zoom_factor
                h_zoomed = h * self.zoom_factor
                self.canvas_position_x = max(0, (self.ui.canvas_area.width() - w_zoomed) // 2)
                self.canvas_position_y = max(0, (self.ui.canvas_area.height() - h_zoomed) // 2)
            else:
                # Không có zoom, sử dụng kích thước gốc và căn giữa
                self.canvas_position_x = max(0, (self.ui.canvas_area.width() - w) // 2)
                self.canvas_position_y = max(0, (self.ui.canvas_area.height() - h) // 2)
        
        # Cập nhật canvas
        self.ui.canvas_area.update()
        
        # Cập nhật minimap
        self.update_minimap()
    def paint_pixel_at(self, x, y):
            """Paint a pixel at the given coordinates with the selected color"""
            if self.logic.last_pixelated_img is None or self.current_selected_color_idx is None:
                return
            
            # Calculate the grid position
            grid_width = len(self.pixel_grid[0]) if self.pixel_grid and self.pixel_grid[0] else 0
            grid_height = len(self.pixel_grid)
            
            grid_x = int(x // self.logic.pixel_size)
            grid_y = int(y // self.logic.pixel_size)
            
            # Check if the position is within the grid
            if 0 <= grid_y < grid_height and 0 <= grid_x < grid_width:
                rect, text, old_color_idx = self.pixel_grid[grid_y][grid_x]
                
                # Always update even if colors are the same
                # History removed
                
                # Update the rectangle color index
                rect.setData(0, self.current_selected_color_idx)
                rect.setData(Qt.UserRole, "freshly_painted")  # Mark as freshly painted
                
                # Update the logic's painted pixels dict to track painted pixels
                self.logic.painted_pixels[(grid_x, grid_y)] = self.current_selected_color_idx
                
                # Update color - always use color, never grayscale for painted pixels
                display_color = self.logic.palette[self.current_selected_color_idx]
                rect.setBrush(QBrush(QColor(*display_color)))
                
                # Lưu trữ thông tin ban đầu của pixel
                original_color_idx = rect.data(100) if rect.data(100) is not None else old_color_idx
                
                # 1. Nếu tô đúng màu với số gốc của ô thì xóa số
                if self.current_selected_color_idx == original_color_idx:
                    # Xóa số nếu tô đúng với số hiển thị ban đầu của ô
                    if text:
                        self.scene.removeItem(text)
                        text = None
                    # Lưu thông tin index màu gốc vào rect để có thể phục hồi khi cần
                    rect.setData(100, original_color_idx)
                    self.pixel_grid[grid_y][grid_x] = (rect, None, self.current_selected_color_idx)
                    # Cập nhật hidden_numbers trong logic
                    self.logic.hidden_numbers[(grid_x, grid_y)] = True
                # 2. Nếu tô màu khác với số gốc của ô và ô đã bị xóa số trước đó, hiển thị lại số
                elif text is None and self.logic.show_numbers and self.current_selected_color_idx != original_color_idx:
                    # Nếu ô đã bị xóa số (do tô đúng trước đó) và giờ tô màu khác, hiển thị lại số
                    original_idx = rect.data(100)  # Lấy index màu gốc đã lưu
                    
                    # Tạo lại text với số ban đầu
                    text = self.scene.addText(str(original_idx + 1))
                    font = QtGui.QFont()  # Sử dụng font mặc định
                    # Tính toán font size dựa trên kích thước pixel, đảm bảo vừa vặn với ô
                    # Đảm bảo font size luôn bằng 1/4 của kích thước pixel, nhưng không nhỏ hơn 4
                    font_size = max(4, self.logic.pixel_size // 4)
                    font.setPointSize(font_size)
                    text.setFont(font)
                    # Debugging removed - no logger available
                    
                    # Điều chỉnh màu text dựa trên độ sáng nền
                    luminance = 0.299 * display_color[0] + 0.587 * display_color[1] + 0.114 * display_color[2]
                    text_color = Qt.white if luminance < 128 else Qt.black
                    text.setDefaultTextColor(text_color)
                    
                    # Đặt vị trí text vào giữa ô
                    pixel_x = grid_x * self.logic.pixel_size
                    pixel_y = grid_y * self.logic.pixel_size
                    text.setPos(pixel_x + self.logic.pixel_size // 2 - text.boundingRect().width() // 2,
                            pixel_y + self.logic.pixel_size // 2 - text.boundingRect().height() // 2)
                    
                    self.pixel_grid[grid_y][grid_x] = (rect, text, self.current_selected_color_idx)
                    
                    # Cập nhật hidden_numbers trong logic để biết số này đã được hiển thị lại
                    self.logic.hidden_numbers[(grid_x, grid_y)] = False
                # 3. Nếu tô màu khác và ô vẫn có số (chưa xóa trước đó), kiểm tra màu gốc để quyết định xóa hoặc cập nhật
                elif text and self.logic.show_numbers:
                    # Lưu lại thông tin màu gốc nếu chưa có
                    if rect.data(100) is None:
                        rect.setData(100, old_color_idx)
                    
                    # Lấy index màu gốc
                    original_idx = rect.data(100)
                    
                    # Kiểm tra xem màu hiện tại có khớp với màu gốc không
                    if self.current_selected_color_idx == original_idx:
                        # Nếu màu mới trùng với màu gốc, XÓA số
                        self.logic.hidden_numbers[(grid_x, grid_y)] = True
                        # Xóa text khỏi scene
                        self.scene.removeItem(text)
                        # Cập nhật pixel_grid để không còn text nữa
                        self.pixel_grid[grid_y][grid_x] = (rect, None, self.current_selected_color_idx)
                        
                        # Cập nhật ảnh
                        h, w = self.logic.last_pixelated_img.shape[:2]
                        if grid_y * self.logic.pixel_size < h and grid_x * self.logic.pixel_size < w:
                            pixel_range_y = slice(grid_y * self.logic.pixel_size, 
                                                min((grid_y + 1) * self.logic.pixel_size, h))
                            pixel_range_x = slice(grid_x * self.logic.pixel_size, 
                                                min((grid_x + 1) * self.logic.pixel_size, w))
                            self.logic.last_pixelated_img[pixel_range_y, pixel_range_x] = self.logic.palette[self.current_selected_color_idx]
                    else:
                        # Nếu màu mới vẫn khác màu gốc, cập nhật màu nền và màu chữ
                        self.logic.hidden_numbers[(grid_x, grid_y)] = False
                        
                        # Điều chỉnh màu text dựa trên độ sáng nền mới
                        luminance = 0.299 * display_color[0] + 0.587 * display_color[1] + 0.114 * display_color[2]
                        text_color = Qt.white if luminance < 128 else Qt.black
                        text.setDefaultTextColor(text_color)
                        
                        # Cập nhật pixel_grid với text hiện tại
                        self.pixel_grid[grid_y][grid_x] = (rect, text, self.current_selected_color_idx)
                        
                        # Cập nhật ảnh
                        h, w = self.logic.last_pixelated_img.shape[:2]
                        if grid_y * self.logic.pixel_size < h and grid_x * self.logic.pixel_size < w:
                            pixel_range_y = slice(grid_y * self.logic.pixel_size, 
                                                min((grid_y + 1) * self.logic.pixel_size, h))
                            pixel_range_x = slice(grid_x * self.logic.pixel_size, 
                                                min((grid_x + 1) * self.logic.pixel_size, w))
                            self.logic.last_pixelated_img[pixel_range_y, pixel_range_x] = self.logic.palette[self.current_selected_color_idx]
                    # Không cần cập nhật ảnh ở đây vì đã được cập nhật trong các nhánh else/if
        
    
    def update_palette_ui(self):
            """Update the color palette UI based on the current palette"""
            # Clear any existing palette widgets
            for label in self.palette_labels:
                label.setParent(None)
            self.palette_labels = []
            
            # Get the container widget for palette
            container = self.ui.palette_layout
            
            # Xóa layout cũ nếu có
            if container.layout():
                # Xóa tất cả các items trong layout
                while container.layout().count():
                    item = container.layout().takeAt(0)
                    if item.widget():
                        item.widget().deleteLater()
                
                # Trong PyQt, không thể đặt layout = None
                # Thay vào đó, tạo một widget mới để thay thế
                old_layout = container.layout()
                
                # Xóa các widget con
                for i in reversed(range(container.layout().count())): 
                    widget = container.layout().itemAt(i).widget()
                    if widget:
                        widget.setParent(None)
                
                # Xóa layout cũ
                QtWidgets.QWidget().setLayout(old_layout)
            
            # Create a horizontal layout for palette colors
            layout = QtWidgets.QHBoxLayout(container)
            layout.setContentsMargins(5, 5, 5, 5)
            layout.setSpacing(5)
            
            # Add color swatches to palette
            for idx, color in enumerate(self.logic.palette):
                # Create a frame for the color swatch
                color_frame = QtWidgets.QFrame()
                color_frame.setFixedSize(30, 30)
                color_frame.setStyleSheet(f"background-color: rgb({color[0]}, {color[1]}, {color[2]}); border: 1px solid black;")
                color_frame.mousePressEvent = lambda event, i=idx: self.select_color(i)
                
                # Add a number label if show_numbers is enabled
                if self.logic.show_numbers:
                    number_label = QtWidgets.QLabel(str(idx + 1))
                    number_label.setAlignment(Qt.AlignCenter)
                    
                    # Tính độ sáng để quyết định màu chữ
                    brightness = sum(color) / 3
                    text_color = "white" if brightness < 128 else "black"
                    number_label.setStyleSheet(f"color: {text_color}; background: transparent; border: none;")
                    
                    # Create layout for the color swatch to position the number
                    swatch_layout = QtWidgets.QVBoxLayout(color_frame)
                    swatch_layout.setContentsMargins(0, 0, 0, 0)
                    swatch_layout.addWidget(number_label)
                
                layout.addWidget(color_frame)
                self.palette_labels.append(color_frame)
            
            # Add stretch to keep palette centered
            layout.addStretch()
            
            # Select the first color by default if not already selected
            if self.current_selected_color_idx is None and self.palette_labels:
                self.select_color(0)
    def select_color(self, idx):
        """Handle color selection from palette"""
        # Update current selected color
        self.current_selected_color_idx = idx
        
        # Update palette UI to highlight selected color
        for i, label in enumerate(self.palette_labels):
            color = self.logic.palette[i]
            if i == idx:
                # Add a thicker white border to the selected color
                label.setStyleSheet(f"background-color: rgb({color[0]}, {color[1]}, {color[2]}); border: 3px solid white;")
            else:
                # Regular border for non-selected colors
                label.setStyleSheet(f"background-color: rgb({color[0]}, {color[1]}, {color[2]}); border: 1px solid black;")
        
        # If in eyedropper mode, switch back to pencil after selecting a color
        if self.current_tool == "eyedropper":
            self.set_tool("pencil")
            # Also update tool buttons to show pencil as selected
            self.ui.tool_pencil.setChecked(True)
        
        # Highlight matching pixels on the canvas
        self.highlight_matching_pixels()
    
    def highlight_matching_pixels(self):
        """Highlight pixels that match the currently selected color"""
        # Cập nhật canvas_pixmap với hình ảnh và highlight
        if self.logic.last_pixelated_img is None or self.current_selected_color_idx is None:
            return
            
        # Vẽ lại canvas với highlight nhưng giữ nguyên vị trí
        # Sử dụng only_update_painted=True để không mất vị trí chọn màu
        self.display_pixelated(only_update_painted=True)
        
        # Vẽ viền sáng cho các ô pixel có cùng màu với màu được chọn
        h, w = self.logic.last_pixelated_img.shape[:2]
        
        # Tạo QPainter để vẽ lên canvas_pixmap
        painter = QPainter(self.canvas_pixmap)
        painter.setRenderHint(QPainter.Antialiasing, False)
        
        for y in range(0, h, self.logic.pixel_size):
            for x in range(0, w, self.logic.pixel_size):
                grid_x, grid_y = x // self.logic.pixel_size, y // self.logic.pixel_size
                
                # Kiểm tra xem pixel này có cùng màu với màu đã chọn không
                color_idx = None
                
                # Nếu pixel đã tô màu, lấy màu đã tô
                if (grid_x, grid_y) in self.logic.painted_pixels:
                    color_idx = self.logic.painted_pixels[(grid_x, grid_y)]
                else:
                    # Nếu chưa tô, lấy màu gốc
                    color = self.logic.last_pixelated_img[y, x]
                    color_idx = np.argmin([np.sum((color - p)**2) for p in self.logic.palette])
                
                # Nếu pixel có cùng màu với màu đã chọn, vẽ viền sáng
                if color_idx == self.current_selected_color_idx:
                    # Vẽ viền trắng cho pixel
                    painter.setPen(QPen(Qt.white, 2))
                    painter.drawRect(x, y, self.logic.pixel_size, self.logic.pixel_size)
        
        painter.end()
        
        # Cập nhật canvas_area để hiển thị thay đổi
        self.ui.canvas_area.update()
        
    def highlight_same_color_pixels(self):
        """Highlight all pixels of the same color as the selected color (for QGraphicsScene-based canvas)"""
        if self.logic.last_pixelated_img is None or self.current_selected_color_idx is None or not self.pixel_grid:
            return
        
        # Loop through all pixels in the grid
        for row in self.pixel_grid:
            for rect, _, color_idx in row:
                # If the pixel has the same color as the selected one, highlight it
                if color_idx == self.current_selected_color_idx:
                    rect.setPen(QPen(Qt.white, 1))
                else:
                    rect.setPen(QtGui.QPen(Qt.NoPen))
    

    def add_custom_color(self):
        """Open color picker and add custom color to palette"""
        color = QColorDialog.getColor()
        if color.isValid():
            rgb = (color.red(), color.green(), color.blue())
            
            # Kiểm tra nếu palette là numpy array
            if isinstance(self.logic.palette, np.ndarray):
                # Chuyển từ numpy array sang list
                palette_list = self.logic.palette.tolist()
                palette_list.append(rgb)
                # Chuyển lại thành numpy array
                self.logic.palette = np.array(palette_list)
            else:
                # Nếu là list thông thường
                self.logic.palette.append(rgb)
                
            self.update_palette_ui()
            self.select_color(len(self.logic.palette) - 1)
    
    def toggle_grayscale(self):
        """Toggle between grayscale and color mode"""
        self.logic.toggle_grayscale()
        # Sử dụng only_update_painted=True để giữ nguyên vị trí canvas
        self.display_pixelated(only_update_painted=True)
    
    def toggle_numbers(self):
        """Toggle showing numbers in pixels and in palette"""
        self.logic.toggle_numbers()
        # Sử dụng only_update_painted=True để giữ nguyên vị trí canvas
        self.display_pixelated(only_update_painted=True)
        self.update_palette_ui()
  
    def reset_canvas(self):
        """Reset canvas to original state like when the image was just imported (grayscale and numbered)"""
        print("Reset canvas được gọi")
        if hasattr(self, 'last_loaded_image_path') and self.logic.last_pixelated_img is not None:
            # Clear painted pixels
            self.logic.painted_pixels = {}
            
            # Clear hidden numbers - quan trọng để hiển thị lại tất cả các số
            self.logic.hidden_numbers = {}
            
            # Đảm bảo grayscale và show_numbers được bật
            old_grayscale = self.logic.is_grayscale
            old_show_numbers = self.logic.show_numbers
            
            self.logic.is_grayscale = True
            self.logic.show_numbers = True
            
            # Reset thời gian tô màu
            self.painting_start_time = None
            self.is_timer_active = False
            self.timer.stop()
            self.statusBar().showMessage("Canvas đã được reset. Bắt đầu tô màu để tính thời gian mới.")
            
            print(f"Khôi phục trạng thái: grayscale={self.logic.is_grayscale}, show_numbers={self.logic.show_numbers}")
            print(f"Trạng thái trước đó: grayscale={old_grayscale}, show_numbers={old_show_numbers}")
            
            # Nếu có ảnh gốc, tạo lại ảnh pixelated từ đầu
            if hasattr(self.logic, 'original_image') and self.logic.original_image is not None:
                print("Tạo lại ảnh pixel art từ ảnh gốc")
                self.logic.last_pixelated_img = self.logic.pixelate_image(self.logic.original_image)
            else:
                print("Không có ảnh gốc để tạo lại")
            
            # Reset history removed
            print("Reset completed")
            
            # Redisplay the pixelated image - sử dụng False để đảm bảo vẽ lại toàn bộ canvas
            self.display_pixelated(only_update_painted=False)
            
            # Cập nhật UI để phản ánh trạng thái hiện tại
            self.update_palette_ui()
            
            # Cập nhật trạng thái của các nút toggle tương ứng nếu có
            if hasattr(self.ui, 'btn_toggle_grayscale'):
                self.ui.btn_toggle_grayscale.setChecked(True)
                
            if hasattr(self.ui, 'btn_toggle_numbers'):
                self.ui.btn_toggle_numbers.setChecked(True)
            
            # History đã được reset ở trên, không cần thực hiện lại
    
    def download_image(self):
        """Save the current image to file"""
        if self.logic.last_pixelated_img is None:
            QMessageBox.warning(self, "Warning", "No image to save. Please process an image first.")
            return
        
        # Bỏ dialog chọn style, sử dụng trực tiếp
        
        # Get save file path
        file_dialog = QFileDialog()
        file_path, _ = file_dialog.getSaveFileName(self, "Save Image", "", "PNG Files (*.png);;JPEG Files (*.jpg);;All Files (*)")
        
        if file_path:
            try:
                # Lưu ảnh với trạng thái hiện tại, không áp dụng style
                self.logic.save_image(file_path)
                QMessageBox.information(self, "Success", "Image saved successfully!")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to save image: {str(e)}")
    
    def save_project(self):
            """Save the current project to library"""
            if self.logic.last_pixelated_img is None:
                QMessageBox.warning(self, "Warning", "No project to save. Please process an image first.")
                return
            
            # Show dialog to input project name
            dialog = SaveProjectDialog(self)
            if dialog.exec_() == QDialog.Accepted:
                project_name = dialog.get_project_name()
                
                try:
                    # Save project to file
                    self.logic.save_project(project_name)
                    QMessageBox.information(self, "Success", f"Project '{project_name}' saved successfully!")
                except Exception as e:
                    QMessageBox.critical(self, "Error", f"Failed to save project: {str(e)}")
        
    def show_library(self):
        """Show the project library dialog"""
        library = LibraryDialog(self, self.logic)
        library.exec_()
    
    def show_help(self):
        """Show the help dialog"""
        help_dialog = HelpDialog(self)
        help_dialog.exec_()
        
    def closeEvent(self, event):
        """Handle application close event
        Show confirmation dialog if the user hasn't saved the current state
        """
        # Kiểm tra có ảnh đang xử lý không
        if self.logic.last_pixelated_img is not None:
            # Kiểm tra xem người dùng đã thay đổi gì chưa (tô màu, vẽ, v.v.)
            # Có thể thêm biến theo dõi thay đổi sau này
            
            # Hiển thị hộp thoại xác nhận
            reply = QMessageBox.question(
                self, 
                "Xác nhận thoát", 
                "Bạn có muốn lưu tác phẩm này vào thư viện?",
                QMessageBox.Yes | QMessageBox.No, 
                QMessageBox.Yes
            )
            
            if reply == QMessageBox.Yes:
                # Lưu dự án vào thư viện
                self.save_project()
                # Tiếp tục sự kiện thoát
                event.accept()
            else:
                # Không lưu, tiếp tục thoát
                event.accept()
        else:
            # Không có dự án đang mở, tiếp tục thoát
            event.accept()
    
    def set_tool(self, tool):
        """Set the current drawing tool"""
        self.current_tool = tool
        
        # Update cursor based on selected tool
        if tool == "eyedropper":
            self.ui.canvas_area.setCursor(Qt.CrossCursor)
        elif tool in ["pencil", "brush"]:
            self.ui.canvas_area.setCursor(Qt.ArrowCursor)
        elif tool == "bucket":
            self.ui.canvas_area.setCursor(Qt.PointingHandCursor)
    

    def canvas_mouse_press(self, event):
            """Handle mouse press events on canvas"""
            if self.logic.last_pixelated_img is None:
                return
                
            self.is_painting = True
            
            # Get pixel coordinates from mouse position
            x = event.x()
            y = event.y()
            
            # Handle action based on current tool or special keys
            if self.is_panning or event.modifiers() & Qt.AltModifier:
                # Pan mode - grab canvas for panning
                self.last_pan_point = event.pos()
                self.ui.canvas_area.setCursor(Qt.ClosedHandCursor)
                # Save temporary panning state if Alt key is pressed
                if event.modifiers() & Qt.AltModifier and not self.is_panning:
                    self.temp_panning = True
            else:
                # Drawing mode - perform action based on current tool
                # Đảm bảo tính toán chính xác vị trí với zoom và pan
                if hasattr(self, 'canvas_position_x') and hasattr(self, 'canvas_position_y'):
                    # Chuyển từ tọa độ chuột sang tọa độ thực của hình ảnh
                    adjusted_x = int((x - self.canvas_position_x) / self.zoom_factor)
                    adjusted_y = int((y - self.canvas_position_y) / self.zoom_factor)
                    
                    # Gọi hàm áp dụng công cụ - việc kiểm tra giới hạn được xử lý bên trong hàm
                    self.apply_tool_at_position(adjusted_x, adjusted_y, event.buttons())
                else:
                    # Nếu không có thông tin vị trí, sử dụng tọa độ gốc
                    self.apply_tool_at_position(x, y, event.buttons())
        
    def canvas_mouse_move(self, event):
            """Handle mouse move events on canvas"""
            if not self.is_painting or self.logic.last_pixelated_img is None:
                return
                
            # Get pixel coordinates from mouse position
            x = event.x()
            y = event.y()
            
            # Handle action based on current mode
            if self.is_panning or hasattr(self, 'temp_panning'):
                # Pan mode - calculate delta and move canvas
                delta = event.pos() - self.last_pan_point
                self.last_pan_point = event.pos()
                
                # Implement panning logic for QWidget-based canvas
                if hasattr(self, 'canvas_position_x') and hasattr(self, 'canvas_position_y'):
                    # Cập nhật vị trí canvas dựa trên sự di chuyển của chuột
                    self.canvas_position_x += delta.x()
                    self.canvas_position_y += delta.y()
                    
                    # Đảm bảo canvas không bị đẩy quá xa khỏi màn hình
                    if hasattr(self, 'canvas_real_width') and hasattr(self, 'canvas_real_height'):
                        # Tính kích thước thực với zoom
                        real_w = self.canvas_real_width * self.zoom_factor
                        real_h = self.canvas_real_height * self.zoom_factor
                        
                        # Giới hạn panning để luôn có ít nhất một phần canvas hiển thị
                        max_x_pan = self.ui.canvas_area.width()
                        max_y_pan = self.ui.canvas_area.height()
                        
                        # Đảm bảo canvas không bị đẩy quá xa khỏi màn hình
                        if self.canvas_position_x > max_x_pan:
                            self.canvas_position_x = max_x_pan  
                        if self.canvas_position_y > max_y_pan:
                            self.canvas_position_y = max_y_pan
                            
                        # Đảm bảo canvas không bị đẩy hoàn toàn ra khỏi màn hình phía trái/trên
                        if self.canvas_position_x + real_w < 0:
                            self.canvas_position_x = -real_w + 10  # Để lại ít nhất 10px hiển thị
                        if self.canvas_position_y + real_h < 0:
                            self.canvas_position_y = -real_h + 10  # Để lại ít nhất 10px hiển thị
                    
                    # Cập nhật canvas
                    self.ui.canvas_area.update()
            else:
                # Drawing mode - apply tool với tọa độ đã điều chỉnh
                if hasattr(self, 'canvas_position_x') and hasattr(self, 'canvas_position_y'):
                    # Chuyển từ tọa độ chuột sang tọa độ thực của hình ảnh
                    adjusted_x = int((x - self.canvas_position_x) / self.zoom_factor)
                    adjusted_y = int((y - self.canvas_position_y) / self.zoom_factor)
                    
                    # Lưu vị trí chuột lần trước (nếu có)
                    if not hasattr(self, 'last_mouse_pos'):
                        self.last_mouse_pos = (adjusted_x, adjusted_y)
                    
                    # Tính toán đường thẳng giữa vị trí chuột hiện tại và vị trí trước đó
                    # để lấp đầy khoảng cách giữa hai vị trí
                    self.interpolate_and_paint(self.last_mouse_pos[0], self.last_mouse_pos[1],
                                              adjusted_x, adjusted_y, event.buttons())
                    
                    # Cập nhật vị trí chuột cuối cùng
                    self.last_mouse_pos = (adjusted_x, adjusted_y)
                else:
                    # Trường hợp không có thuộc tính position, sử dụng tọa độ gốc
                    if not hasattr(self, 'last_mouse_pos'):
                        self.last_mouse_pos = (x, y)
                    
                    # Tính toán đường thẳng giữa vị trí chuột hiện tại và vị trí trước đó
                    self.interpolate_and_paint(self.last_mouse_pos[0], self.last_mouse_pos[1],
                                              x, y, event.buttons())
                    
                    # Cập nhật vị trí chuột cuối cùng
                    self.last_mouse_pos = (x, y)
        
    def canvas_mouse_release(self, event):
            """Handle mouse release events on canvas"""
            self.is_painting = False
            
            # Xóa vị trí chuột lần cuối để bắt đầu lại ở lần vẽ tiếp theo
            if hasattr(self, 'last_mouse_pos'):
                delattr(self, 'last_mouse_pos')
            
            # Khôi phục sau khi dùng Alt+kéo để di chuyển canvas tạm thời
            if hasattr(self, 'temp_panning'):
                delattr(self, 'temp_panning')
                # Khôi phục con trỏ chuột về trạng thái ban đầu
                if not self.is_panning:
                    # Đặt lại con trỏ dựa vào công cụ hiện tại
                    if self.current_tool == "eyedropper":
                        self.ui.canvas_area.setCursor(Qt.CrossCursor)
                    elif self.current_tool in ["pencil", "brush"]:
                        self.ui.canvas_area.setCursor(Qt.ArrowCursor)
                    elif self.current_tool == "bucket":
                        self.ui.canvas_area.setCursor(Qt.PointingHandCursor)
            # Xử lý chuột thả ra trong chế độ panning bình thường
            elif self.is_panning:
                self.ui.canvas_area.setCursor(Qt.OpenHandCursor)
    
    def canvas_wheel_event(self, event):
            """Handle mouse wheel events for zooming"""
            # Ngăn chặn sự kiện mặc định (cuộn dọc) và chỉ xử lý cho zoom
            event.accept()
            
            # Lấy vị trí chuột hiện tại để zoom vào điểm đó
            mouse_pos = event.pos()
            delta = event.angleDelta().y()
            
            # Khởi tạo vị trí tương đối mặc định (giữa)
            rel_x = 0.5
            rel_y = 0.5
            
            # Lưu lại vị trí chuột tương đối so với canvas trước khi zoom
            if hasattr(self, 'canvas_position_x') and hasattr(self, 'canvas_position_y') and hasattr(self, 'canvas_real_width'):
                # Kiểm tra xem chuột có đang trong canvas không
                in_canvas_area = (
                    self.canvas_position_x <= mouse_pos.x() <= self.canvas_position_x + self.canvas_real_width * self.zoom_factor and
                    self.canvas_position_y <= mouse_pos.y() <= self.canvas_position_y + self.canvas_real_height * self.zoom_factor
                )
                
                if in_canvas_area:
                    # Tính toán vị trí tương đối trong canvas [0.0 - 1.0]
                    rel_x = (mouse_pos.x() - self.canvas_position_x) / (self.canvas_real_width * self.zoom_factor)
                    rel_y = (mouse_pos.y() - self.canvas_position_y) / (self.canvas_real_height * self.zoom_factor)
                # Nếu chuột không trong canvas, đã có giá trị mặc định (0.5, 0.5)
            # Nếu chưa có vị trí canvas, đã có giá trị mặc định (0.5, 0.5)
            
            # Thay đổi mức zoom
            old_zoom = self.zoom_factor
            if delta > 0:
                # Zoom in - tăng hệ số zoom
                self.zoom_factor *= 1.2
                # Giới hạn zoom tối đa
                self.zoom_factor = min(self.zoom_factor, 10.0)
            else:
                # Zoom out - giảm hệ số zoom
                self.zoom_factor /= 1.2
                # Giới hạn zoom tối thiểu
                self.zoom_factor = max(self.zoom_factor, 0.1)
            
            # Tính toán vị trí mới của canvas sau khi zoom để giữ nguyên điểm dưới con trỏ
            if hasattr(self, 'canvas_real_width') and hasattr(self, 'canvas_real_height'):
                # Tính kích thước mới sau khi zoom
                new_width = self.canvas_real_width * self.zoom_factor
                new_height = self.canvas_real_height * self.zoom_factor
                
                # Tính vị trí mới cho canvas để giữ điểm dưới chuột cố định
                # Mặc định giả định chuột ở ngoài canvas
                in_canvas_area = False
                
                # Kiểm tra xem chuột có đang trong canvas không
                if hasattr(self, 'canvas_position_x') and hasattr(self, 'canvas_position_y'):
                    in_canvas_area = (
                        self.canvas_position_x <= mouse_pos.x() <= self.canvas_position_x + self.canvas_real_width * self.zoom_factor and
                        self.canvas_position_y <= mouse_pos.y() <= self.canvas_position_y + self.canvas_real_height * self.zoom_factor
                    )
                
                if in_canvas_area:
                    # Chỉ dùng vị trí tương đối khi chuột thực sự ở trong canvas
                    new_x = mouse_pos.x() - rel_x * new_width
                    new_y = mouse_pos.y() - rel_y * new_height
                else:
                    # Nếu chuột không ở trong canvas, chỉ thay đổi tỷ lệ từ vị trí hiện tại
                    current_center_x = self.canvas_position_x + (self.canvas_real_width * old_zoom) / 2
                    current_center_y = self.canvas_position_y + (self.canvas_real_height * old_zoom) / 2
                    new_x = current_center_x - new_width / 2
                    new_y = current_center_y - new_height / 2
                
                # Đảm bảo các giá trị đều là int để tránh lỗi QRect
                self.canvas_position_x = int(new_x)
                self.canvas_position_y = int(new_y)
                
                # Đảm bảo canvas không bị đẩy quá xa khỏi màn hình
                max_x_pan = self.ui.canvas_area.width()
                max_y_pan = self.ui.canvas_area.height()
                
                # Giới hạn vị trí để canvas luôn có phần hiển thị trên màn hình
                if self.canvas_position_x > max_x_pan:
                    self.canvas_position_x = max_x_pan
                if self.canvas_position_y > max_y_pan:
                    self.canvas_position_y = max_y_pan
                
                if self.canvas_position_x + new_width < 0:
                    self.canvas_position_x = int(-new_width + 10)  # Để lại ít nhất 10px hiển thị
                if self.canvas_position_y + new_height < 0:
                    self.canvas_position_y = int(-new_height + 10)  # Để lại ít nhất 10px hiển thị
            
            # Cập nhật canvas
            self.ui.canvas_area.update()
        
    def update_painting_time(self):
        """Cập nhật và hiển thị thời gian tô màu"""
        if self.painting_start_time:
            elapsed_time = time.time() - self.painting_start_time
            elapsed_td = timedelta(seconds=int(elapsed_time))
            time_str = str(elapsed_td)
            self.statusBar().showMessage(f"Thời gian tô màu: {time_str}")
            
            # Cập nhật tiến độ tô màu trong progress bar
            if hasattr(self, 'progress_bar') and hasattr(self, 'total_pixels') and self.total_pixels > 0:
                colored_count = len(self.logic.painted_pixels)
                self.progress_bar.setMaximum(self.total_pixels)
                self.progress_bar.setValue(colored_count)
    
    def start_painting_timer(self):
        """Bắt đầu đếm thời gian tô màu"""
        # Chỉ bắt đầu timer nếu chưa có thời gian bắt đầu
        if not self.painting_start_time:
            self.painting_start_time = time.time()
            self.is_timer_active = True
            self.timer.start()
            self.statusBar().showMessage("Thời gian tô màu: 0:00:00")
    
    def apply_tool_at_position(self, x, y, buttons):
        """Apply the current tool at the given coordinates"""
        if self.logic.last_pixelated_img is None:
            return
            
        # Đối với công cụ eyedropper, không cần kiểm tra current_selected_color_idx
        if self.current_tool != "eyedropper" and self.current_selected_color_idx is None:
            return
            
        # Bắt đầu đếm thời gian khi người dùng tô màu đầu tiên
        if self.current_tool in ["pencil", "brush", "bucket"]:
            self.start_painting_timer()
            
        # Cập nhật thanh tiến độ nếu tool là tô màu
        if self.current_tool in ["pencil", "brush", "bucket"] and hasattr(self, 'progress_bar'):
            if hasattr(self, 'total_pixels') and self.total_pixels > 0:
                colored_count = len(self.logic.painted_pixels)
                self.progress_bar.setMaximum(self.total_pixels)
                self.progress_bar.setValue(colored_count)
            
        # Convert pixel coordinates to grid coordinates
        h, w = self.logic.last_pixelated_img.shape[:2]
        if x < 0 or y < 0 or x >= w or y >= h:
            return  # Out of bounds
            
        # Tính toán grid_x và grid_y chính xác
        grid_x = x // self.logic.pixel_size
        grid_y = y // self.logic.pixel_size
        
        # Apply selected tool
        if self.current_tool == "eyedropper":
            # Gọi trực tiếp với tọa độ x, y ban đầu để giữ nhất quán với logic
            color_idx = self.logic.get_color_at_position(x, y)
            if color_idx is not None:
                self.select_color(color_idx)
        elif self.current_tool in ["pencil", "brush", "bucket"]:
            # Get current color to apply
            color_idx = self.current_selected_color_idx
            
            # Get original color at position - gọi trực tiếp với tọa độ x, y ban đầu
            original_color_idx = self.logic.get_color_at_position(x, y)
            
            # Apply the selected tool - sử dụng tọa độ chuột gốc
            result, changes = self.logic.apply_tool(x, y, self.current_tool, color_idx, original_color_idx)
            
            if result and changes:
                # History tracking removed
                
                # Update canvas
                self.display_pixelated(only_update_painted=True)
                
                # Highlight all pixels with same color as currently selected color
                self.highlight_matching_pixels()
    
    def interpolate_and_paint(self, x1, y1, x2, y2, buttons):
        """Tạo đường thẳng giữa hai điểm và tô màu tất cả các điểm trên đường thẳng đó
        Sử dụng thuật toán Bresenham để vẽ đường thẳng mượt mà giữa hai điểm
        """
        # Chỉ áp dụng cho các công cụ vẽ
        if self.current_tool not in ["pencil", "brush"]:
            # Với công cụ bucket hoặc eyedropper, chỉ áp dụng tại vị trí hiện tại
            self.apply_tool_at_position(x2, y2, buttons)
            return
        
        # Làm tròn về số nguyên để đảm bảo chính xác
        x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)
        
        # Tính độ chênh lệch giữa hai điểm
        dx = abs(x2 - x1)
        dy = abs(y2 - y1)
        
        # Xác định hướng di chuyển
        sx = 1 if x1 < x2 else -1
        sy = 1 if y1 < y2 else -1
        
        # Biến lỗi cho thuật toán Bresenham
        err = dx - dy
        
        # Danh sách điểm cần tô màu
        points_to_paint = []
        
        # Dựa vào pixel_size, tính kích thước lưới để loại bỏ các điểm trùng lặp
        pixel_size = self.logic.pixel_size
        
        # Nếu hai điểm quá gần nhau, chỉ cần tô tại điểm cuối
        if dx < 2 and dy < 2:
            self.apply_tool_at_position(x2, y2, buttons)
            return
        
        # Lưu các điểm lưới đã tô để tránh tô trùng lặp
        painted_grids = set()
        
        # Thuật toán Bresenham để tạo đường thẳng
        while True:
            # Chuyển đổi tọa độ pixel sang tọa độ lưới
            grid_x = x1 // pixel_size
            grid_y = y1 // pixel_size
            
            # Chỉ tô nếu chưa tô tại lưới này
            if (grid_x, grid_y) not in painted_grids:
                # Áp dụng công cụ tại vị trí này
                self.apply_tool_at_position(x1, y1, buttons)
                # Đánh dấu đã tô
                painted_grids.add((grid_x, grid_y))
            
            # Kiểm tra xem đã đến điểm cuối chưa
            if x1 == x2 and y1 == y2:
                break
                
            # Tính toán vị trí tiếp theo theo thuật toán Bresenham
            e2 = 2 * err
            if e2 > -dy:
                # Bước theo trục x
                if x1 == x2:
                    break
                err -= dy
                x1 += sx
            
            if e2 < dx:
                # Bước theo trục y
                if y1 == y2:
                    break
                err += dx
                y1 += sy
    
    def reset_zoom(self):
        """Reset zoom to 100%"""
        if self.logic.last_pixelated_img is None:
            return
            
        # Reset zoom factor
        self.zoom_factor = 1.0
        
        # Nếu đang sử dụng QGraphicsView
        if hasattr(self, 'scene') and self.scene is not None:
            # Reset transformation
            self.ui.canvas_area.setTransform(QtGui.QTransform())
            # Fit in view with aspect ratio
            self.ui.canvas_area.fitInView(self.scene.sceneRect(), Qt.KeepAspectRatio)
        else:
            # For QWidget-based canvas
            if hasattr(self, 'canvas_real_width') and hasattr(self, 'canvas_real_height'):
                # Tính vị trí để căn giữa
                self.canvas_position_x = max(0, (self.ui.canvas_area.width() - self.canvas_real_width) // 2)
                self.canvas_position_y = max(0, (self.ui.canvas_area.height() - self.canvas_real_height) // 2)
                
                # Cập nhật giao diện
                self.ui.canvas_area.update()
                
                # Hiển thị lại toàn bộ canvas
                self.display_pixelated()
        
        # Update status bar
        self.statusBar().showMessage("Phóng to: 100%", 3000)
    
    def change_pixel_size(self, delta):
        """Change the pixel size"""
        # Gọi phương thức change_pixel_size của logic
        if self.logic.change_pixel_size(delta):
            # Kiểm tra nếu cần hỏi người dùng về cập nhật palette
            if hasattr(self.logic, 'need_ask_palette_update') and self.logic.need_ask_palette_update and hasattr(self.logic, 'palette_changed') and self.logic.palette_changed:
                # Hiển thị dialog hỏi người dùng
                palette_dialog = PaletteUpdateDialog(self)
                if palette_dialog.exec_() == QDialog.Accepted:
                    # Người dùng chọn cập nhật palette
                    self.logic.update_palette_from_new()
                    # Cập nhật giao diện palette
                    self.update_palette_ui()
                    # Thông báo
                    self.statusBar().showMessage("Đã cập nhật bảng màu để phù hợp với kích thước pixel mới", 3000)
                    print("Người dùng đã chọn cập nhật bảng màu")
                else:
                    print("Người dùng đã chọn giữ bảng màu hiện tại")
            else:
                if hasattr(self.logic, 'palette_changed') and self.logic.palette_changed:
                    print("Palette đã được tự động cập nhật (vì chưa có pixel nào được vẽ)")
                else:
                    print("Không cần cập nhật palette vì không có thay đổi")
            
            # Đã thay đổi kích thước pixel, cập nhật giao diện
            self.display_pixelated()
            # Cập nhật thông báo trạng thái
            self.statusBar().showMessage(f"Kích thước pixel: {self.logic.pixel_size}px", 3000)
            
            # In thông tin về ảnh pixel art mới
            if hasattr(self.logic, 'last_pixelated_img') and self.logic.last_pixelated_img is not None:
                h, w = self.logic.last_pixelated_img.shape[:2]
                print(f"Kích thước ảnh pixel art mới: {w}x{h} px")
                print(f"Độ phân giải vùng: {w//self.logic.pixel_size}x{h//self.logic.pixel_size} ô")
                
            return True
        return False
        
    def toggle_pan_mode(self):
        """Toggle between pan mode and drawing mode"""
        self.is_panning = not self.is_panning
        
        if self.is_panning:
            self.ui.canvas_area.setCursor(Qt.OpenHandCursor)
            # Update the toggle button text
            self.ui.btn_toggle_pan_mode.setText("✏️")  # Switch to drawing mode
        else:
            # Restore cursor based on current tool
            self.ui.canvas_area.setCursor(Qt.ArrowCursor)
            # Update the toggle button text
            self.ui.btn_toggle_pan_mode.setText("↗")  # Switch to pan mode
            
