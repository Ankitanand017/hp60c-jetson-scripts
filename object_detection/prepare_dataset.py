#!/usr/bin/env python3
"""
Convert LabelMe JSON annotations → YOLO format.
Run this after annotating with LabelMe (annotate.sh).

Output structure:
  dataset/
    images/train/   images/val/
    labels/train/   labels/val/
    dataset.yaml
"""
import os
import json
import shutil
import random
import argparse
from pathlib import Path


def labelme_to_yolo(json_path, img_w, img_h, class_map):
    with open(json_path) as f:
        data = json.load(f)
    lines = []
    for shape in data.get('shapes', []):
        if shape['shape_type'] != 'rectangle':
            continue
        label = shape['label']
        if label not in class_map:
            class_map[label] = len(class_map)
        cls = class_map[label]
        (x1, y1), (x2, y2) = shape['points']
        cx = ((x1 + x2) / 2) / img_w
        cy = ((y1 + y2) / 2) / img_h
        w  = abs(x2 - x1) / img_w
        h  = abs(y2 - y1) / img_h
        lines.append(f'{cls} {cx:.6f} {cy:.6f} {w:.6f} {h:.6f}')
    return lines


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--dataset', default=os.path.expanduser(
                        '~/Desktop/ankit/dataset'))
    parser.add_argument('--val-split', type=float, default=0.15)
    args = parser.parse_args()

    root = Path(args.dataset).expanduser()
    raw_img_dir  = root / 'images' / 'train'
    raw_lbl_dir  = root / 'labels_raw'

    for split in ['train', 'val']:
        (root / 'images' / split).mkdir(parents=True, exist_ok=True)
        (root / 'labels' / split).mkdir(parents=True, exist_ok=True)

    class_map = {}
    images = sorted(raw_img_dir.glob('*.jpg')) + sorted(raw_img_dir.glob('*.png'))
    random.shuffle(images)
    val_n = max(1, int(len(images) * args.val_split))

    for i, img_path in enumerate(images):
        split = 'val' if i < val_n else 'train'
        json_path = raw_lbl_dir / (img_path.stem + '.json')

        import cv2
        img = cv2.imread(str(img_path))
        h, w = img.shape[:2]

        shutil.copy(img_path, root / 'images' / split / img_path.name)

        if json_path.exists():
            lines = labelme_to_yolo(json_path, w, h, class_map)
            lbl_path = root / 'labels' / split / (img_path.stem + '.txt')
            lbl_path.write_text('\n'.join(lines))

    classes = [k for k, _ in sorted(class_map.items(), key=lambda x: x[1])]
    yaml_content = f"""path: {root}
train: images/train
val:   images/val

nc: {len(classes)}
names: {classes}
"""
    (root / 'dataset.yaml').write_text(yaml_content)
    print(f'Done! {len(images)} images prepared.')
    print(f'Classes: {classes}')
    print(f'Dataset YAML: {root}/dataset.yaml')


if __name__ == '__main__':
    main()
