# HP60C RGB-D Camera — Object Detection + 3D Mapping on Jetson Orin Nano

**Hardware:** Angstrong HP60C RGB-D Camera + NVIDIA Jetson Orin Nano (JetPack 6.2, R36.5)  
**Stack:** ROS2 Humble | OpenCV DNN | SSD MobileNet V2 | YOLOv8 | RTAB-Map  
**Camera SN:** ASC60CF01001023 | Firmware: V01.09/V01.19

---

## Project Structure

```
ankit/
├── README.md                        ← this file
├── setup_env.sh                     ← source ROS + workspace
├── install_ai_env.sh                ← install PyTorch + YOLOv8 (one time)
│
├── run_camera.sh                    ← start HP60C camera driver
├── run_colorizer.sh                 ← start depth → JET colormap converter
├── run_detection.sh                 ← start SSD MobileNet object detection
├── run_rviz.sh                      ← start RViz2 with all feeds
├── run_all.sh                       ← start camera + colorizer + RViz2
├── run_3d_mapping.sh                ← start camera + RTAB-Map 3D mapping
│
├── object_detection/
│   ├── object_detection_node.py    ← SSD MobileNet V2 ROS2 node (working)
│   ├── depth_colorizer_node.py     ← depth 16-bit → colorful JET image
│   ├── collect_training_data.py    ← capture frames from camera for training
│   ├── annotate.sh                 ← open LabelMe to draw bounding boxes
│   ├── prepare_dataset.py          ← convert LabelMe JSON → YOLO format
│   ├── train_yolov8.py             ← train YOLOv8 on custom dataset
│   ├── yolov8_detection_node.py    ← YOLOv8 ROS2 node (after training)
│   └── models/                     ← symlinks to model weight files
│       ├── frozen_inference_graph.pb → (67MB, SSD MobileNet V2)
│       ├── ssd_mobilenet_v2_coco.txt
│       └── object_detection_coco.txt
│
├── launch/
│   ├── hp60c_full.launch.py        ← camera + detection launch
│   └── rtabmap_3d_mapping.launch.py← RTAB-Map 3D SLAM launch
│
├── rviz/
│   └── hp60c.rviz                  ← RViz2 config (RGB + depth + 3D cloud)
│
├── wifi_laptop_setup.md            ← stream feeds to laptop over WiFi
└── README/
    ├── 1_JETSON_SETUP.md
    ├── 2_LAPTOP_SETUP.md
    ├── 3_OBJECT_DETECTION.md
    ├── 4_3D_MAPPING_RVIZ.md
    ├── 5_TRAINING_YOLOV8.md
    └── 6_3D_MAPPING_RTABMAP.md
```

---

## Quick Start (every boot)

```bash
# Terminal 1 — Camera
bash ~/Desktop/ankit/run_camera.sh

# Terminal 2 — Depth colorizer (JET colormap)
bash ~/Desktop/ankit/run_colorizer.sh

# Terminal 3 — RViz2 (RGB + colored depth + 3D point cloud)
bash ~/Desktop/ankit/run_rviz.sh

# Terminal 4 — Object detection (optional)
bash ~/Desktop/ankit/run_detection.sh
```

Or launch camera + colorizer + RViz2 all at once:
```bash
bash ~/Desktop/ankit/run_all.sh
```

---

## ROS2 Topics Published by Camera

| Topic | Type | Description |
|---|---|---|
| `/ascamera_hp60c/camera_publisher/rgb0/image` | `sensor_msgs/Image` | Color feed 640×480 @ 25fps |
| `/ascamera_hp60c/camera_publisher/depth0/image_raw` | `sensor_msgs/Image` | Raw depth 16-bit mm |
| `/ascamera_hp60c/camera_publisher/depth0/points` | `sensor_msgs/PointCloud2` | 3D point cloud |
| `/ascamera_hp60c/camera_publisher/rgb0/camera_info` | `sensor_msgs/CameraInfo` | RGB calibration |
| `/ascamera_hp60c/camera_publisher/depth0/camera_info` | `sensor_msgs/CameraInfo` | Depth calibration |
| `/depth/colorized` | `sensor_msgs/Image` | JET-colored depth (our node) |
| `/object_detection/image` | `sensor_msgs/Image` | Annotated detection output |

