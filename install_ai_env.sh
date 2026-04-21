#!/bin/bash
# Install PyTorch + YOLOv8 on Jetson Orin Nano (JetPack 6.x, CUDA 12.6, Python 3.10)
set -e
echo "=== Step 1: Install pip ==="
sudo apt-get install -y python3-pip python3-dev

echo "=== Step 2: Install PyTorch for JetPack 6.x ==="
# NVIDIA official wheel for Jetson Orin + JetPack 6
pip3 install --no-cache \
  'https://developer.download.nvidia.com/compute/redist/jp/v61/pytorch/torch-2.3.0a0+ebedce2-cp310-cp310-linux_aarch64.whl'

echo "=== Step 3: Install torchvision ==="
pip3 install --no-cache torchvision --index-url https://pypi.org/simple/

echo "=== Step 4: Install YOLOv8 (ultralytics) ==="
pip3 install ultralytics

echo "=== Step 5: Install annotation tool + training deps ==="
pip3 install labelme opencv-python-headless pillow matplotlib seaborn tqdm

echo "=== Step 6: Install RTAB-Map for 3D mapping ==="
sudo apt-get install -y ros-humble-rtabmap-ros

echo ""
echo "=== Verify ==="
python3 -c "import torch; print('PyTorch:', torch.__version__, '| CUDA:', torch.cuda.is_available())"
python3 -c "from ultralytics import YOLO; print('YOLOv8 ready')"
echo "=== ALL DONE ==="
