from image_converter import ImageConverter
from display_manager import DisplayManager
import os
import shutil
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PIC_PATH = os.path.join(SCRIPT_DIR, 'pic')


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: frame_manager.py <sd_path> <refresh_time>")
        sys.exit(1)

    sd_path = sys.argv[1]
    refresh_time = int(sys.argv[2])
    print(f"SD path: {sd_path}, refresh time: {refresh_time}s")

    display_manager = DisplayManager(image_folder=PIC_PATH, refresh_time=refresh_time)

    if os.path.exists(PIC_PATH):
        shutil.rmtree(PIC_PATH)
    os.makedirs(PIC_PATH)

    image_converter = ImageConverter(source_dir=sd_path, output_dir=PIC_PATH)

    display_manager.display_message('start.jpg')
    try:
        print("Processing images, please wait...")
        image_converter.process_images()
    except Exception as e:
        print(f"Error during image processing: {e}")

    try:
        display_manager.display_images()
    except Exception as e:
        print(f"Error during image display: {e}")
