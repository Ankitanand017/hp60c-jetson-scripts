#!/bin/bash
# Open LabelMe annotation tool on collected images
# After annotating, run train_yolov8.py

DATASET_DIR="${1:-$HOME/Desktop/ankit/dataset}"

echo "Opening LabelMe for: $DATASET_DIR/images/train"
echo "Draw rectangles around objects, label them, save each image."
echo "When done, run: python3 train_yolov8.py"

labelme "$DATASET_DIR/images/train" \
  --output "$DATASET_DIR/labels_raw" \
  --autosave \
  --nodata
