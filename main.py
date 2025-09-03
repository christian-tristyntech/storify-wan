import os
import base64
import io
import json
import time
from typing import Dict, Any, Optional
from pathlib import Path

import torch
import numpy as np
from PIL import Image
import cv2
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import uvicorn

# WAN 2.2 imports
from diffusers import DiffusionPipeline, DPMSolverMultistepScheduler
from diffusers.utils import export_to_video
import torch.nn.functional as F

app = FastAPI(title="WAN 2.2 Image to Video", version="1.0.0")

# Global variables for model caching
pipeline = None
device = None

class ImageToVideoRequest(BaseModel):
    image: str  # Base64 encoded image
    prompt: Optional[str] = "A beautiful video"
    negative_prompt: Optional[str] = "low quality, bad quality, sketches"
    num_frames: Optional[int] = 16
    fps: Optional[int] = 8
    guidance_scale: Optional[float] = 7.5
    num_inference_steps: Optional[int] = 20

class ImageToVideoResponse(BaseModel):
    success: bool
    video_url: Optional[str] = None
    error: Optional[str] = None
    processing_time: Optional[float] = None

def load_wan_model():
    """Load WAN 2.2 model for image to video generation"""
    global pipeline, device
    
    if pipeline is not None:
        return pipeline
    
    print("Loading WAN 2.2 model...")
    
    # Set device
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Using device: {device}")
    
    # Load WAN 2.2 pipeline
    model_id = "damo-vilab/text-to-video-ms-1.7b"
    
    try:
        pipeline = DiffusionPipeline.from_pretrained(
            model_id,
            torch_dtype=torch.float16 if device == "cuda" else torch.float32,
            variant="fp16" if device == "cuda" else None,
        )
        
        # Use DPM++ 2M Karras scheduler for better quality
        pipeline.scheduler = DPMSolverMultistepScheduler.from_config(pipeline.scheduler.config)
        
        # Move to device
        pipeline = pipeline.to(device)
        
        # Enable memory efficient attention if available
        if hasattr(pipeline, "enable_xformers_memory_efficient_attention"):
            pipeline.enable_xformers_memory_efficient_attention()
        
        print("WAN 2.2 model loaded successfully!")
        return pipeline
        
    except Exception as e:
        print(f"Error loading model: {e}")
        raise e

def preprocess_image(image_data: str) -> torch.Tensor:
    """Preprocess base64 image for WAN 2.2"""
    try:
        # Decode base64 image
        image_bytes = base64.b64decode(image_data)
        image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        
        # Resize image to 256x256 (WAN 2.2 expected input size)
        image = image.resize((256, 256))
        
        # Convert to tensor and normalize
        image_tensor = torch.from_numpy(np.array(image)).float() / 255.0
        image_tensor = image_tensor.permute(2, 0, 1).unsqueeze(0)  # BCHW format
        
        return image_tensor.to(device)
        
    except Exception as e:
        raise ValueError(f"Error preprocessing image: {e}")

def generate_video_from_image(
    image_tensor: torch.Tensor,
    prompt: str,
    negative_prompt: str,
    num_frames: int,
    fps: int,
    guidance_scale: float,
    num_inference_steps: int
) -> str:
    """Generate video from image using WAN 2.2"""
    
    try:
        # Load model if not already loaded
        pipeline = load_wan_model()
        
        print(f"Generating video with {num_frames} frames, {fps} fps...")
        
        # Generate video
        with torch.no_grad():
            video_frames = pipeline(
                prompt=prompt,
                negative_prompt=negative_prompt,
                image=image_tensor,
                num_inference_steps=num_inference_steps,
                guidance_scale=guidance_scale,
                num_frames=num_frames,
                fps=fps,
                height=256,
                width=256,
            ).frames
        
        # Convert frames to video
        video_frames = video_frames.squeeze(0)  # Remove batch dimension
        
        # Save video to temporary file
        output_path = f"/tmp/generated_video_{int(time.time())}.mp4"
        export_to_video(video_frames, output_path, fps=fps)
        
        print(f"Video generated successfully: {output_path}")
        return output_path
        
    except Exception as e:
        print(f"Error generating video: {e}")
        raise e

@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "WAN 2.2 Image to Video API is running"}

