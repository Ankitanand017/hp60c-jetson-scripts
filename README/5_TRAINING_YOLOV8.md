# Train Custom Object Detection with YOLOv8

## Overview
Train YOLOv8 on your own objects captured with the HP60C camera.
Full pipeline: collect → annotate → train → deploy on Jetson.

---

## Step 0: Install AI environment (one time)
```bash
bash ~/Desktop/ankit/install_ai_env.sh
```
This installs: PyTorch (Jetson CUDA), YOLOv8, LabelMe annotation tool.

---

## Step 1: Collect training images
Start camera first in Terminal 1:
```bash
bash ~/Desktop/ankit/run_camera.sh
```

Then collect images in Terminal 2:
```bash
source /opt/ros/humble/setup.bash
source /home/ankit/hp60c_ws/install/setup.bash
export ROS_DOMAIN_ID=42

# Replace 'bottle' with your object class name
python3 ~/Desktop/ankit/object_detection/collect_training_data.py --class bottle
```
- Point camera at the object from different angles/distances
- Press **SPACE** to save each frame
- Collect **at least 50–100 images per class**
- Press **Q** when done

Repeat for each class you want to detect.

---

## Step 2: Annotate images
```bash
bash ~/Desktop/ankit/object_detection/annotate.sh
```
- LabelMe opens with your images
- Draw a rectangle around each object
- Type the class name when prompted
- **Ctrl+S** to save, then next image

---

## Step 3: Convert annotations to YOLO format
```bash
python3 ~/Desktop/ankit/object_detection/prepare_dataset.py
```
This creates `~/Desktop/ankit/dataset/dataset.yaml` and splits train/val.

---

## Step 4: Train
```bash
# Fast (recommended for Jetson Orin Nano)
python3 ~/Desktop/ankit/object_detection/train_yolov8.py --model yolov8n.pt --epochs 50

# Better accuracy (slower)
python3 ~/Desktop/ankit/object_detection/train_yolov8.py --model yolov8s.pt --epochs 100
```

Training output is saved to: `~/Desktop/ankit/training_runs/hp60c_custom/`

---

## Step 5: Run detection with your trained model
```bash
# With trained model
source /opt/ros/humble/setup.bash
source /home/ankit/hp60c_ws/install/setup.bash
export ROS_DOMAIN_ID=42
python3 ~/Desktop/ankit/object_detection/yolov8_detection_node.py

# With TensorRT (fastest, after export)
python3 ~/Desktop/ankit/object_detection/yolov8_detection_node.py \
  --model ~/Desktop/ankit/training_runs/hp60c_custom/weights/best.engine
```

---

## Training tips for Jetson Orin Nano
| Setting | Recommended |
|---|---|
| Model | yolov8n (nano) — fastest |
| Batch size | 8 (fits in 8GB RAM) |
| Image size | 640×640 |
| Epochs | 50–100 |
| Images per class | 100–300 |

## Training output files
```
training_runs/hp60c_custom/
├── weights/
│   ├── best.pt       ← best model
│   ├── last.pt       ← last epoch
│   └── best.engine   ← TensorRT (after export)
├── results.png       ← loss/accuracy curves
├── confusion_matrix.png
└── val_batch*.jpg    ← validation predictions
```