---

## RViz2 Setup

**Fixed Frame:** `ascamera_hp60c_camera_link_0`

| Display | Type | Topic | Notes |
|---|---|---|---|
| RGB Camera | Image | `/ascamera_hp60c/camera_publisher/rgb0/image` | Reliability: Best Effort |
| Depth Colorized | Image | `/depth/colorized` | Red=close, Blue=far |
| 3D Point Cloud | PointCloud2 | `/ascamera_hp60c/camera_publisher/depth0/points` | Color Transformer: RGB8 |
| Object Detection | Image | `/object_detection/image` | Enable when detection running |

To make RGB and depth panels large: drag their title bar out of the dock to undock, then resize freely.

---

## One-Time Setup (already done on this machine)

### 1. Install colcon
```bash
sudo apt-get install -y python3-colcon-common-extensions
```

### 2. USB udev rules
```bash
cd /home/ankit/hp60c_ws/src/ascamera/scripts
chmod +x create_udev_rules.sh && sudo ./create_udev_rules.sh
```

### 3. Build workspace
```bash
cd /home/ankit/hp60c_ws
source /opt/ros/humble/setup.bash
colcon build --symlink-install \
  --packages-skip ros2_orbslam yahboomcar_slam yahboomcar_kcftracker
```

### 4. Download SSD MobileNet V2 model
```bash
cd /home/ankit/hp60c_ws/src/yahboomcar_visual/detection
wget https://storage.googleapis.com/download.tensorflow.org/models/object_detection/ssd_mobilenet_v2_coco_2018_03_29.tar.gz
tar -xzf ssd_mobilenet_v2_coco_2018_03_29.tar.gz \
    --strip-components=1 ssd_mobilenet_v2_coco_2018_03_29/frozen_inference_graph.pb
```

### 5. Install AI training environment (YOLOv8)
```bash
bash ~/Desktop/ankit/install_ai_env.sh
```

### 6. Install RTAB-Map
```bash
sudo apt install ros-humble-rtabmap-ros
```

---

## Train Custom Object Detection (YOLOv8)

```bash
# Step 1: Collect images from camera (SPACE=save, Q=quit)
python3 ~/Desktop/ankit/object_detection/collect_training_data.py --class bottle

# Step 2: Annotate with LabelMe GUI
bash ~/Desktop/ankit/object_detection/annotate.sh

# Step 3: Convert to YOLO format
python3 ~/Desktop/ankit/object_detection/prepare_dataset.py

# Step 4: Train (50 epochs, GPU)
python3 ~/Desktop/ankit/object_detection/train_yolov8.py --model yolov8n.pt --epochs 50

# Step 5: Run with trained model
python3 ~/Desktop/ankit/object_detection/yolov8_detection_node.py
```

---

## 3D Mapping (RTAB-Map)

```bash
bash ~/Desktop/ankit/run_3d_mapping.sh
```
Move camera slowly (~2 cm/s). Map saved to `~/.ros/rtabmap.db`.

---

## WiFi Streaming to Laptop

Set `export ROS_DOMAIN_ID=42` on both Jetson and laptop.  
Full guide: `wifi_laptop_setup.md`

---

## Errors Faced & How They Were Solved

### Error 1: `colcon: command not found`
**Cause:** colcon build tool not installed.  
**Fix:**
```bash
sudo apt-get install -y python3-colcon-common-extensions
```

### Error 2: `ros2_orbslam` build failed — `FindPangolin.cmake` not found
**Cause:** Pangolin (SLAM visualization library) not installed. Not needed for camera use.  
**Fix:** Skip it during build:
```bash
colcon build --symlink-install --packages-skip ros2_orbslam yahboomcar_slam yahboomcar_kcftracker
```

