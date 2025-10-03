import logging
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance
from sklearn.cluster import KMeans
from scipy.spatial import KDTree
import os
import json
import pickle
import logging
from datetime import datetime
import base64
from io import BytesIO

# Thiết lập logging
logging.basicConfig(level=logging.INFO,
                    format='%(asctime)s - %(levelname)s - %(message)s')


class PixelArtLogic:
    """Core logic for the Pixel Art Generator, separated from UI"""

    def __init__(self):
        # Initial settings
        self.selected_color = None
        self.pixel_size = 15
        self.min_size, self.max_size = 5, 50  # Zoom limits
        self.palette = []
        self.last_pixelated_img = None
        self.original_image = None  # Store the original image
        self.is_grayscale = True  # Default grayscale display
        self.pixelated_dimensions = (0, 0)  # Width, Height in pixels
        self.show_numbers = True  # Flag to show/hide numbers
        self.painted_pixels = {
        }  # Dictionary to track painted pixels {(x,y): color_idx}
        self.hidden_numbers = {
        }  # Dictionary to track pixels with hidden numbers {(x,y): boolean}
        self.current_tool = "pencil"  # Default tool
        self.brush_size = 2  # Default brush size (radius)
        self.current_mood = "custom"  # Lưu trữ tâm trạng (mood) hiện tại

        # Project info
        self.project_name = "Untitled"
        self.project_created = datetime.now()
        self.project_modified = datetime.now()

        # Mood-based color palettes (giữ lại để tương thích với code cũ)
        self.mood_palettes = {
            "happy": [
                (255, 252, 121),  # Sunny yellow
                (255, 182, 193),  # Light pink
                (173, 216, 230),  # Light blue
                (152, 251, 152),  # Pale green
                (255, 160, 122),  # Light salmon
                (221, 160, 221),  # Plum
                (176, 224, 230),  # Powder blue
                (255, 218, 185),  # Peach puff
                (240, 230, 140),  # Khaki
                (255, 239, 213),  # Papaya whip
                (255, 250, 205),  # Lemon chiffon
                (240, 255, 240),  # Honeydew
                (230, 230, 250),  # Lavender
                (255, 228, 225),  # Misty rose
                (245, 222, 179),  # Wheat
                (255, 222, 173),  # Navajo white
            ],
            "sad": [
                (47, 79, 79),  # Dark slate grey
                (72, 61, 139),  # Dark slate blue
                (25, 25, 112),  # Midnight blue
                (0, 0, 128),  # Navy
                (100, 149, 237),  # Cornflower blue
                (176, 196, 222),  # Light steel blue
                (119, 136, 153),  # Light slate grey
                (112, 128, 144),  # Slate grey
                (192, 192, 192),  # Silver
                (211, 211, 211),  # Light grey
                (105, 105, 105),  # Dim grey
                (128, 128, 128),  # Grey
                (169, 169, 169),  # Dark grey
                (190, 190, 190),  # Gainsboro
                (220, 220, 220),  # Gainsboro
                (230, 230, 230),  # Light grey
            ],
            "energetic": [
                (255, 0, 0),  # Red
                (255, 69, 0),  # Red-orange
                (255, 140, 0),  # Dark orange
                (255, 165, 0),  # Orange
                (255, 215, 0),  # Gold
                (255, 255, 0),  # Yellow
                (240, 230, 140),  # Khaki
                (124, 252, 0),  # Lawn green
                (0, 255, 0),  # Lime
                (50, 205, 50),  # Lime green
                (255, 20, 147),  # Deep pink
                (255, 105, 180),  # Hot pink
                (255, 192, 203),  # Pink
                (219, 112, 147),  # Pale violet red
                (240, 128, 128),  # Light coral
                (255, 160, 122),  # Light salmon
            ],
            "calm": [
                (176, 224, 230),  # Powder blue
                (173, 216, 230),  # Light blue
                (135, 206, 235),  # Sky blue
                (135, 206, 250),  # Light sky blue
                (240, 248, 255),  # Alice blue
                (245, 245, 245),  # White smoke
                (245, 255, 250),  # Mint cream
                (240, 255, 240),  # Honeydew
                (230, 230, 250),  # Lavender
                (255, 240, 245),  # Lavender blush
                (255, 228, 225),  # Misty rose
                (250, 235, 215),  # Antique white
                (255, 250, 205),  # Lemon chiffon
                (255, 239, 213),  # Papaya whip
                (255, 245, 238),  # Seashell
                (255, 250, 240),  # Floral white
            ],
            "vintage": [
                (143, 188, 143),  # Dark sea green
                (85, 107, 47),  # Dark olive green
                (107, 142, 35),  # Olive drab
                (189, 183, 107),  # Dark khaki
                (139, 69, 19),  # Saddle brown
                (160, 82, 45),  # Sienna
                (165, 42, 42),  # Brown
                (205, 133, 63),  # Peru
                (210, 180, 140),  # Tan
                (188, 143, 143),  # Rosy brown
                (244, 164, 96),  # Sandy brown
                (222, 184, 135),  # Burlywood
                (245, 222, 179),  # Wheat
                (255, 218, 185),  # Peach puff
                (255, 228, 181),  # Moccasin
                (255, 222, 173),  # Navajo white
            ]
        }

        # Định nghĩa các bộ lọc tâm trạng
        self.mood_filters = {
            "custom": {
                "brightness": 1.0,  # Độ sáng bình thường
                "saturation": 1.0,  # Độ bão hòa màu bình thường
                "contrast": 1.0  # Độ tương phản bình thường
            },
            "happy": {
                "brightness": 1.2,  # Tăng độ sáng
                "saturation": 1.3,  # Tăng độ bão hòa màu
                "color_shift":
                (10, 5, -5),  # Tăng đỏ và xanh lá, giảm xanh dương
                "contrast": 1.1  # Tăng nhẹ độ tương phản
            },
            "sad": {
                "brightness": 0.9,  # Giảm độ sáng
                "saturation": 0.7,  # Giảm độ bão hòa màu
                "color_shift":
                (-5, -5, 10),  # Giảm đỏ và xanh lá, tăng xanh dương
                "contrast": 0.9  # Giảm nhẹ độ tương phản
            },
            "energetic": {
                "brightness": 1.1,  # Tăng nhẹ độ sáng
                "saturation": 1.5,  # Tăng mạnh độ bão hòa màu
                "color_shift":
                (15, 5,
                 -10),  # Tăng mạnh đỏ, tăng nhẹ xanh lá, giảm xanh dương
                "contrast": 1.2  # Tăng độ tương phản
            },
            "calm": {
                "brightness": 1.0,  # Giữ nguyên độ sáng
                "saturation": 0.8,  # Giảm nhẹ độ bão hòa màu
                "color_shift":
                (-5, 0, 10),  # Giảm đỏ, giữ nguyên xanh lá, tăng xanh dương
                "contrast": 0.95  # Giảm rất nhẹ độ tương phản
            },
            "vintage": {
                "brightness": 0.95,  # Giảm nhẹ độ sáng
                "saturation": 0.8,  # Giảm độ bão hòa màu
                "color_shift":
                (5, -5, -10),  # Tăng nhẹ đỏ, giảm xanh lá và xanh dương
                "contrast": 1.1,  # Tăng nhẹ độ tương phản
                "sepia": 0.2  # Áp dụng hiệu ứng sepia
            }
        }

        # Create projects directory if it doesn't exist
        self.projects_dir = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "projects")
        if not os.path.exists(self.projects_dir):
            os.makedirs(self.projects_dir)

    def change_pixel_size(self, delta):
        """Change pixel size within min-max limits
        When decreasing pixel size, it creates more detailed image with more pixels
        """
        new_size = self.pixel_size + delta
        if self.min_size <= new_size <= self.max_size:
            old_pixel_size = self.pixel_size
            self.pixel_size = new_size
            logging.info(
                f"Thay đổi kích thước pixel từ {old_pixel_size} thành {self.pixel_size}"
            )

            # Nếu chúng ta đã có ảnh gốc (original_image), chúng ta cần tạo lại ảnh pixel art
            # với kích thước pixel mới để có độ chi tiết tốt hơn
            if hasattr(self,
                       'original_image') and self.original_image is not None:
                logging.info(
                    f"Tạo lại ảnh pixel art từ ảnh gốc với kích thước pixel mới: {self.pixel_size}"
                )

                # Lưu lại painted_pixels hiện tại
                saved_painted_pixels = self.painted_pixels.copy() if hasattr(
                    self, 'painted_pixels') else {}

                # Kiểm tra nếu người dùng chưa vẽ gì, tạo lại palette luôn
                should_update_palette = len(saved_painted_pixels) == 0
                need_ask_update = False if should_update_palette else True

                # Lưu palette cũ để so sánh
                old_palette = self.palette.copy() if hasattr(
                    self, 'palette') else None

                # Tạo lại pixelated image với kích thước pixel mới
                logging.info("Bắt đầu tạo lại pixelated image...")
                self.last_pixelated_img = self.pixelate_image(
                    self.original_image)
                logging.info(
                    f"Đã tạo lại pixelated image thành công. Kích thước: {self.last_pixelated_img.shape if self.last_pixelated_img is not None else 'None'}"
                )

                # Tạo biến để thông báo cho UI biết nếu cần hỏi người dùng về việc cập nhật palette
                self.palette_changed = False
                self.need_ask_palette_update = need_ask_update

                if should_update_palette:
                    # Tự động cập nhật palette nếu chưa có pixel nào được vẽ
                    logging.info(
                        "Không có pixel đã vẽ, tự động cập nhật palette...")
                    # Sử dụng mood hiện tại thay vì tạo lại bằng custom
                    temp_palette = self.extract_palette(self.original_image,
                                                        mood=self.current_mood)
                    if old_palette is not None and not np.array_equal(
                            temp_palette, old_palette):
                        logging.info(
                            "Palette mới khác với palette cũ, cập nhật palette."
                        )
                        self.palette = temp_palette
                        self.palette_changed = True
                    else:
                        logging.info(
                            "Palette mới giống với palette cũ, không cần cập nhật."
                        )
                else:
                    # Không cập nhật palette tự động, nhưng lưu palette mới để người dùng có thể chọn
                    logging.info(
                        "Có pixel đã vẽ, chuẩn bị hỏi người dùng về cập nhật palette..."
                    )
                    # Sử dụng mood hiện tại thay vì tạo lại bằng custom
                    self.new_palette = self.extract_palette(
                        self.original_image, mood=self.current_mood)
                    # Kiểm tra xem palette mới có khác palette cũ không
                    if old_palette is not None and not np.array_equal(
                            self.new_palette, old_palette):
                        logging.info(
                            "Palette mới khác với palette cũ, sẽ hỏi người dùng."
                        )
                        self.palette_changed = True
                    else:
                        logging.info(
                            "Palette mới giống với palette cũ, không cần hỏi người dùng."
                        )

                # Kết hợp với các pixel đã tô (nếu có)
                # Lưu ý: có thể cần điều chỉnh tọa độ vì kích thước pixel đã thay đổi
                self.painted_pixels = saved_painted_pixels
                logging.info(
                    f"Đã khôi phục {len(saved_painted_pixels)} pixel đã tô.")
            else:
                logging.warning(
                    "Không có ảnh gốc, chỉ thay đổi kích thước pixel mà không tạo lại ảnh."
                )

            return True
        logging.info(
            f"Kích thước pixel {new_size} nằm ngoài giới hạn ({self.min_size}-{self.max_size}), không thay đổi."
        )
        return False

    def update_palette_from_new(self):
        """Cập nhật palette từ new_palette (gọi sau khi người dùng đồng ý)"""
        if hasattr(self, 'new_palette') and self.new_palette is not None:
            logging.info(
                "Cập nhật palette từ palette mới theo yêu cầu của người dùng")
            old_palette = self.palette.copy()
            self.palette = self.new_palette
            self.new_palette = None
            self.need_ask_palette_update = False
            self.palette_changed = False
            logging.info("Đã cập nhật palette thành công")
            return True
        logging.warning("Không có palette mới để cập nhật")
        return False

    def rgb_to_gray(self, color):
        """Convert RGB color to grayscale"""
        gray = int(0.299 * color[0] + 0.587 * color[1] + 0.114 * color[2])
        return (gray, gray, gray)

    def toggle_grayscale(self):
        """Toggle between grayscale and color mode"""
        self.is_grayscale = not self.is_grayscale
        return self.is_grayscale

    def toggle_numbers(self):
        """Toggle between showing and hiding numbers"""
        self.show_numbers = not self.show_numbers
        # Nếu bật hiển thị số, cần kiểm tra lại các ô đã tô đúng màu để ẩn số
        if self.show_numbers and hasattr(self, 'last_pixelated_img'):
            h, w = self.last_pixelated_img.shape[:2]
            for y in range(0, h, self.pixel_size):
                for x in range(0, w, self.pixel_size):
                    grid_x, grid_y = x // self.pixel_size, y // self.pixel_size
                    if (grid_x, grid_y) in self.painted_pixels:
                        # Lấy màu gốc
                        orig_color_idx = self.get_color_at_position(x, y)
                        # Lấy màu đã tô
                        painted_color_idx = self.painted_pixels[(grid_x,
                                                                 grid_y)]
                        # Nếu tô đúng màu, ẩn số
                        if painted_color_idx == orig_color_idx:
                            self.hidden_numbers[(grid_x, grid_y)] = True
                        else:
                            self.hidden_numbers[(grid_x, grid_y)] = False
        return self.show_numbers

    def quantize_image(self, image):
        """Optimize using KDTree - 50x faster"""
        palette_array = np.array(self.palette, dtype=np.float32)
        tree = KDTree(palette_array)
        pixels = image.reshape(-1, 3)
        _, indices = tree.query(pixels)
        return palette_array[indices].reshape(image.shape).astype(np.uint8)

    def resize_image(self, image, max_size=200):
        """Resize image to max dimensions while maintaining aspect ratio"""
        width, height = image.size
        if width > max_size or height > max_size:
            if width > height:
                new_width = max_size
                new_height = int((height * max_size) / width)
            else:
                new_height = max_size
                new_width = int((width * max_size) / height)
            image = image.resize((new_width, new_height),
                                 Image.Resampling.LANCZOS)
        return image

    def pixelate_image(self, image, style="normal"):
        """Pixelate the image, creates the pixel art effect"""
        if image is None:
            return None

        # Áp dụng bộ lọc tâm trạng lên ảnh gốc trước khi pixelate
        if self.current_mood and self.current_mood in self.mood_filters:
            logging.info(f"Áp dụng bộ lọc tâm trạng: {self.current_mood}")
            filtered_image = self.apply_mood_filter(image, self.current_mood)
        else:
            logging.info(
                f"Không áp dụng bộ lọc tâm trạng (mood: {self.current_mood})")
            filtered_image = image

        # Determine effective pixel size based on style
        effective_pixel_size = self.pixel_size
        if style == "8-bit":
            # 8-bit style has larger pixels
            effective_pixel_size *= 2
        elif style == "16-bit":
            # 16-bit style has medium pixels
            effective_pixel_size = int(effective_pixel_size * 1.5)

        # Convert to numpy array for faster processing
        img_array = np.array(filtered_image)
        h, w = img_array.shape[:2]

        # Create output array with same dimensions
        pixelated = np.zeros_like(img_array)

        for y in range(0, h, effective_pixel_size):
            for x in range(0, w, effective_pixel_size):
                block = img_array[y:min(y + effective_pixel_size, h),
                                  x:min(x + effective_pixel_size, w)]
                if block.size > 0:
                    avg_color = np.mean(block, axis=(0, 1)).astype(np.uint8)
                    pixelated[y:min(y + effective_pixel_size, h),
                              x:min(x + effective_pixel_size, w)] = avg_color

        self.pixelated_dimensions = (w, h)
        return self.quantize_image(pixelated)

    def apply_mood_filter(self, image, mood):
        """Áp dụng bộ lọc tâm trạng lên ảnh
        Thay vì thay đổi bảng màu, áp dụng bộ lọc để điều chỉnh màu sắc
        """
        logging.info(f"Đang áp dụng bộ lọc tâm trạng: {mood}")
        if mood not in self.mood_filters:
            # Trả về ảnh gốc nếu không có bộ lọc
            logging.info(
                f"Mood {mood} không tồn tại trong mood_filters, trả về ảnh gốc"
            )
            return image

        # Lấy tham số bộ lọc
        filter_params = self.mood_filters[mood]

        # Chuyển đổi sang chế độ màu RGB nếu cần
        img = image.convert("RGB")

        # Áp dụng độ sáng và độ bão hòa
        enhancer = ImageEnhance.Brightness(img)
        img = enhancer.enhance(filter_params.get("brightness", 1.0))

        enhancer = ImageEnhance.Color(
            img)  # Color enhancer điều chỉnh độ bão hòa
        img = enhancer.enhance(filter_params.get("saturation", 1.0))

        enhancer = ImageEnhance.Contrast(img)
        img = enhancer.enhance(filter_params.get("contrast", 1.0))

        # Áp dụng dịch chuyển màu
        if "color_shift" in filter_params:
            r_shift, g_shift, b_shift = filter_params["color_shift"]
            img_array = np.array(img)

            # Điều chỉnh từng kênh màu - giới hạn giá trị để tránh lỗi bounds
            r_channel = img_array[:, :, 0].astype(
                np.int16) + r_shift  # Chuyển về int16 để tính toán an toàn
            g_channel = img_array[:, :, 1].astype(np.int16) + g_shift
            b_channel = img_array[:, :, 2].astype(np.int16) + b_shift

            # Clip giá trị về dải 0-255 và chuyển lại về uint8
            img_array[:, :, 0] = np.clip(r_channel, 0, 255).astype(np.uint8)
            img_array[:, :, 1] = np.clip(g_channel, 0, 255).astype(np.uint8)
            img_array[:, :, 2] = np.clip(b_channel, 0, 255).astype(np.uint8)

            img = Image.fromarray(img_array)

        # Áp dụng hiệu ứng sepia nếu có
        if "sepia" in filter_params and filter_params["sepia"] > 0:
            sepia_intensity = filter_params["sepia"]
            img_array = np.array(img)

            # Tính toán giá trị sepia
            sepia_filter = np.array([[0.393, 0.769, 0.189],
                                     [0.349, 0.686, 0.168],
                                     [0.272, 0.534, 0.131]])

            # Tạo ảnh sepia
            sepia_img = np.dot(img_array.astype(np.float32), sepia_filter.T)
            sepia_img = np.clip(sepia_img, 0, 255).astype(np.uint8)

            # Trộn ảnh gốc với ảnh sepia theo mức độ sepia_intensity
            img_array = img_array.astype(
                np.float32) * (1 - sepia_intensity) + sepia_img.astype(
                    np.float32) * sepia_intensity
            img = Image.fromarray(np.clip(img_array, 0, 255).astype(np.uint8))

        return img

    def extract_palette(self, image, num_colors=16, mood=None):
        """Extract color palette using KMeans clustering or use mood-based palette"""
        # Reset painted_pixels và hidden_numbers khi trích xuất palette mới (thường khi tải ảnh mới)
        self.painted_pixels = {}
        self.hidden_numbers = {}
        logging.info("Đã reset painted_pixels và hidden_numbers khi trích xuất palette mới")

        # Cập nhật current_mood nếu có mood được chỉ định
        if mood is not None:
            self.current_mood = mood
            logging.info(f"Cập nhật mood thành: {mood}")

        # Áp dụng bộ lọc tâm trạng lên ảnh
        if self.current_mood and self.current_mood in self.mood_filters:
            logging.info(
                f"Áp dụng bộ lọc tâm trạng trong extract_palette: {self.current_mood}"
            )
            filtered_image = self.apply_mood_filter(image, self.current_mood)
        else:
            logging.info(
                f"Không áp dụng bộ lọc tâm trạng trong extract_palette (mood: {self.current_mood})"
            )
            filtered_image = image
        resized_img = self.resize_image(filtered_image, 200)

        # Use KMeans clustering for palette extraction
        pixels = np.array(resized_img.convert('RGB')).reshape(-1, 3)
        kmeans = KMeans(n_clusters=num_colors, random_state=0,
                        n_init=10).fit(pixels)
        self.palette = kmeans.cluster_centers_.astype(int)
        return self.palette

    def get_color_at_position(self, x, y):
        """Get color index at specific position"""
        if self.last_pixelated_img is None:
            return None

        # Get pixel grid coordinates
        pixel_x = x // self.pixel_size
        pixel_y = y // self.pixel_size

        # Kiểm tra nếu điểm chọn đã được tô màu, ưu tiên màu đã tô
        if (pixel_x, pixel_y) in self.painted_pixels:
            return self.painted_pixels[(pixel_x, pixel_y)]

        # Check if within image bounds
        h, w = self.last_pixelated_img.shape[:2]
        if 0 <= pixel_y * self.pixel_size < h and 0 <= pixel_x * self.pixel_size < w:
            color = self.last_pixelated_img[pixel_y * self.pixel_size,
                                            pixel_x * self.pixel_size]
            color_idx = np.argmin(
                [np.sum((color - p)**2) for p in self.palette])
            return color_idx
        return None

    def find_closest_color_index(self, rgb_color):
        """Find closest color index in palette to the given RGB color"""
        if not isinstance(self.palette, np.ndarray):
            return 0

        distances = [
            np.sum((np.array(rgb_color) - p)**2) for p in self.palette
        ]
        return np.argmin(distances)

    def save_image(self, filename, style=None):
        """Save current pixelated image to file with optional style"""
        if self.last_pixelated_img is None:
            return False

        # Tạo bản sao của ảnh để không ảnh hưởng đến bản gốc
        img_array = np.copy(self.last_pixelated_img)

        # Áp dụng các thay đổi hiện tại (grayscale và các pixel đã tô)
        h, w = img_array.shape[:2]
        for y in range(0, h, self.pixel_size):
            for x in range(0, w, self.pixel_size):
                grid_x, grid_y = x // self.pixel_size, y // self.pixel_size

                # Nếu pixel đã tô màu, sử dụng màu đã tô (luôn hiển thị màu thật)
                if (grid_x, grid_y) in self.painted_pixels:
                    painted_color_idx = self.painted_pixels[(grid_x, grid_y)]
                    color = self.palette[painted_color_idx]

                    # Áp dụng màu cho toàn bộ pixel block
                    pixel_range_y = slice(y, min(y + self.pixel_size, h))
                    pixel_range_x = slice(x, min(x + self.pixel_size, w))
                    img_array[pixel_range_y, pixel_range_x] = color
                # Với pixel chưa tô, áp dụng grayscale nếu cần
                else:
                    # Lấy màu gốc
                    color_idx = self.get_color_at_position(x, y)

                    # Áp dụng grayscale nếu được bật
                    if self.is_grayscale:
                        gray_color = self.rgb_to_gray(self.palette[color_idx])

                        # Áp dụng màu grayscale cho toàn bộ pixel block
                        pixel_range_y = slice(y, min(y + self.pixel_size, h))
                        pixel_range_x = slice(x, min(x + self.pixel_size, w))
                        img_array[pixel_range_y, pixel_range_x] = gray_color

        # Chuyển sang định dạng PIL Image
        img = Image.fromarray(img_array)

        try:
            img.save(filename)
            return True
        except Exception:
            return False

    def get_available_styles(self):
        """Return list of available pixel art styles"""
        return ["Normal", "8-bit", "16-bit"]

    def get_available_moods(self):
        """Return list of available moods for palette generation"""
        moods = list(self.mood_filters.keys())
        # Đảm bảo "custom" được trả về trong danh sách, không thêm nó nếu đã có trong mood_filters
        if "custom" not in moods:
            logging.warning(
                "'custom' không có trong mood_filters, nhưng được thêm vào danh sách mood"
            )
            moods = ["custom"] + moods
        return moods

    def save_project(self, project_name=None):
        """Save current project to file"""
        if self.last_pixelated_img is None:
            return False, "No image to save"

        # Update project information
        if project_name:
            self.project_name = project_name
        self.project_modified = datetime.now()

        # Create a thumbnail of the current image
        img = Image.fromarray(self.last_pixelated_img)
        img.thumbnail((100, 100), Image.Resampling.LANCZOS)

        # Convert thumbnail to base64 for storage
        buffer = BytesIO()
        img.save(buffer, format="PNG")
        thumbnail_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')

        # Convert original image to base64 for storage
        buffer = BytesIO()
        Image.fromarray(self.last_pixelated_img).save(buffer, format="PNG")
        image_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')

        # Create project data
        project_data = {
            "name":
            self.project_name,
            "created":
            self.project_created.isoformat(),
            "modified":
            self.project_modified.isoformat(),
            "thumbnail":
            thumbnail_base64,
            "image":
            image_base64,
            "pixel_size":
            self.pixel_size,
            "palette":
            self.palette.tolist()
            if isinstance(self.palette, np.ndarray) else self.palette,
            "painted_pixels":
            self.painted_pixels,
            "is_grayscale":
            self.is_grayscale,
            "show_numbers":
            self.show_numbers,
            "hidden_numbers":
            self.hidden_numbers,
            "current_mood":
            self.current_mood  # Lưu mood hiện tại vào dự án
        }

        # Create filename based on project name
        safe_name = ''.join(c for c in self.project_name
                            if c.isalnum() or c in ' _-').strip().replace(
                                ' ', '_')
        if not safe_name:
            safe_name = "untitled"
        filename = f"{safe_name}_{int(datetime.now().timestamp())}.pxlart"
        filepath = os.path.join(self.projects_dir, filename)

        # Save to file
        try:
            with open(filepath, 'wb') as f:
                pickle.dump(project_data, f)
            return True, filepath
        except Exception as e:
            logging.error(f"Error saving project: {e}")
            return False, str(e)

    def load_project(self, filepath):
        """Load project from file"""
        try:
            with open(filepath, 'rb') as f:
                project_data = pickle.load(f)

            # Load project info
            self.project_name = project_data["name"]
            self.project_created = datetime.fromisoformat(
                project_data["created"])
            self.project_modified = datetime.fromisoformat(
                project_data["modified"])

            # Load settings
            self.pixel_size = project_data["pixel_size"]
            self.palette = np.array(
                project_data["palette"]) if "palette" in project_data else []
            self.painted_pixels = project_data.get("painted_pixels", {})
            self.is_grayscale = project_data.get("is_grayscale", False)
            self.show_numbers = project_data.get("show_numbers", True)
            self.hidden_numbers = project_data.get("hidden_numbers", {})
            self.current_mood = project_data.get("current_mood",
                                                 "custom")  # Tải mood từ dự án

            # Load image
            image_data = base64.b64decode(project_data["image"])
            image = Image.open(BytesIO(image_data))
            self.last_pixelated_img = np.array(image)
            self.pixelated_dimensions = image.size

            return True
        except Exception as e:
            print(f"Error loading project: {e}")
            return False

    def get_projects_list(self):
        """Get list of saved projects"""
        projects = []

        if not os.path.exists(self.projects_dir):
            return projects

        for filename in os.listdir(self.projects_dir):
            if filename.endswith(".pxlart"):
                filepath = os.path.join(self.projects_dir, filename)
                try:
                    with open(filepath, 'rb') as f:
                        project_data = pickle.load(f)

                    # Extract basic info
                    project_info = {
                        "name":
                        project_data["name"],
                        "created":
                        datetime.fromisoformat(project_data["created"]),
                        "modified":
                        datetime.fromisoformat(project_data["modified"]),
                        "thumbnail":
                        project_data["thumbnail"],
                        "filepath":
                        filepath
                    }
                    projects.append(project_info)
                except Exception as e:
                    print(f"Error loading project {filename}: {e}")

        # Sort by modified date (newest first)
        projects.sort(key=lambda x: x["modified"], reverse=True)
        return projects

    def apply_tool(self, x, y, tool, color_idx, original_color_idx=None):
        """Apply the selected tool at the given coordinates"""
        if self.last_pixelated_img is None:
            return False, []

        # Get pixel grid dimensions
        h, w = self.last_pixelated_img.shape[:2]
        grid_h, grid_w = h // self.pixel_size, w // self.pixel_size

        # Convert to grid coordinates
        grid_x, grid_y = x // self.pixel_size, y // self.pixel_size

        # Check if coordinates are within bounds
        if not (0 <= grid_x < grid_w and 0 <= grid_y < grid_h):
            return False, []

        # Different behavior based on selected tool
        if tool == "pencil":
            # Simple single pixel painting
            old_color_idx = self.painted_pixels.get((grid_x, grid_y),
                                                    original_color_idx)
            self.painted_pixels[(grid_x, grid_y)] = color_idx

            # Nếu tô đúng màu (màu mà người dùng chọn trùng với màu gốc), thì ẩn số
            if color_idx == original_color_idx:
                self.hidden_numbers[(grid_x, grid_y)] = True
            else:
                # Nếu tô sai màu, luôn hiển thị số
                self.hidden_numbers[(grid_x, grid_y)] = False

            return True, [(grid_x, grid_y, old_color_idx, color_idx)]

        elif tool == "brush":
            # Brush paints a square area
            changes = []
            brush_radius = self.brush_size
            for dy in range(-brush_radius, brush_radius + 1):
                for dx in range(-brush_radius, brush_radius + 1):
                    # Circular brush (approximate using distance)
                    if dx**2 + dy**2 <= brush_radius**2:
                        nx, ny = grid_x + dx, grid_y + dy
                        if 0 <= nx < grid_w and 0 <= ny < grid_h:
                            old_color_idx = self.painted_pixels.get(
                                (nx, ny),
                                self.get_color_at_position(
                                    nx * self.pixel_size,
                                    ny * self.pixel_size))
                            # Lấy màu gốc của pixel này
                            original_idx = self.get_color_at_position(
                                nx * self.pixel_size, ny * self.pixel_size)
                            self.painted_pixels[(nx, ny)] = color_idx

                            # Nếu tô đúng màu với brush, cũng ẩn số
                            if color_idx == original_idx:
                                self.hidden_numbers[(nx, ny)] = True
                            else:
                                # Nếu tô sai màu, luôn hiển thị số
                                self.hidden_numbers[(nx, ny)] = False

                            changes.append((nx, ny, old_color_idx, color_idx))
            return True, changes

        # Eraser tool removed
        elif tool == "bucket":
            # Bucket fill - find all adjacent pixels with same color and fill them
            if original_color_idx is None:
                return False, []

            # Get target color to replace
            target_color_idx = self.painted_pixels.get((grid_x, grid_y),
                                                       original_color_idx)

            # Cho phép tô cả vùng có cùng màu với màu đang chọn
            # Bỏ qua kiểm tra màu đích trùng với màu tô

            # Perform flood fill using BFS
            changes = []
            visited = set()
            queue = [(grid_x, grid_y)]

            while queue:
                cx, cy = queue.pop(0)

                if (cx, cy) in visited:
                    continue

                visited.add((cx, cy))

                # Check if this pixel has the target color
                current_color = self.painted_pixels.get(
                    (cx, cy),
                    self.get_color_at_position(cx * self.pixel_size,
                                               cy * self.pixel_size))

                if current_color != target_color_idx:
                    continue

                # Fill this pixel
                old_color = self.painted_pixels.get((cx, cy), current_color)
                # Lấy màu gốc của pixel này
                original_idx = self.get_color_at_position(
                    cx * self.pixel_size, cy * self.pixel_size)
                self.painted_pixels[(cx, cy)] = color_idx

                # Nếu tô đúng màu với bucket, cũng ẩn số
                if color_idx == original_idx:
                    self.hidden_numbers[(cx, cy)] = True
                else:
                    # Nếu tô sai màu, luôn hiển thị số
                    self.hidden_numbers[(cx, cy)] = False

                changes.append((cx, cy, old_color, color_idx))

                # Add neighboring pixels to queue
                for dx, dy in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
                    nx, ny = cx + dx, cy + dy
                    if 0 <= nx < grid_w and 0 <= ny < grid_h and (
                            nx, ny) not in visited:
                        queue.append((nx, ny))

            return True, changes

        elif tool == "eyedropper":
            # Eyedropper - just return the color at this position
            if (grid_x, grid_y) in self.painted_pixels:
                picked_color_idx = self.painted_pixels[(grid_x, grid_y)]
            else:
                picked_color_idx = original_color_idx

            # No changes to make
            return False, []

        return False, []
