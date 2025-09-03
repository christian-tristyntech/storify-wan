# WAN 2.2 Image to Video Serverless App

A serverless application for converting images to videos using WAN 2.2 (Text-to-Video-MS-1.7B) model, designed for deployment on RunPod serverless infrastructure.

## Features

- **Image to Video Conversion**: Transform static images into dynamic videos
- **WAN 2.2 Model**: Uses the latest Text-to-Video-MS-1.7B model for high-quality video generation
- **Serverless Architecture**: Optimized for RunPod serverless deployment
- **GPU Acceleration**: Full CUDA support for fast inference
- **RESTful API**: Clean FastAPI endpoints for easy integration
- **Configurable Parameters**: Customize video length, FPS, quality, and prompts

## Technical Specifications

- **Model**: Text-to-Video-MS-1.7B (WAN 2.2)
- **Input**: RGB images (automatically resized to 256x256)
- **Output**: MP4 videos with configurable frame count and FPS
- **Framework**: FastAPI + PyTorch
- **GPU**: CUDA 11.8 compatible
- **Memory**: 24GB+ recommended

## API Endpoints

### Health Check

- `GET /` - Basic health check
- `GET /health` - Detailed health status with model loading info

### Main Endpoints

- `POST /predict` - Form-based image upload with parameters
- `POST /predict_json` - JSON payload with base64 encoded image

### Parameters

| Parameter             | Type        | Range    | Default                              | Description                           |
| --------------------- | ----------- | -------- | ------------------------------------ | ------------------------------------- |
| `image`               | File/string | -        | Required                             | Input image (file upload or base64)   |
| `prompt`              | string      | -        | "A beautiful video"                  | Text description for video generation |
| `negative_prompt`     | string      | -        | "low quality, bad quality, sketches" | What to avoid in generation           |
| `num_frames`          | int         | 8-32     | 16                                   | Number of video frames                |
| `fps`                 | int         | 1-30     | 8                                    | Frames per second                     |
| `guidance_scale`      | float       | 1.0-20.0 | 7.5                                  | Generation guidance strength          |
| `num_inference_steps` | int         | 10-50    | 20                                   | Number of denoising steps             |

## Local Development

### Prerequisites

- Python 3.10+
- CUDA-compatible GPU (for local testing)
- Docker (for containerized testing)

### Installation

1. Clone the repository:

```bash
git clone <your-repo-url>
cd storify-wan
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Run the application:

```bash
python main.py
```

The API will be available at `http://localhost:8000`

### Testing Locally

1. **Health Check**:

```bash
curl http://localhost:8000/health
```

2. **Image to Video Conversion**:

```bash
curl -X POST "http://localhost:8000/predict" \
  -F "image=@your_image.jpg" \
  -F "prompt=A beautiful sunset video" \
  -F "num_frames=16" \
  -F "fps=8"
```

## RunPod Deployment

### 1. Repository Setup

1. Push your code to GitHub/GitLab
2. Ensure the repository contains:
   - `main.py` - Main application
   - `requirements.txt` - Python dependencies
   - `Dockerfile` - Container configuration
   - `runpod.yaml` - RunPod configuration

### 2. RunPod Configuration

1. **GPU Requirements**: The app requires at least 24GB GPU memory

   - Recommended: RTX 4090, RTX 3090, or A100
   - Minimum: RTX 3080 (10GB) with reduced model precision

2. **Memory**: 24GB+ system memory recommended

3. **Storage**: 50GB+ for model caching and temporary files

### 3. Deployment Steps

1. **Connect Repository**:

   - Go to RunPod Console
   - Navigate to Serverless
   - Click "New Endpoint"
   - Select "Git Repository"
   - Connect your GitHub/GitLab account
   - Select the `storify-wan` repository

2. **Configure Endpoint**:

   - **Name**: `wan-2.2-image-to-video`
   - **GPU**: Select appropriate GPU type
   - **Memory**: 24GB+
   - **Storage**: 50GB+
   - **Port**: 8000
   - **Health Check**: `/health`

