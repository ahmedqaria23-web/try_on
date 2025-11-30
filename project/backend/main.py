from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
import uvicorn
import cv2
import mediapipe as mp
import numpy as np
import base64
from PIL import Image
import io
import os
from utils.overlay import process_overlay

app = FastAPI()

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
app.mount("/frontend", StaticFiles(directory="../frontend"), name="frontend")
app.mount("/glasses", StaticFiles(directory="glasses"), name="glasses")

# Initialize MediaPipe
try:
    mp_face_mesh = mp.solutions.face_mesh
    face_mesh = mp_face_mesh.FaceMesh(
        static_image_mode=True,
        max_num_faces=1,
        refine_landmarks=True,
        min_detection_confidence=0.5
    )
    MEDIAPIPE_AVAILABLE = True
except Exception as e:
    print(f"MediaPipe not available: {e}")
    MEDIAPIPE_AVAILABLE = False

# Load glasses cache
glasses_cache = {}
GLASSES_DIR = "glasses"

def load_glasses(glasses_id):
    if glasses_id in glasses_cache:
        return glasses_cache[glasses_id]
    
    path = os.path.join(GLASSES_DIR, glasses_id)
    if not os.path.exists(path):
        return None
    
    try:
        img = Image.open(path).convert("RGBA")
        glasses_cache[glasses_id] = img
        return img
    except Exception as e:
        print(f"Error loading {glasses_id}: {e}")
        return None

@app.get("/")
async def root():
    return JSONResponse({"message": "Virtual Try-On API Ready. Visit /frontend/index.html"})

@app.get("/list_glasses")
async def list_glasses():
    files = [f for f in os.listdir(GLASSES_DIR) if f.endswith('.png')]
    return {"glasses": files}

@app.post("/process")
async def process(data: dict):
    try:
        image_data = data.get('image')
        glasses_id = data.get('glasses_id')
        
        if not image_data or not glasses_id:
            raise HTTPException(status_code=400, detail="Missing image or glasses_id")

        # Decode image
        header, encoded = image_data.split(",", 1)
        decoded_data = base64.b64decode(encoded)
        np_data = np.frombuffer(decoded_data, np.uint8)
        frame = cv2.imdecode(np_data, cv2.IMREAD_COLOR)

        # Load glasses
        glasses_img = load_glasses(glasses_id)
        if not glasses_img:
            raise HTTPException(status_code=404, detail="Glasses not found")

        # Process
        if MEDIAPIPE_AVAILABLE:
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = face_mesh.process(rgb_frame)

            if results.multi_face_landmarks:
                for face_landmarks in results.multi_face_landmarks:
                    process_overlay(frame, face_landmarks, glasses_img)
        else:
            print("Skipping processing: MediaPipe not loaded")

        # Encode response
        _, buffer = cv2.imencode('.jpg', frame)
        encoded_image = base64.b64encode(buffer).decode('utf-8')
        
        return {"image": f"data:image/jpeg;base64,{encoded_image}"}

    except Exception as e:
        print(f"Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
