# Quick Deployment Guide - RunPod Serverless

## 🚀 Quick Start

1. **Push to GitHub/GitLab**

   ```bash
   git add .
   git commit -m "Initial WAN 2.2 Image to Video app"
   git push origin main
   ```

2. **Deploy on RunPod**

   - Go to [RunPod Console](https://www.runpod.io/console/serverless)
   - Click "New Endpoint"
   - Select "Git Repository"
   - Connect your GitHub/GitLab account
   - Select this repository

3. **Configure Endpoint**

   - **Name**: `wan-2.2-image-to-video`
   - **GPU**: RTX 4090 (recommended) or RTX 3090
   - **Memory**: 24GB+
   - **Storage**: 50GB+
   - **Port**: 8000
   - **Health Check**: `/health`

4. **Deploy & Test**
   - Click "Deploy Endpoint"
   - Wait 5-10 minutes for build
   - Test: `curl https://your-endpoint.runpod.net/health`

## 📋 Required Resources

- **GPU**: RTX 4090/3090 (24GB VRAM) or RTX 3080 (10GB VRAM)
- **Memory**: 24GB+ system RAM
- **Storage**: 50GB+ for models and temp files
- **Network**: Port 8000 exposed

## 🔧 Environment Variables (Optional)

```
PYTHONPATH=/app
CUDA_VISIBLE_DEVICES=0
TORCH_HOME=/app/models
```

## 📱 API Usage

### Health Check

```bash
curl https://your-endpoint.runpod.net/health
```

### Image to Video (Form)

```bash
curl -X POST "https://your-endpoint.runpod.net/predict" \
  -F "image=@your_image.jpg" \
  -F "prompt=A beautiful video" \
  -F "num_frames=16" \
  -F "fps=8"
```

### Image to Video (JSON)

```bash
curl -X POST "https://your-endpoint.runpod.net/predict_json" \
  -H "Content-Type: application/json" \
  -d '{
    "image": "base64_encoded_image",
    "prompt": "A beautiful video",
    "num_frames": 16,
    "fps": 8
  }'
```

## ⚠️ Important Notes

- First request may take longer due to model loading
- Model is cached in memory for subsequent requests
- Input images are automatically resized to 256x256
- Output videos are saved as MP4 files
- Temporary files are stored in `/tmp/`

## 🆘 Troubleshooting

- **CUDA OOM**: Reduce `num_frames` or `num_inference_steps`
- **Slow Performance**: Use RTX 4090/3090 GPU
- **Build Failures**: Check RunPod logs and GPU compatibility
- **Model Loading**: Ensure sufficient storage and internet connectivity

## 📞 Support

- Check RunPod documentation
- Review application logs in RunPod console
- Test with smaller inputs first
- Verify GPU compatibility
