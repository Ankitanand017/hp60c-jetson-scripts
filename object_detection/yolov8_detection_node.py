#!/usr/bin/env python3
"""
YOLOv8 ROS2 detection node for HP60C.
Uses your trained model (or pre-trained COCO model).

Run:
  python3 yolov8_detection_node.py                        # pre-trained COCO
  python3 yolov8_detection_node.py --model best.pt        # your custom model
  python3 yolov8_detection_node.py --model best.engine    # TensorRT (fastest)

Topics:
  SUB: /ascamera_hp60c/camera_publisher/rgb0/image
  PUB: /yolo/image     (annotated)
  PUB: /yolo/detections (future: custom msg)
"""
import argparse
import os
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2 as cv

DEFAULT_MODEL = os.path.expanduser(
    '~/Desktop/ankit/training_runs/hp60c_custom/weights/best.pt')
COCO_MODEL = 'yolov8n.pt'


class YOLOv8Node(Node):
    def __init__(self, model_path, conf):
        super().__init__('yolov8_detection_node')
        from ultralytics import YOLO

        self.get_logger().info(f'Loading model: {model_path}')
        self.model = YOLO(model_path)
        self.conf  = conf
        self.bridge = CvBridge()

        self._pub = self.create_publisher(Image, '/yolo/image', 10)
        self.create_subscription(
            Image,
            '/ascamera_hp60c/camera_publisher/rgb0/image',
            self._on_image, 10
        )
        self.get_logger().info('YOLOv8 node ready.')

    def _on_image(self, msg):
        frame = self.bridge.imgmsg_to_cv2(msg, 'bgr8')
        results = self.model(frame, conf=self.conf, verbose=False)[0]
        annotated = results.plot()

        cv.imshow('YOLOv8 — HP60C', annotated)
        cv.waitKey(1)

        out = self.bridge.cv2_to_imgmsg(annotated, 'bgr8')
        out.header = msg.header
        self._pub.publish(out)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--model', default=None)
    parser.add_argument('--conf',  type=float, default=0.4)
    args = parser.parse_args()

    if args.model:
        model_path = args.model
    elif os.path.exists(DEFAULT_MODEL):
        model_path = DEFAULT_MODEL
        print(f'Using trained model: {model_path}')
    else:
        model_path = COCO_MODEL
        print(f'No trained model found. Using pre-trained COCO: {model_path}')

    rclpy.init()
    node = YOLOv8Node(model_path, args.conf)
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        cv.destroyAllWindows()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
