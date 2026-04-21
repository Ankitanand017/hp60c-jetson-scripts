#!/usr/bin/env python3
"""
HP60C Object Detection Node
Subscribes to RGB camera topic, runs SSD MobileNet V2 (COCO 90 classes),
publishes annotated image and shows live OpenCV window.

Topics:
  SUB: /ascamera_hp60c/camera_publisher/rgb0/image
  PUB: /object_detection/image
"""
import os
import rclpy
from rclpy.node import Node
import cv2 as cv
import numpy as np
from cv_bridge import CvBridge
from sensor_msgs.msg import Image

MODELS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'models')
MODEL_PATH   = os.path.join(MODELS_DIR, 'frozen_inference_graph.pb')
CONFIG_PATH  = os.path.join(MODELS_DIR, 'ssd_mobilenet_v2_coco.txt')
CLASSES_PATH = os.path.join(MODELS_DIR, 'object_detection_coco.txt')


class ObjectDetectionNode(Node):
    def __init__(self):
        super().__init__('object_detection_node')

        for p in [MODEL_PATH, CONFIG_PATH, CLASSES_PATH]:
            if not os.path.isfile(p):
                self.get_logger().error(f'Missing file: {p}')
                raise SystemExit(1)

        with open(CLASSES_PATH) as f:
            self._classes = [c.strip() for c in f.read().strip().split('\n')]
        self._colors = np.random.uniform(0, 255, size=(len(self._classes), 3))

        self._model = cv.dnn.readNet(model=MODEL_PATH, config=CONFIG_PATH,
                                     framework='TensorFlow')
        self._bridge = CvBridge()

        self._pub = self.create_publisher(Image, '/object_detection/image', 10)
        self.create_subscription(
            Image,
            '/ascamera_hp60c/camera_publisher/rgb0/image',
            self._on_image, 10
        )
        self.get_logger().info('Object detection node ready.')

    def _on_image(self, msg):
        frame = self._bridge.imgmsg_to_cv2(msg, 'bgr8')
        frame = cv.resize(frame, (640, 480))
        h, w = frame.shape[:2]

        blob = cv.dnn.blobFromImage(frame, size=(300, 300),
                                    mean=(104, 117, 123), swapRB=True)
        self._model.setInput(blob)
        output = self._model.forward()

        for det in output[0, 0, :, :]:
            conf = float(det[2])
            if conf < 0.4:
                continue
            cls_id = int(det[1]) - 1
            if cls_id < 0 or cls_id >= len(self._classes):
                continue
            label = self._classes[cls_id]
            color = self._colors[cls_id].tolist()
            x1, y1 = int(det[3] * w), int(det[4] * h)
            x2, y2 = int(det[5] * w), int(det[6] * h)
            cv.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            cv.putText(frame, f'{label} {conf:.2f}', (x1, max(y1 - 6, 10)),
                       cv.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

        cv.imshow('HP60C Object Detection', frame)
        cv.waitKey(1)

        out = self._bridge.cv2_to_imgmsg(frame, 'bgr8')
        out.header = msg.header
        self._pub.publish(out)


def main():
    rclpy.init()
    node = ObjectDetectionNode()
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
