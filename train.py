"""
train.py  —  Face Authentication
=================================
This file downloads and sets up the pre-trained face recognition model.
We are using DeepFace with the 'VGG-Face' model (trained on millions of faces).

Since we are using a pre-trained model, there is no custom training needed.
Just run this file ONCE before using the app — it downloads the model weights.

HOW TO RUN:
    python train.py
"""

import os
from deepface import DeepFace

MODEL_NAME  = "VGG-Face"   # pre-trained model we are using
DETECTOR    = "opencv"     # face detector
SAVE_PATH   = "model_info.txt"


def setup_model():
    print("=" * 55)
    print("  Face Authentication — Model Setup")
    print("=" * 55)

    print(f"\n[1/3] Loading model  : {MODEL_NAME}")
    print(f"[2/3] Face detector  : {DETECTOR}")
    print("\n  Downloading model weights (only happens once)...")
    print("  This may take 1-2 minutes on first run.\n")

    # This call forces DeepFace to download and cache the model
    try:
        model = DeepFace.build_model(MODEL_NAME)
        print("  Model loaded successfully!")
    except Exception as e:
        print(f"  Error loading model: {e}")
        return

    # Save model info to a text file so we know it's been set up
    print(f"\n[3/3] Saving model info to '{SAVE_PATH}'...")
    with open(SAVE_PATH, "w") as f:
        f.write(f"Model     : {MODEL_NAME}\n")
        f.write(f"Detector  : {DETECTOR}\n")
        f.write(f"Status    : Ready\n")

    print("\n" + "=" * 55)
    print("  Setup complete! Model is ready to use.")
    print("  You can now run:  python predict.py")
    print("              or:  uvicorn main:app --reload")
    print("=" * 55)


if __name__ == "__main__":
    setup_model()
