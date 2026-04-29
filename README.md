# 🤖 PyTorch Model Web Deployment

A production-ready Flask application for deploying PyTorch models with a beautiful web interface. Run AI inference directly from your browser!

## ✨ Features

- 🎨 **Modern Web Interface** - Beautiful, responsive UI for image uploads and predictions
- 🚀 **Flask REST API** - Complete API for model inference
- 🐳 **Docker Support** - Containerized deployment
- 💻 **GPU Support** - Automatic CUDA detection and acceleration
- 📊 **Real-time Results** - Instant predictions with confidence scores
- 🔒 **Production Ready** - Gunicorn, CORS, error handling, and logging
- 📱 **Mobile Friendly** - Responsive design works on all devices
- ☁️ **Multi-Cloud** - Deploy to Heroku, AWS, GCP, Azure, or your own server

## 📋 Requirements

- Python 3.8+
- PyTorch 2.0+
- Docker (optional, for containerized deployment)

## 🚀 Quick Start

### Option 1: Docker (Recommended)

```bash
# Clone/navigate to project
cd path/to/project

# Run with Docker Compose
docker-compose up --build

# Open http://localhost:5000 in your browser
```

### Option 2: Local Python

```bash
# Create virtual environment
python -m venv venv

# Activate
# Windows: venv\Scripts\activate
# macOS/Linux: source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run app
python app.py

# Open http://localhost:5000
```

## 📂 Project Structure

```
.
├── app.py                 # Flask application with model inference
├── best.pt                # PyTorch model (your model file)
├── static/
│   └── index.html         # Web interface
├── requirements.txt       # Python dependencies
├── Dockerfile             # Docker container config
├── docker-compose.yml     # Local development setup
├── gunicorn_config.py     # Production WSGI config
├── Procfile               # Heroku deployment
├── .env.example           # Environment variables template
└── DEPLOYMENT.md          # Detailed deployment guide
```

## 🔌 API Endpoints

### Health Check
```bash
curl http://localhost:5000/api/health
```

**Response:**
```json
{
  "status": "ok",
  "model_loaded": true,
  "device": "cpu",
  "cuda_available": false
}
```

### Predict
```bash
curl -X POST \
  -F "file=@image.jpg" \
  http://localhost:5000/api/predict
```

**Response:**
```json
{
  "success": true,
  "prediction": {
    "class": 0,
    "confidence": 0.95,
    "probabilities": [0.95, 0.03, 0.02]
  },
  "device": "cpu"
}
```

### Model Info
```bash
curl http://localhost:5000/api/model-info
```

**Response:**
```json
{
  "loaded": true,
  "device": "cpu",
  "cuda_available": false,
  "total_parameters": 1250000,
  "trainable_parameters": 1250000
}
```

## 🌍 Deployment Guides

### Heroku
```bash
heroku login
heroku create your-app-name
git push heroku main
```

See `DEPLOYMENT.md` for detailed instructions.

### Docker
```bash
docker build -t model-inference .
docker run -p 5000:5000 model-inference
```

### AWS EC2
```bash
# SSH into instance
docker-compose up -d
```

### Google Cloud Run
```bash
gcloud run deploy model-inference \
  --source . \
  --memory 2Gi \
  --port 5000
```

See `DEPLOYMENT.md` for complete deployment options.

## ⚙️ Configuration

### Environment Variables
Copy `.env.example` to `.env` and customize:

```bash
cp .env.example .env
```

Edit `.env`:
```env
FLASK_ENV=production
MODEL_PATH=best.pt
MODEL_DEVICE=auto
CORS_ORIGINS=*
```

### Custom Model Preprocessing
Edit `preprocess_image()` in `app.py`:

```python
def preprocess_image(img, target_size=224):
    # Your preprocessing logic here
    pass
```

### Custom Output Processing
Edit `process_output()` in `app.py`:

```python
def process_output(output):
    # Your output formatting logic here
    pass
```