3. **Environment Variables** (optional):

   ```
   PYTHONPATH=/app
   CUDA_VISIBLE_DEVICES=0
   TORCH_HOME=/app/models
   ```

4. **Deploy**:
   - Click "Deploy Endpoint"
   - Wait for build and deployment (5-10 minutes)
   - Note the endpoint URL

### 4. Post-Deployment

1. **Test Health Check**:

```bash
curl https://your-endpoint-url.runpod.net/health
```

2. **Test Image Conversion**:

```bash
curl -X POST "https://your-endpoint-url.runpod.net/predict" \
  -F "image=@test_image.jpg" \
  -F "prompt=A beautiful video"
```

## Usage Examples

### Python Client

```python
import requests
import base64

# Load and encode image
with open("image.jpg", "rb") as f:
    image_data = base64.b64encode(f.read()).decode()

# Prepare request
payload = {
    "image": image_data,
    "prompt": "A beautiful sunset video with clouds moving",
    "negative_prompt": "low quality, bad quality, sketches",
    "num_frames": 24,
    "fps": 12,
    "guidance_scale": 7.5,
    "num_inference_steps": 25
}

# Send request
response = requests.post(
    "https://your-endpoint-url.runpod.net/predict_json",
    json=payload
)

result = response.json()
if result["success"]:
    print(f"Video generated: {result['video_url']}")
    print(f"Processing time: {result['processing_time']:.2f}s")
else:
    print(f"Error: {result['error']}")
```

### JavaScript/Node.js Client

```javascript
const FormData = require("form-data");
const fs = require("fs");

const form = new FormData();
form.append("image", fs.createReadStream("image.jpg"));
form.append("prompt", "A beautiful sunset video");
form.append("num_frames", "24");
form.append("fps", "12");

fetch("https://your-endpoint-url.runpod.net/predict", {
  method: "POST",
  body: form,
})
  .then((response) => response.json())
  .then((result) => {
    if (result.success) {
      console.log(`Video generated: ${result.video_url}`);
      console.log(`Processing time: ${result.processing_time}s`);
    } else {
      console.error(`Error: ${result.error}`);
    }
  });
```

## Performance Optimization

### Model Loading

- Model is loaded once and cached in memory
- First request may take longer due to model loading
- Subsequent requests are faster

### Memory Management

- Uses `torch.float16` on GPU for memory efficiency
- Enables xformers memory-efficient attention when available
- Automatic garbage collection after each request

### GPU Utilization

- Single GPU instance per request
- Configurable concurrency in RunPod settings
- Monitor GPU memory usage for optimal performance

## Troubleshooting

### Common Issues

1. **CUDA Out of Memory**:

   - Reduce `num_frames` or `num_inference_steps`
   - Use smaller input image resolution
   - Check GPU memory availability

2. **Model Loading Failures**:

   - Verify internet connectivity for model download
   - Check available storage space
   - Ensure CUDA compatibility

3. **Slow Performance**:
   - Use appropriate GPU type (RTX 4090 recommended)
   - Optimize batch size and inference steps
   - Monitor system resources

### Logs and Monitoring

- Check RunPod endpoint logs for detailed error messages
- Monitor GPU utilization and memory usage
- Use `/health` endpoint for status checks

## Security Considerations

- Input validation for all parameters
- File size limits for image uploads
- Temporary file cleanup
- Rate limiting (configure in RunPod)
- HTTPS enforcement in production

## Cost Optimization

- Use appropriate GPU type for your needs
- Configure auto-scaling based on demand
- Monitor usage patterns and adjust resources
- Consider spot instances for non-critical workloads

## Support

For issues and questions:

1. Check RunPod documentation
2. Review application logs
3. Test with smaller inputs first
4. Verify GPU compatibility

## License

[Your License Here]

## Contributing

[Your Contributing Guidelines Here]