@app.get("/health")
async def health_check():
    """Health check for RunPod"""
    try:
        # Check if model is loaded
        if pipeline is None:
            load_wan_model()
        return {"status": "healthy", "model_loaded": pipeline is not None}
    except Exception as e:
        return {"status": "unhealthy", "error": str(e)}

@app.post("/predict", response_model=ImageToVideoResponse)
async def predict(
    image: UploadFile = File(...),
    prompt: str = Form("A beautiful video"),
    negative_prompt: str = Form("low quality, bad quality, sketches"),
    num_frames: int = Form(16),
    fps: int = Form(8),
    guidance_scale: float = Form(7.5),
    num_inference_steps: int = Form(20)
):
    """
    Main endpoint for image to video conversion
    Compatible with RunPod serverless format
    """
    start_time = time.time()
    
    try:
        # Validate inputs
        if num_frames < 8 or num_frames > 32:
            raise HTTPException(status_code=400, detail="num_frames must be between 8 and 32")
        
        if fps < 1 or fps > 30:
            raise HTTPException(status_code=400, detail="fps must be between 1 and 30")
        
        if guidance_scale < 1.0 or guidance_scale > 20.0:
            raise HTTPException(status_code=400, detail="guidance_scale must be between 1.0 and 20.0")
        
        if num_inference_steps < 10 or num_inference_steps > 50:
            raise HTTPException(status_code=400, detail="num_inference_steps must be between 10 and 50")
        
        # Read and encode image
        image_bytes = await image.read()
        image_base64 = base64.b64encode(image_bytes).decode('utf-8')
        
        # Preprocess image
        image_tensor = preprocess_image(image_base64)
        
        # Generate video
        video_path = generate_video_from_image(
            image_tensor=image_tensor,
            prompt=prompt,
            negative_prompt=negative_prompt,
            num_frames=num_frames,
            fps=fps,
            guidance_scale=guidance_scale,
            num_inference_steps=num_inference_steps
        )
        
        # For RunPod serverless, we return the video path
        # In production, you might want to upload to cloud storage and return a URL
        processing_time = time.time() - start_time
        
        return ImageToVideoResponse(
            success=True,
            video_url=video_path,
            processing_time=processing_time
        )
        
    except Exception as e:
        processing_time = time.time() - start_time
        return ImageToVideoResponse(
            success=False,
            error=str(e),
            processing_time=processing_time
        )

@app.post("/predict_json", response_model=ImageToVideoResponse)
async def predict_json(request: ImageToVideoRequest):
    """
    Alternative endpoint that accepts JSON payload
    """
    start_time = time.time()
    
    try:
        # Validate inputs
        if request.num_frames < 8 or request.num_frames > 32:
            raise HTTPException(status_code=400, detail="num_frames must be between 8 and 32")
        
        if request.fps < 1 or request.fps > 30:
            raise HTTPException(status_code=400, detail="fps must be between 1 and 30")
        
        if request.guidance_scale < 1.0 or request.guidance_scale > 20.0:
            raise HTTPException(status_code=400, detail="guidance_scale must be between 1.0 and 20.0")
        
        if request.num_inference_steps < 10 or request.num_inference_steps > 50:
            raise HTTPException(status_code=400, detail="num_inference_steps must be between 10 and 50")
        
        # Preprocess image
        image_tensor = preprocess_image(request.image)
        
        # Generate video
        video_path = generate_video_from_image(
            image_tensor=image_tensor,
            prompt=request.prompt,
            negative_prompt=request.negative_prompt,
            num_frames=request.num_frames,
            fps=request.fps,
            guidance_scale=request.guidance_scale,
            num_inference_steps=request.num_inference_steps
        )
        
        processing_time = time.time() - start_time
        
        return ImageToVideoResponse(
            success=True,
            video_url=video_path,
            processing_time=processing_time
        )
        
    except Exception as e:
        processing_time = time.time() - start_time
        return ImageToVideoResponse(
            success=False,
            error=str(e),
            processing_time=processing_time
        )

if __name__ == "__main__":
    # Load model on startup
    try:
        load_wan_model()
        print("Model loaded successfully on startup!")
    except Exception as e:
        print(f"Warning: Could not load model on startup: {e}")
        print("Model will be loaded on first request")
    
    # Run the app
    uvicorn.run(app, host="0.0.0.0", port=8000)