### Error 3: `yahboomcar_kcftracker` failed — OpenCV version mismatch
**Cause:** Package requires OpenCV 4.2.0 exactly, but system has 4.8.0.  
**Fix:** Skip this package (not needed for HP60C):
```bash
colcon build --symlink-install --packages-skip ros2_orbslam yahboomcar_slam yahboomcar_kcftracker
```

### Error 4: Model not found — `frozen_inference_graph.pb`
**Cause:** Model weights file not included in the repo (too large, 67MB).  
**Fix:**
```bash
cd /home/ankit/hp60c_ws/src/yahboomcar_visual/detection
wget https://storage.googleapis.com/download.tensorflow.org/models/object_detection/ssd_mobilenet_v2_coco_2018_03_29.tar.gz
tar -xzf ssd_mobilenet_v2_coco_2018_03_29.tar.gz \
    --strip-components=1 ssd_mobilenet_v2_coco_2018_03_29/frozen_inference_graph.pb
```

### Error 5: `http://download.tensorflow.org/...` → 403 Forbidden
**Cause:** Old HTTP URL no longer works.  
**Fix:** Use HTTPS Google Storage URL:
```bash
wget https://storage.googleapis.com/download.tensorflow.org/models/object_detection/ssd_mobilenet_v2_coco_2018_03_29.tar.gz
```

### Error 6: `uvc_open: Busy` — camera fails to start
**Cause:** A previous ascamera_node process is still holding the USB device (happens after force-closing terminals).  
**Fix:** Kill all stale processes, then replug USB:
```bash
pkill -9 -f ascamera_node
pkill -9 -f "ros2 launch"
sleep 3
# Physically unplug and replug the camera USB
```

### Error 7: `not support media type` — depth stream stops
**Cause:** Depth stream breaks when detection windows are force-closed while camera is running. The camera's internal state gets corrupted.  
**Fix:** Stop camera completely, physically replug USB, restart:
```bash
pkill -9 -f ascamera_node
# Unplug USB cable, wait 3 seconds, plug back in
ros2 launch ascamera hp60c.launch.py
```

### Error 8: Depth image appears grey/flat in RViz2
**Cause:** Raw depth is 16-bit unsigned integer (millimeters) — RViz2 Image display renders it as near-black grayscale.  
**Fix:** Run the depth colorizer node which converts to JET colormap:
```bash
bash ~/Desktop/ankit/run_colorizer.sh
# Then in RViz2, subscribe to /depth/colorized instead of /depth0/image_raw
```

### Error 9: Multiple object detection windows opened
**Cause:** `run_all.sh` was launching detection multiple times from leftover processes.  
**Fix:** Removed detection from `run_all.sh` — now only starts camera + colorizer + RViz2. Detection is started manually:
```bash
bash ~/Desktop/ankit/run_detection.sh
```

### Error 10: Object detection node starts but never processes frames
**Cause:** Model path was resolving to the build directory instead of source directory (ROS2 build system copies Python files to build/).  
**Fix:** Hardcoded the absolute path in `object_detection_node.py`:
```python
DETECTION_DIR = '/home/ankit/hp60c_ws/src/yahboomcar_visual/detection'
```

### Error 11: `hp60c.launch.py` confiPath wrong
**Cause:** Default launch file pointed to `/home/yahboom/ascam_ros2_ws/...` (original developer's machine path).  
**Fix:** Updated to correct path:
```python
{"confiPath": "/home/ankit/hp60c_ws/src/ascamera/configurationfiles"},
```

### Error 12: `build.sh` used wrong architecture
**Cause:** Default `build.sh` was set to `x86_64-linux-gnu` but Jetson is `aarch64`.  
**Fix:** Changed in `build.sh`:
```bash
colcon build --symlink-install --cmake-args -DCROSS_COMPILE=aarch64-linux-gnu
```
