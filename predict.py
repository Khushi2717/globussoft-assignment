"""
predict.py  —  Face Authentication
====================================
This file has ONE function: compare two face images and tell if they
are the same person or different people.

HOW TO RUN (testing from terminal):
    python predict.py

You will be asked to enter paths to two images.
Example:
    Enter path to Image 1: photo1.jpg
    Enter path to Image 2: photo2.jpg
"""

from deepface import DeepFace

MODEL_NAME = "VGG-Face"   # must match what was set up in train.py
DETECTOR   = "opencv"
THRESHOLD  = 0.40         # below this distance = same person


def verify_faces(image_path_1: str, image_path_2: str) -> dict:
    """
    Compare two face images and return the result.

    Parameters:
        image_path_1 (str): File path to the first image
        image_path_2 (str): File path to the second image

    Returns:
        dict with keys:
            - result        : "same person" or "different person"
            - similarity    : float between 0 and 1 (higher = more similar)
            - distance      : raw distance score (lower = more similar)
            - face1_box     : bounding box of face in image 1
            - face2_box     : bounding box of face in image 2
            - error         : error message if something went wrong
    """
    try:
        # Step 1: Verify if both faces belong to same person
        verification = DeepFace.verify(
            img1_path   = image_path_1,
            img2_path   = image_path_2,
            model_name  = MODEL_NAME,
            detector_backend = DETECTOR,
            enforce_detection = True
        )

        distance   = verification["distance"]
        is_same    = verification["verified"]

        # Convert distance to similarity score (0 to 1, higher is better)
        similarity = round(1 - distance, 4)

        # Step 2: Get bounding boxes of detected faces
        face1_box = verification.get("facial_areas", {}).get("img1", {})
        face2_box = verification.get("facial_areas", {}).get("img2", {})

        return {
            "result"    : "same person" if is_same else "different person",
            "similarity": similarity,
            "distance"  : round(distance, 4),
            "face1_box" : face1_box,
            "face2_box" : face2_box,
            "error"     : None
        }

    except ValueError as e:
        # Usually means no face was detected in one of the images
        return {
            "result"    : "error",
            "similarity": 0.0,
            "distance"  : 1.0,
            "face1_box" : {},
            "face2_box" : {},
            "error"     : f"Face not detected: {str(e)}"
        }
    except Exception as e:
        return {
            "result"    : "error",
            "similarity": 0.0,
            "distance"  : 1.0,
            "face1_box" : {},
            "face2_box" : {},
            "error"     : str(e)
        }


# ── Run this file directly to test from terminal ──────────────────────────
if __name__ == "__main__":
    print("=" * 50)
    print("  Face Authentication — Prediction Test")
    print("=" * 50)

    img1 = input("\nEnter path to Image 1: ").strip()
    img2 = input("Enter path to Image 2: ").strip()

    print("\nComparing faces... please wait...\n")
    result = verify_faces(img1, img2)

    if result["error"]:
        print(f"[ERROR] {result['error']}")
    else:
        print(f"Result      : {result['result'].upper()}")
        print(f"Similarity  : {result['similarity'] * 100:.1f}%")
        print(f"Face 1 Box  : {result['face1_box']}")
        print(f"Face 2 Box  : {result['face2_box']}")

    print("=" * 50)