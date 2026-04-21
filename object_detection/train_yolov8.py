#!/usr/bin/env python3
"""
Train YOLOv8 on your custom HP60C dataset.

Steps before running:
  1. Collect images:  python3 collect_training_data.py --class <name>
  2. Annotate:        bash annotate.sh
  3. Prepare dataset: python3 prepare_dataset.py
  4. Train:           python3 train_yolov8.py

Models (smallest to largest):
  yolov8n.pt  ~4MB   fastest, for Jetson
  yolov8s.pt  ~22MB  good balance
  yolov8m.pt  ~52MB  better accuracy
"""
import os
import argparse
from pathlib import Path
from ultralytics import YOLO

DATASET_YAML = os.path.expanduser('~/Desktop/ankit/dataset/dataset.yaml')
OUTPUT_DIR   = os.path.expanduser('~/Desktop/ankit/training_runs')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--model',   default='yolov8n.pt',
                        choices=['yolov8n.pt', 'yolov8s.pt', 'yolov8m.pt'])
    parser.add_argument('--epochs',  type=int, default=50)
    parser.add_argument('--imgsz',   type=int, default=640)
    parser.add_argument('--batch',   type=int, default=8)
    parser.add_argument('--dataset', default=DATASET_YAML)
    args = parser.parse_args()

    if not Path(args.dataset).exists():
        print(f'ERROR: dataset.yaml not found at {args.dataset}')
        print('Run prepare_dataset.py first.')
        return

    print(f'Loading model: {args.model}')
    model = YOLO(args.model)

    print(f'Training for {args.epochs} epochs on {args.dataset}')
    results = model.train(
        data=args.dataset,
        epochs=args.epochs,
        imgsz=args.imgsz,
        batch=args.batch,
        device=0,            # GPU
        project=OUTPUT_DIR,
        name='hp60c_custom',
        patience=15,         # early stopping
        save=True,
        plots=True,
    )

    # Export best model to TensorRT for fast Jetson inference
    best = Path(OUTPUT_DIR) / 'hp60c_custom' / 'weights' / 'best.pt'
    if best.exists():
        print(f'\nExporting to TensorRT: {best}')
        export_model = YOLO(str(best))
        export_model.export(format='engine', device=0, half=True)
        print('TensorRT model saved as best.engine')

    print(f'\nTraining complete! Results in: {OUTPUT_DIR}/hp60c_custom/')


if __name__ == '__main__':
    main()
