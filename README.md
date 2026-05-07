# eink-frame

A standalone digital picture frame for the Waveshare 7.3" ACeP 7-color e-paper panel, driven by a Raspberry Pi Zero. Photos are loaded from a USB SD card, dithered to the panel's 7-color palette, and cycled on a configurable interval. The frame is headless — the e-paper itself is the only UI.

A full writeup of the project, including the mechanical design and dithering pipeline, lives at [xanderscannell.com/projects/eink-frame](https://xanderscannell.com/projects/eink-frame).

## Hardware

- Raspberry Pi Zero (any model with SPI; tested on Pi Zero 2 W)
- [Waveshare 7.3" ACeP 7-color e-paper](https://www.waveshare.com/7.3inch-e-paper-hat-f.htm) (800×480, SPI)
- USB SD card reader with a FAT-formatted card for the photo library
- 5V power supply

## Software

- Raspberry Pi OS (Bookworm or later)
- Python 3 with [Pillow](https://python-pillow.org/) for image processing
- The Waveshare driver library is vendored under `lib/waveshare_epd/`

## Installation

Clone the repo onto the Pi and run the setup script:

```bash
git clone https://github.com/xanderscannell/eink-frame.git
cd eink-frame
chmod +x setup.sh
./setup.sh
```

The script enables SPI and I2C in the Pi config, installs an `epaper.service` systemd unit that launches `sd_monitor.py` on boot, and prompts for a reboot. After reboot, the frame is live — plug in an SD card containing photos and the next refresh cycle will pick them up.

## Usage

Drop JPEG, PNG, or BMP files anywhere on the SD card; the watcher recurses through the whole filesystem. To override the default refresh interval, place a `refresh_time.txt` at the root of the card containing a single integer (seconds):

```
3600
```

This sets the refresh to once per hour. The default if no file is found is 600 seconds.

### Running manually

`frame_manager.py` is the orchestrator and can be invoked directly for testing without the systemd service:

```bash
python3 frame_manager.py <sd_path> <refresh_time_seconds>
```

## Project layout

```
frame_manager.py      # Entrypoint: orchestrates conversion and display loop
sd_monitor.py         # Polls /media/ for a mounted SD card, builds image queue
image_converter.py    # Pillow + Floyd-Steinberg dithering to the 7-color palette
display_manager.py    # SPI communication, refresh scheduling, status messages
setup.sh              # SPI/I2C enable + systemd unit installation
messages/             # Pre-dithered status images shown for boot, errors, empty card
lib/waveshare_epd/    # Vendored Waveshare driver library
```

## Acknowledgments

The `lib/waveshare_epd/` directory is vendored from [Waveshare's official driver examples](https://github.com/waveshareteam/e-Paper) and is not original to this project.

## License

[MIT](LICENSE)