## 📊 Model Loading

The app supports:
- **Full models**: `torch.load('model.pt')`
- **State dicts**: Load manually and apply to your architecture
- **TorchScript**: Compiled models for faster inference

To load a state dict, modify `load_model()`:

```python
def load_model():
    global model
    model = YourModelClass()
    state = torch.load('best.pt')
    model.load_state_dict(state)
    model.eval()
```

## 🔥 GPU Acceleration

The app automatically detects and uses CUDA. To enable GPU in Docker:

```bash
docker run --gpus all -p 5000:5000 model-inference
```

Check status at `/api/health` - look for `"cuda_available": true`.

## 🐛 Troubleshooting

### Model not loading
- Ensure `best.pt` exists in project root
- Check PyTorch version compatibility
- Verify enough disk space

### Port 5000 already in use
```bash
# Windows
netstat -ano | findstr :5000
taskkill /PID <PID> /F

# macOS/Linux
lsof -ti:5000 | xargs kill -9
```

### Out of memory
- Reduce input image size
- Enable GPU
- Use model quantization
- Increase available memory

### CORS errors in browser
Edit `app.py`:
```python
CORS(app, resources={
    r"/api/*": {"origins": ["https://yourdomain.com"]}
})
```

## 📈 Performance Tips

1. **Use GPU** - 10-100x faster inference
2. **Batch requests** - Process multiple images together
3. **Cache models** - Avoid reloading
4. **Optimize input** - Smaller images = faster inference
5. **Use Gunicorn workers** - `gunicorn -w 4 app:app`
6. **Enable compression** - Reduce network transfer

## 🔐 Security

- File upload validation (images only)
- File size limits (16MB max)
- Input validation and sanitization
- CORS headers configured
- Error messages don't expose sensitive info
- Production WSGI server (Gunicorn)

For production:
- Enable HTTPS/SSL
- Restrict CORS origins
- Use environment variables for sensitive data
- Rate limiting on API endpoints
- Authentication/API keys

## 📝 Customization Examples

### Classification with Custom Classes
```python
CLASS_NAMES = {
    0: "Cat",
    1: "Dog",
    2: "Bird"
}

def process_output(output):
    confidence, predicted_class = torch.max(F.softmax(output, dim=1), 1)
    return {
        'class_name': CLASS_NAMES[int(predicted_class[0])],
        'confidence': float(confidence[0])
    }
```

### Object Detection Output
```python
def process_output(output):
    boxes, scores, labels = output
    return {
        'detections': len(boxes),
        'boxes': boxes.tolist(),
        'scores': scores.tolist(),
        'labels': labels.tolist()
    }
```

### Regression Output
```python
def process_output(output):
    return {
        'prediction': float(output[0]),
        'confidence': 0.95  # Add your confidence metric
    }
```

## 📚 Resources

- [Flask Documentation](https://flask.palletsprojects.com/)
- [PyTorch Documentation](https://pytorch.org/docs/)
- [Docker Documentation](https://docs.docker.com/)
- [Gunicorn Documentation](https://gunicorn.org/)

## 🤝 Contributing

Feel free to:
- Report issues
- Suggest improvements
- Submit pull requests
- Share deployment experiences

## 📄 License

MIT License - feel free to use for any purpose

## 🎯 Next Steps

1. ✅ Test locally with `docker-compose up`
2. ✅ Verify model predictions
3. ✅ Choose deployment platform
4. ✅ Configure environment variables
5. ✅ Deploy to production
6. ✅ Setup monitoring and logging
7. ✅ Enable SSL/HTTPS
8. ✅ Consider adding authentication

## 💡 Tips

- Monitor logs: `docker-compose logs -f`
- Test health: `curl localhost:5000/api/health`
- Check GPU: `curl localhost:5000/api/health | grep device`
- Profile inference: Add timing to `app.py`

---

**Happy Deploying! 🚀**

Built with ❤️ for the AI community
