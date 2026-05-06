#!/bin/bash

# Detect config file location (Bookworm+ moved it to /boot/firmware/)
if [ -f /boot/firmware/config.txt ]; then
    CONFIG_FILE=/boot/firmware/config.txt
else
    CONFIG_FILE=/boot/config.txt
fi
echo "Using Pi config: $CONFIG_FILE"

echo "Enabling SPI interface..."
sudo sed -i 's/^dtparam=spi=.*/dtparam=spi=on/' "$CONFIG_FILE"
sudo sed -i 's/^#dtparam=spi=.*/dtparam=spi=on/' "$CONFIG_FILE"
sudo raspi-config nonint do_spi 0

echo "Enabling I2C interface..."
sudo sed -i 's/^dtparam=i2c_arm=.*/dtparam=i2c_arm=on/' "$CONFIG_FILE"
sudo sed -i 's/^#dtparam=i2c_arm=.*/dtparam=i2c_arm=on/' "$CONFIG_FILE"
sudo raspi-config nonint do_i2c 0

echo "Setting up epaper systemd service..."
SERVICE_NAME="epaper.service"
SERVICE_PATH="/etc/systemd/system/${SERVICE_NAME}"
CURRENT_USER=${SUDO_USER:-$(whoami)}

sudo tee "$SERVICE_PATH" > /dev/null <<EOF
[Unit]
Description=ePaper Display Service
After=local-fs.target

[Service]
ExecStart=/usr/bin/python3 $(pwd)/sd_monitor.py
WorkingDirectory=$(pwd)
Restart=always
RestartSec=5
User=$CURRENT_USER

[Install]
WantedBy=multi-user.target
EOF

echo "Enabling service..."
sudo systemctl daemon-reload
sudo systemctl enable "$SERVICE_NAME"

echo "Setup complete!"
read -p "Reboot required. Reboot now? (y/n): " REBOOT_CHOICE
if [[ "$REBOOT_CHOICE" == "y" || "$REBOOT_CHOICE" == "Y" ]]; then
    echo "Rebooting now..."
    sudo reboot
else
    echo "Reboot skipped. Please remember to reboot at a later time."
fi
