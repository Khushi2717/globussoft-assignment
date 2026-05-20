"""
main.py  —  Face Authentication FastAPI Service
=================================================
This is the main API service. It accepts two face images and returns
whether they belong to the same person or not.

HOW TO RUN:
    uvicorn main:app --reload

Then open your browser and go to:
    http://127.0.0.1:8000         -> Welcome message
    http://127.0.0.1:8000/docs    -> Interactive API testing page (Swagger UI)

API ENDPOINT:
    POST /verify
        - Upload two images
        - Get back: result, similarity score, bounding boxes
"""

import shutil
import uuid
import os

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse

from predict import verify_faces

# ── App setup ────────────────────────────────────────────────────────────────
app = FastAPI(
    title       = "Face Authentication API",
    description = "Upload two face images to check if they are the same person.",
    version     = "1.0.0"
)

UPLOAD_DIR = "temp_uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)   # create temp folder if it doesn't exist


# ── Routes ───────────────────────────────────────────────────────────────────

@app.get("/")
def home():
    """Welcome route — just to confirm the server is running."""
    return {
        "message" : "Face Authentication API is running!",
        "usage"   : "Send POST request to /verify with two face images",
        "docs"    : "Visit /docs for interactive testing"
    }


@app.post("/verify")
async def verify(
    image1: UploadFile = File(..., description="First face image"),
    image2: UploadFile = File(..., description="Second face image")
):
    """
    Compare two face images and verify if they are the same person.

    - **image1**: First face image (jpg/png)
    - **image2**: Second face image (jpg/png)

    Returns verification result, similarity score, and face bounding boxes.
    """

    # Validate file types
    allowed_types = {"image/jpeg", "image/png", "image/jpg"}
    if image1.content_type not in allowed_types:
        raise HTTPException(status_code=400, detail="Image 1 must be a JPG or PNG file.")
    if image2.content_type not in allowed_types:
        raise HTTPException(status_code=400, detail="Image 2 must be a JPG or PNG file.")

    # Save uploaded images temporarily with unique names
    unique_id  = str(uuid.uuid4())[:8]
    path1 = os.path.join(UPLOAD_DIR, f"{unique_id}_img1.jpg")
    path2 = os.path.join(UPLOAD_DIR, f"{unique_id}_img2.jpg")

    try:
        # Write image 1 to disk
        with open(path1, "wb") as f:
            shutil.copyfileobj(image1.file, f)

        # Write image 2 to disk
        with open(path2, "wb") as f:
            shutil.copyfileobj(image2.file, f)

        # Run face verification
        result = verify_faces(path1, path2)

        # If there was an error during verification
        if result["error"]:
            raise HTTPException(status_code=422, detail=result["error"])

        # Return the result as JSON
        return JSONResponse(content={
            "verification_result" : result["result"],
            "similarity_score"    : result["similarity"],
            "distance"            : result["distance"],
            "face_bounding_boxes" : {
                "image1" : result["face1_box"],
                "image2" : result["face2_box"]
            },
            "message": (
                "✅ Faces match! Same person."
                if result["result"] == "same person"
                else "❌ Faces do not match. Different person."
            )
        })

    finally:
        # Always clean up temp files even if something goes wrong
        if os.path.exists(path1):
            os.remove(path1)
        if os.path.exists(path2):
            os.remove(path2)