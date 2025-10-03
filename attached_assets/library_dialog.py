import os
import base64
from io import BytesIO
from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QScrollArea, QWidget, QGridLayout, QMessageBox
from PyQt5.QtGui import QPixmap

class LibraryDialog(QDialog):
    def __init__(self, parent=None, logic=None):
        super().__init__(parent)
        self.parent = parent
        self.logic = logic
        
        self.setWindowTitle("Thư viện dự án")
        self.resize(700, 500)
        
        # Main layout
        main_layout = QVBoxLayout()
        
        # Title
        title_label = QLabel("Thư viện DigiDye")
        title_label.setAlignment(Qt.AlignCenter)
        font = QtGui.QFont()
        font.setFamily("Joystix Monospace")
        font.setPointSize(14)
        font.setBold(True)
        title_label.setFont(font)
        title_label.setStyleSheet("color: rgb(195, 155, 188);")
        main_layout.addWidget(title_label)
        
        # Create scroll area for projects
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        
        scroll_content = QWidget()
        self.grid_layout = QGridLayout(scroll_content)
        self.grid_layout.setAlignment(Qt.AlignTop)
        
        scroll_area.setWidget(scroll_content)
        main_layout.addWidget(scroll_area)
        
        # Bottom buttons
        button_layout = QHBoxLayout()
        close_button = QPushButton("Đóng")
        close_button.setStyleSheet("background-color: rgb(233, 204, 235); color: white;")
        close_button.clicked.connect(self.reject)
        refresh_button = QPushButton("Làm mới")
        refresh_button.setStyleSheet("background-color: rgb(176, 224, 230); color: white;")
        refresh_button.clicked.connect(self.load_projects)
        
        button_layout.addWidget(refresh_button)
        button_layout.addStretch()
        button_layout.addWidget(close_button)
        
        main_layout.addLayout(button_layout)
        
        self.setLayout(main_layout)
        
        # Load projects
        self.load_projects()
    
    def load_projects(self):
        """Load and display saved projects"""
        # Clear existing projects
        for i in reversed(range(self.grid_layout.count())):
            widget = self.grid_layout.itemAt(i).widget()
            if widget:
                widget.deleteLater()
        
        # Get list of projects
        projects = self.logic.get_projects_list()
        
        if not projects:
            # Show message if no projects
            no_projects_label = QLabel("Không có dự án nào trong thư viện. Tạo và lưu dự án mới!")
            no_projects_label.setAlignment(Qt.AlignCenter)
            no_projects_label.setStyleSheet("color: gray; font-style: italic;")
            self.grid_layout.addWidget(no_projects_label, 0, 0, 1, 4)
            return
        
        # Add projects to grid, 4 per row
        for i, project in enumerate(projects):
            row = i // 4
            col = i % 4
            
            # Create project tile
            project_tile = self.create_project_tile(project)
            self.grid_layout.addWidget(project_tile, row, col)
    
    def create_project_tile(self, project):
        """Create a widget displaying a project thumbnail and info"""
        tile = QWidget()
        tile.setFixedSize(150, 180)
        tile.setStyleSheet("background-color: white; border: 1px solid lightgray; border-radius: 5px;")
        
        layout = QVBoxLayout(tile)
        
        # Project thumbnail
        thumbnail_label = QLabel()
        thumbnail_label.setFixedSize(120, 120)
        thumbnail_label.setAlignment(Qt.AlignCenter)
        thumbnail_label.setStyleSheet("background-color: #f0f0f0; border: none;")
        
        # Load thumbnail from base64
        if "thumbnail" in project:
            try:
                thumbnail_data = base64.b64decode(project["thumbnail"])
                pixmap = QPixmap()
                pixmap.loadFromData(thumbnail_data)
                thumbnail_label.setPixmap(pixmap)
                thumbnail_label.setScaledContents(True)
            except:
                # Use placeholder if thumbnail can't be loaded
                thumbnail_label.setText("No Preview")
        
        layout.addWidget(thumbnail_label)
        
        # Project name
        name_label = QLabel(project["name"])
        name_label.setAlignment(Qt.AlignCenter)
        name_label.setWordWrap(True)
        name_label.setStyleSheet("border: none; font-weight: bold;")
        layout.addWidget(name_label)
        
        # Date
        date_label = QLabel(project["modified"].strftime("%d/%m/%Y"))
        date_label.setAlignment(Qt.AlignCenter)
        date_label.setStyleSheet("border: none; font-size: 8pt; color: gray;")
        layout.addWidget(date_label)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        # Open button (make the whole tile clickable)
        tile.mousePressEvent = lambda e, p=project: self.open_project(p)
        
        # Delete button 
        delete_button = QPushButton("Xóa")
        delete_button.setStyleSheet("border: 1px solid lightgray; color: red; font-size: 8pt;")
        delete_button.setFixedSize(40, 20)
        delete_button.clicked.connect(lambda checked=False, p=project: self.delete_project(p))
        
        button_layout.addStretch()
        button_layout.addWidget(delete_button)
        
        layout.addLayout(button_layout)
        
        return tile
    
    def open_project(self, project):
        """Open the selected project"""
        try:
            success = self.logic.load_project(project["filepath"])
            if success:
                # Cập nhật UI sau khi tải dự án
                if hasattr(self.parent, 'canvas_pixmap'):
                    # Tạo pixmap từ ảnh đã tải
                    from PIL import Image
                    from PyQt5.QtGui import QImage, QPixmap
                    import numpy as np
                    
                    # Chuyển đổi numpy array sang QImage
                    height, width, channel = self.logic.last_pixelated_img.shape
                    bytesPerLine = 3 * width
                    qImg = QImage(self.logic.last_pixelated_img.data, width, height, 
                                 bytesPerLine, QImage.Format_RGB888)
                    self.parent.canvas_pixmap = QPixmap.fromImage(qImg)
                    
                    # Cập nhật các thuộc tính cần thiết
                    self.parent.canvas_real_width = self.parent.canvas_pixmap.width()
                    self.parent.canvas_real_height = self.parent.canvas_pixmap.height()
                    
                    # Tính toán vị trí ban đầu để căn giữa canvas
                    canvas_width = self.parent.ui.canvas_area.width()
                    canvas_height = self.parent.ui.canvas_area.height()
                    self.parent.canvas_position_x = (canvas_width - self.parent.canvas_real_width) // 2
                    self.parent.canvas_position_y = (canvas_height - self.parent.canvas_real_height) // 2
                    self.parent.zoom_factor = 1.0
                    
                    # Cập nhật bảng màu UI
                    self.parent.update_palette_ui()
                    
                    # Reset thời gian tô màu cho dự án mới
                    self.parent.painting_start_time = None
                    self.parent.is_timer_active = False
                    self.parent.timer.stop()
                    self.parent.statusBar().showMessage("Dự án đã được tải. Bắt đầu tô màu để tính thời gian.")
                    
                    # Cập nhật canvas hiển thị
                    self.parent.display_pixelated()
                
                # Accept the dialog to return to main window
                self.accept()
            else:
                QMessageBox.critical(self, "Error", "Failed to load project")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error loading project: {str(e)}")
    
    def delete_project(self, project):
        """Delete the selected project"""
        confirm = QMessageBox.question(
            self, 
            "Xác nhận xóa", 
            f"Bạn có chắc chắn muốn xóa dự án '{project['name']}'?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if confirm == QMessageBox.Yes:
            try:
                if os.path.exists(project["filepath"]):
                    os.remove(project["filepath"])
                    self.load_projects()  # Refresh the list
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Error deleting project: {str(e)}")
