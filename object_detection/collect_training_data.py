#!/usr/bin/env python3
"""
Collect training images from the HP60C camera.
Saves frames to dataset/images/ when you press SPACE.
Press Q to quit.

Usage:
  python3 collect_training_data.py --class person --out ~/Desktop/ankit/dataset
"""
import argparse
import os
import time
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2 as cv

class DataCollector(Node):
    def __init__(self, class_name, output_dir):
        super().__init__('data_collector')
        self.bridge = CvBridge()
        self.class_name = class_name
        self.img_dir = os.path.join(output_dir, 'images', 'train')
        os.makedirs(self.img_dir, exist_ok=True)
        self.count = len([f for f in os.listdir(self.img_dir) if f.endswith('.jpg')])
        self.frame = None

        self.create_subscription(
            Image,
            '/ascamera_hp60c/camera_publisher/rgb0/image',
            self._on_image, 10
        )
        self.get_logger().info(
            f'Collecting data for class: [{class_name}]\n'
            f'Output: {self.img_dir}\n'
            f'SPACE = save frame | Q = quit'
        )

    def _on_image(self, msg):
        self.frame = self.bridge.imgmsg_to_cv2(msg, 'bgr8')

    def run(self):
        while rclpy.ok():
            rclpy.spin_once(self, timeout_sec=0.03)
            if self.frame is None:
                continue

            display = self.frame.copy()
            cv.putText(display, f'Class: {self.class_name}  Saved: {self.count}',
                       (10, 30), cv.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
            cv.putText(display, 'SPACE=save  Q=quit',
                       (10, 60), cv.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 0), 1)
            cv.imshow('Data Collector - HP60C', display)

            key = cv.waitKey(1) & 0xFF
            if key == ord('q') or key == ord('Q'):
                break
            elif key == ord(' '):
                fname = os.path.join(self.img_dir,
                                     f'{self.class_name}_{self.count:05d}.jpg')
                cv.imwrite(fname, self.frame)
                self.count += 1
                print(f'  Saved: {fname}')

        cv.destroyAllWindows()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--class', dest='class_name', default='object',
                        help='Class name (e.g. person, bottle, box)')
    parser.add_argument('--out', default=os.path.expanduser(
                        '~/Desktop/ankit/dataset'),
                        help='Output dataset directory')
    args = parser.parse_args()

    rclpy.init()
    node = DataCollector(args.class_name, args.out)
    try:
        node.run()
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
