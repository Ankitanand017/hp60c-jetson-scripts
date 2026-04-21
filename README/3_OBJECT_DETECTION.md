# Object Detection — How It Works

## Model: SSD MobileNet V2 (COCO)
- **Type**: Single Shot Detector with MobileNetV2 backbone
- **Dataset**: COCO (90 classes)
- **Input size**: 300×300
- **Framework**: TensorFlow (loaded via OpenCV DNN)
- **Confidence threshold**: 40% (adjustable)

## 90 Detectable Classes
person, bicycle, car, motorcycle, airplane, bus, train, truck, boat,
traffic light, fire hydrant, stop sign, parking meter, bench, bird, cat,
dog, horse, sheep, cow, elephant, bear, zebra, giraffe, backpack, umbrella,
handbag, tie, suitcase, frisbee, skis, snowboard, sports ball, kite,
baseball bat, baseball glove, skateboard, surfboard, tennis racket, bottle,
wine glass, cup, fork, knife, spoon, bowl, banana, apple, sandwich, orange,
broccoli, carrot, hot dog, pizza, donut, cake, chair, couch, potted plant,
bed, dining table, tv, laptop, mouse, remote, keyboard, cell phone,
microwave, oven, toaster, sink, refrigerator, book, clock, vase, scissors,
teddy bear, hair drier, toothbrush

## ROS2 Topics
| Direction | Topic | Type |
|---|---|---|
| Input | `/ascamera_hp60c/camera_publisher/rgb0/image` | `sensor_msgs/Image` |
| Output | `/object_detection/image` | `sensor_msgs/Image` (annotated) |

## Node source file
`/home/ankit/hp60c_ws/src/yahboomcar_visual/yahboomcar_visual/object_detection_node.py`

## Adjust confidence threshold
Edit line in `object_detection_node.py`:
```python
if conf < 0.4:   # change 0.4 to any value 0.0–1.0
```
Lower = more detections (more false positives)
Higher = fewer but more confident detections

## Run standalone (no ROS, just webcam test)
```bash
cd /home/ankit/hp60c_ws/src/yahboomcar_visual/detection
python3 target_detection.py
# Press F to toggle between object detection and OpenPose
# Press Q to quit
```

## Model files
| File | Size | Purpose |
|---|---|---|
| `frozen_inference_graph.pb` | 67 MB | TF model weights |
| `ssd_mobilenet_v2_coco.txt` | ~6 KB | Network config / pbtxt |
| `object_detection_coco.txt` | ~1 KB | Class label names |

## Re-download model if lost
```bash
cd /home/ankit/hp60c_ws/src/yahboomcar_visual/detection
wget https://storage.googleapis.com/download.tensorflow.org/models/object_detection/ssd_mobilenet_v2_coco_2018_03_29.tar.gz
tar -xzf ssd_mobilenet_v2_coco_2018_03_29.tar.gz \
    --strip-components=1 ssd_mobilenet_v2_coco_2018_03_29/frozen_inference_graph.pb
```
