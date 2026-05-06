import os
from PIL import Image, ImageEnhance, ImageOps

VALID_EXTENSIONS = ('.jpg', '.jpeg', '.png', '.bmp', '.gif', '.tiff')


class ImageConverter:

    TARGET_WIDTH = 800
    TARGET_HEIGHT = 480

    def __init__(self, source_dir, output_dir):
        self.source_dir = source_dir
        self.output_dir = output_dir

    def process_images(self):
        for img in os.listdir(self.source_dir):
            if img.startswith('.'):
                continue

            img_path = os.path.join(self.source_dir, img)
            if not os.path.isfile(img_path) or not img.lower().endswith(VALID_EXTENSIONS):
                continue

            print(f"Processing image: {img_path}")
            try:
                self.resize_image(img_path, img)
            except Exception as e:
                print(f"Failed to process {img}: {e}")

    def resize_image(self, img_path, file_name):
        target_width = self.TARGET_WIDTH
        target_height = self.TARGET_HEIGHT

        with Image.open(img_path) as img:
            img = ImageOps.exif_transpose(img)

            orig_width, orig_height = img.size
            original_aspect = orig_width / orig_height
            target_aspect = target_width / target_height

            if original_aspect > target_aspect:
                new_height = target_height
                new_width = int(new_height * original_aspect)
            else:
                new_width = target_width
                new_height = int(new_width / original_aspect)

            resized = img.resize((new_width, new_height), Image.Resampling.LANCZOS)

            left = (new_width - target_width) // 2
            top = (new_height - target_height) // 2
            cropped = resized.crop((left, top, left + target_width, top + target_height))

            cropped = ImageEnhance.Color(cropped).enhance(1.5)
            cropped = ImageEnhance.Contrast(cropped).enhance(1.5)

            cropped.save(os.path.join(self.output_dir, file_name))
            print(f"Saved: {file_name}")
