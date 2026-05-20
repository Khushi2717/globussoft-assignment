# Globussoft Assignment

Python-based data scraping and face authentication tasks.

---

## Task 1 — Amazon Laptop Scraper

Scrapes laptop listings from Amazon.in and saves results to a timestamped CSV file.

**Fields collected:** Title, Price, Rating, Ad/Organic, Image URL, Product URL

**Run:**
```bash
pip install requests beautifulsoup4 lxml
python amazon_scraper.py
```
Output: `amazon_laptops_YYYYMMDD_HHMMSS.csv`

---

## Task 2 — Face Authentication API

A FastAPI service that accepts two face images and verifies if they belong to the same person.

**Tech used:** DeepFace (VGG-Face model), FastAPI, OpenCV

### Setup

```bash
pip install -r requirements.txt
```

### Step 1 — Download the model (run once)

```bash
python train.py
```

### Step 2 — Start the API server

```bash
uvicorn main:app --reload
```

### Step 3 — Test it

Open your browser and go to:
```
http://127.0.0.1:8000/docs
```
You'll see an interactive page where you can upload two images and test the API.

### API Endpoint

**POST** `/verify`

| Parameter | Type | Description |
|-----------|------|-------------|
| image1 | file | First face image (JPG/PNG) |
| image2 | file | Second face image (JPG/PNG) |

**Response:**
```json
{
  "verification_result": "same person",
  "similarity_score": 0.87,
  "distance": 0.13,
  "face_bounding_boxes": {
    "image1": { "x": 100, "y": 80, "w": 120, "h": 130 },
    "image2": { "x": 95,  "y": 75, "w": 118, "h": 128 }
  },
  "message": "✅ Faces match! Same person."
}
```

### Quick terminal test (no server needed)

```bash
python predict.py
```
Enter paths to two images when prompted.

---

## Project Structure

```
├── amazon_scraper.py     # Task 1 — Amazon scraper
├── train.py              # Task 2 — Model setup
├── predict.py            # Task 2 — Prediction function
├── main.py               # Task 2 — FastAPI app
├── requirements.txt      # All dependencies
└── README.md             # This file
```