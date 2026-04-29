# ⚡ Quick Start Guide

## 5-Minute Setup

### 1️⃣ Local Development (Docker)
```bash
# Everything is ready! Just run:
docker-compose up --build

# Then open: http://localhost:5000
```

### 2️⃣ Local Development (Python)
```bash
# Create environment
python -m venv venv
source venv/bin/activate  # or: venv\Scripts\activate on Windows

# Install & run
pip install -r requirements.txt
python app.py

# Open: http://localhost:5000
```

### 3️⃣ Verify It Works
```bash
# In another terminal:
python test_deployment.py
```

## 🌍 Deploy to Production

### Option A: Heroku (Easiest)
```bash
heroku login
heroku create your-app-name
git push heroku main
# Done! Your app is live at: https://your-app-name.herokuapp.com
```

### Option B: Docker (Any Cloud)
```bash
# Build image
docker build -t model-inference .

# Run locally
docker run -p 5000:5000 model-inference

# Push to Docker Hub
docker tag model-inference your-username/model-inference:latest
docker push your-username/model-inference:latest
```

### Option C: Google Cloud Run
```bash
# Deploy directly
gcloud run deploy model-api \
  --source . \
  --memory 2Gi \
  --allow-unauthenticated
```

### Option D: AWS EC2
1. Launch Ubuntu instance
2. SSH in and run:
   ```bash
   sudo apt install docker.io
   docker-compose up -d
   ```

## 📚 Files Included

| File | Purpose |
|------|---------|
| `app.py` | Flask backend with model inference |
| `static/index.html` | Beautiful web interface |
| `best.pt` | Your PyTorch model |
| `requirements.txt` | Python dependencies |
| `Dockerfile` | Container configuration |
| `docker-compose.yml` | Local dev setup |
| `gunicorn_config.py` | Production WSGI config |
| `Procfile` | Heroku deployment |
| `README.md` | Full documentation |
| `DEPLOYMENT.md` | Detailed deployment guide |
| `test_deployment.py` | Test script |

## 🎯 What You Can Do

✅ Upload images to test your model  
✅ Get instant predictions with confidence scores  
✅ Use REST API from other applications  
✅ Deploy to any cloud platform  
✅ Scale to handle thousands of requests  
✅ Monitor GPU/CPU usage  

## 🔧 Customize

### Change Model Input Size
Edit `preprocess_image()` in `app.py`:
```python
def preprocess_image(img, target_size=224):  # Change 224 to your size
```

### Change Model Loading
Edit `load_model()` in `app.py`:
```python
def load_model():
    global model
    model = YourModel()  # Load your specific architecture
    model.load_state_dict(torch.load('best.pt'))
```

### Change Output Processing
Edit `process_output()` in `app.py`:
```python
def process_output(output):
    # Format predictions your way
```

## 📞 API Usage Examples

### Python
```python
import requests

# Upload image
with open('image.jpg', 'rb') as f:
    files = {'file': f}
    response = requests.post('http://localhost:5000/api/predict', files=files)
    print(response.json())
```

### JavaScript/Web
```javascript
const formData = new FormData();
formData.append('file', fileInput.files[0]);

const response = await fetch('/api/predict', {
    method: 'POST',
    body: formData
});

const result = await response.json();
console.log(result.prediction);
```

### cURL
```bash
curl -F "file=@image.jpg" http://localhost:5000/api/predict
```

## ✅ Verification Checklist

- [ ] Model loads successfully
- [ ] Web interface is responsive
- [ ] Test image uploads work
- [ ] Predictions return correct format
- [ ] GPU is detected (if available)
- [ ] API responds to health checks
- [ ] Deploy to chosen platform

## 🆘 Common Issues

| Issue | Solution |
|-------|----------|
| Port 5000 in use | `lsof -ti:5000 \| xargs kill -9` |
| Module not found | `pip install -r requirements.txt` |
| Model not loading | Check `best.pt` exists in project root |
| Out of memory | Use GPU or reduce image size |
| CORS errors | Edit CORS origins in `app.py` |

## 📈 Next Steps

1. **Test locally** - Run `docker-compose up`
2. **Verify predictions** - Upload a test image
3. **Choose platform** - See DEPLOYMENT.md
4. **Configure domain** - Setup your custom URL
5. **Enable HTTPS** - Add SSL certificate
6. **Add monitoring** - Setup logging/alerting
7. **Optimize** - Cache, batch, quantize models

## 🚀 You're Ready!

Your model is now ready for production deployment. Pick your favorite platform and go live! 

Need help? Check:
- `README.md` - Full documentation
- `DEPLOYMENT.md` - Detailed deployment guides
- `test_deployment.py` - Verify everything works

---

**Good luck! 🎉**
