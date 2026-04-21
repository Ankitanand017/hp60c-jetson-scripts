# HP60C Camera — Object Detection + 3D Mapping (Jetson)

RGB-D camera pipeline on Jetson using ROS2 Humble.  
Camera: Angstrong HP60C | Detection: SSD MobileNet V2 COCO | 3D: Point Cloud in RViz2

## Quick Start

```bash
# Start everything (camera + detection + RViz2)
bash ~/Desktop/ankit/run_all.sh
```

Or run individually in separate terminals:
```bash
bash run_camera.sh      # Terminal 1 — HP60C driver
bash run_detection.sh   # Terminal 2 — SSD MobileNet detection
bash run_rviz.sh        # Terminal 3 — RGB + Depth + 3D + Detection viewer
```

## What you see in RViz2
| Panel | Source Topic |
|---|---|
| RGB Image | `/ascamera_hp60c/camera_publisher/rgb0/image` |
| Depth Image | `/ascamera_hp60c/camera_publisher/depth0/image_raw` |
| 3D Point Cloud | `/ascamera_hp60c/camera_publisher/depth0/points` |
| Object Detection | `/object_detection/image` |

## WiFi Streaming to Laptop
See `wifi_laptop_setup.md` — set `ROS_DOMAIN_ID=42` on both machines.

## Folder Structure
```
ankit/
├── object_detection/
│   ├── object_detection_node.py   ← main detection node
│   └── models/                    ← model symlinks (actual files in hp60c_ws)
├── launch/
│   └── hp60c_full.launch.py       ← camera + detection launch
├── rviz/
│   └── hp60c.rviz                 ← RViz2 config
├── run_camera.sh
├── run_detection.sh
├── run_rviz.sh
├── run_all.sh                     ← launch everything
├── setup_env.sh
└── wifi_laptop_setup.md
```

## Download Model (first time only)
```bash
cd /home/ankit/hp60c_ws/src/yahboomcar_visual/detection
wget https://storage.googleapis.com/download.tensorflow.org/models/object_detection/ssd_mobilenet_v2_coco_2018_03_29.tar.gz
tar -xzf ssd_mobilenet_v2_coco_2018_03_29.tar.gz \
    --strip-components=1 ssd_mobilenet_v2_coco_2018_03_29/frozen_inference_graph.pb
```

## Build Workspace
```bash
cd /home/ankit/hp60c_ws
source /opt/ros/humble/setup.bash
colcon build --symlink-install --packages-skip ros2_orbslam yahboomcar_slam yahboomcar_kcftracker
```

## Detected Classes (90 COCO)
person, bicycle, car, motorcycle, airplane, bus, train, truck, boat,
traffic light, stop sign, bench, bird, cat, dog, horse, sheep, cow,
elephant, bear, zebra, giraffe, backpack, umbrella, handbag, bottle,
wine glass, cup, fork, knife, spoon, bowl, banana, apple, chair,
couch, bed, dining table, tv, laptop, mouse, keyboard, cell phone, book, clock...
