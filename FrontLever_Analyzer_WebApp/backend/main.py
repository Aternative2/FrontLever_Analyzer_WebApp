# In backend/main.py

import cv2
import base64
import asyncio
from fastapi import FastAPI, WebSocket
from fastapi.websockets import WebSocketDisconnect
from starlette.middleware.cors import CORSMiddleware

# Import your existing analyzer and detector classes
from pose_detector import PoseDetector
from analyzer import Analyzer

app = FastAPI()

# This allows your React frontend (running on localhost:5173) to connect to the backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins for simplicity
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def read_root():
    return {"message": "Front Lever Analyzer Backend is running."}


@app.websocket("/ws/analyze")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    
    # Initialize your core components
    pose_detector = PoseDetector()
    analyzer = Analyzer()
    video_capture = cv2.VideoCapture("input/frontlever1.mp4")

    try:
        while True:
            success, frame = video_capture.read()
            if not success:
                # Loop the video for continuous demonstration
                video_capture.set(cv2.CAP_PROP_POS_FRAMES, 0)
                success, frame = video_capture.read()
                analyzer = Analyzer() # Reset analyzer on loop
            
            # 1. Process the frame with your existing logic
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            landmarks = pose_detector.find_landmarks(frame_rgb)
            
            # 2. Get the analysis data dictionary
            analysis_data = analyzer.analyze_frame(landmarks)
            
            # 3. If landmarks were found, draw them on the frame for visualization
            if landmarks:
                frame = pose_detector.draw_landmarks(frame, landmarks)

            # 4. Encode the frame to JPEG and then to Base64 text
            _, buffer = cv2.imencode('.jpg', frame)
            frame_base64 = base64.b64encode(buffer).decode('utf-8')

            # 5. Send both the image and the analysis data to the frontend
            await websocket.send_json({
                "frame": frame_base64,
                "data": analysis_data
            })
            
            # Control the frame rate
            await asyncio.sleep(1 / 30) # Stream at ~30fps

    except WebSocketDisconnect:
        print("Client disconnected.")
    finally:
        video_capture.release()

# To run the server from the 'backend' directory:
# uvicorn main:app --reload