# AI Model Web Deployment Guide

## Project Structure

```
├── app.py                 # Flask backend
├── best.pt               # PyTorch model
├── static/
│   └── index.html        # Web interface
├── Dockerfile            # Docker container config
├── docker-compose.yml    # Local development setup
├── requirements.txt      # Python dependencies
├── .dockerignore         # Files to exclude from Docker
└── README.md             # This file
```

## Quick Start (Local Development)

### Option 1: Using Docker (Recommended)

```bash
# Clone/navigate to the project directory
cd your-project-directory

# Build and run with Docker Compose
docker-compose up --build

# Access the application at http://localhost:5000
```

### Option 2: Local Python Setup

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the app
python app.py

# Access at http://localhost:5000
```

## API Endpoints

### Health Check
```
GET /api/health
Response: {
  "status": "ok",
  "model_loaded": true,
  "device": "cpu",
  "cuda_available": false
}
```

### Run Prediction
```
POST /api/predict
Content-Type: multipart/form-data

Form Parameters:
- file: <image file>

Response: {
  "success": true,
  "prediction": {
    "class": 0,
    "confidence": 0.95,
    "probabilities": [0.95, 0.03, 0.02, ...]
  },
  "device": "cpu"
}
```

### Model Information
```
GET /api/model-info
Response: {
  "loaded": true,
  "device": "cpu",
  "cuda_available": false,
  "model_type": "<class 'torch.nn.modules....'>",
  "total_parameters": 1250000,
  "trainable_parameters": 1250000
}
```

## Deployment Options

### 1. Heroku Deployment

1. Install Heroku CLI
2. Create `Procfile`:
   ```
   web: gunicorn app:app
   ```

3. Add to `requirements.txt`:
   ```
   gunicorn==20.1.0
   ```

4. Deploy:
   ```bash
   heroku login
   heroku create your-app-name
   git push heroku main
   ```

### 2. AWS EC2 Deployment

1. Launch EC2 instance (Ubuntu 20.04)
2. Connect and run:
   ```bash
   sudo apt update
   sudo apt install -y docker.io
   sudo usermod -aG docker $USER
   
   # Clone your repo and run
   docker-compose up -d
   ```

3. Configure security group to allow port 5000

### 3. Google Cloud Run (Serverless)

1. Build Docker image:
   ```bash
   gcloud builds submit --tag gcr.io/PROJECT_ID/model-inference
   ```

2. Deploy:
   ```bash
   gcloud run deploy model-inference \
     --image gcr.io/PROJECT_ID/model-inference \
     --platform managed \
     --memory 2Gi
   ```

### 4. DigitalOcean App Platform

1. Push code to GitHub
2. Connect repository to DigitalOcean App Platform
3. Create `app.yaml`:
   ```yaml
   name: model-inference
   services:
   - name: api
     github:
       repo: your-username/repo-name
       branch: main
     build_command: pip install -r requirements.txt
     run_command: python app.py
     envs:
     - key: FLASK_ENV
       value: production
     http_port: 5000
   ```

### 5. Azure App Service

1. Install Azure CLI
2. Create resource group:
   ```bash
   az group create --name myResourceGroup --location eastus
   ```

3. Create App Service Plan:
   ```bash
   az appservice plan create --name myPlan --resource-group myResourceGroup --sku B1 --is-linux
   ```

4. Create web app:
   ```bash
   az webapp create --resource-group myResourceGroup --plan myPlan --name myAppName --deployment-container-image-name my-registry.azurecr.io/model:latest
   ```

### 6. Local Server (Nginx + Gunicorn)

1. Install dependencies:
   ```bash
   sudo apt update
   sudo apt install -y python3 python3-venv nginx
   ```

2. Setup app:
   ```bash
   cd /var/www/model-api
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   pip install gunicorn
   ```

3. Create systemd service (`/etc/systemd/system/model-api.service`):
   ```ini
   [Unit]
   Description=PyTorch Model API
   After=network.target

   [Service]
   User=www-data
   WorkingDirectory=/var/www/model-api
   ExecStart=/var/www/model-api/venv/bin/gunicorn -w 4 -b 127.0.0.1:8000 app:app

   [Install]
   WantedBy=multi-user.target
   ```

4. Configure Nginx (`/etc/nginx/sites-available/model-api`):
   ```nginx
   server {
       listen 80;
       server_name your-domain.com;

       location / {
           proxy_pass http://127.0.0.1:8000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }
   }
   ```

5. Enable and start:
   ```bash
   sudo systemctl enable model-api
   sudo systemctl start model-api
   sudo systemctl enable nginx
   sudo systemctl start nginx
   ```

## Performance Optimization

### GPU Support
- The app automatically detects CUDA availability
- Ensure NVIDIA runtime is installed: `docker run --gpus all`

### Model Optimization
- Consider quantization for smaller model size
- Use model caching to reduce memory usage
- Enable mixed precision inference

### Load Balancing
- Use multiple workers with Gunicorn: `gunicorn -w 4`
- Deploy multiple instances behind a load balancer
- Use caching for repeated predictions

## Monitoring

### Logs
```bash
# Docker logs
docker-compose logs -f web

# System logs
tail -f /var/log/syslog
```

### Health Checks
```bash
curl http://localhost:5000/api/health
```

## Customization

### Modifying Model Loading
Edit the `load_model()` function in `app.py` to load your specific architecture:

```python
def load_model():
    global model
    model_path = 'best.pt'
    
    # If your model is a state dict, define and load architecture:
    # model = YourModelClass()
    # model.load_state_dict(torch.load(model_path))
    
    # Or if it's a full model:
    model = torch.load(model_path)
    model.eval()
```

### Custom Preprocessing
Edit the `preprocess_image()` function to match your training pipeline:

```python
def preprocess_image(img, target_size=224):
    # Add your custom preprocessing here
    pass
```

### Custom Output Processing
Edit the `process_output()` function to format predictions:

```python
def process_output(output):
    # Add custom output formatting here
    pass
```

## Troubleshooting

### Model Not Loading
- Check file path: `best.pt`
- Verify PyTorch version compatibility
- Check system RAM/GPU memory

### CORS Issues
- CORS is enabled for all origins (`CORS(app)`)
- Modify in `app.py` if needed:
  ```python
  CORS(app, origins=["https://your-domain.com"])
  ```

### Port Already in Use
```bash
# Kill process on port 5000
lsof -ti:5000 | xargs kill -9
```

### Out of Memory
- Reduce model batch size
- Enable GPU acceleration
- Use smaller input images

## Security Considerations

1. **File Upload Validation**: Only allows image files
2. **Size Limits**: Max 16MB file size
3. **Input Validation**: Validates image formats
4. **CORS Headers**: Configure for production domain
5. **Environment Variables**: Use `.env` for sensitive data
6. **HTTPS**: Enable SSL/TLS in production

## Next Steps

1. Test locally with Docker Compose
2. Choose deployment platform
3. Configure domain and SSL
4. Setup monitoring and logging
5. Implement API authentication if needed
6. Setup CI/CD pipeline

## Support

For issues:
1. Check logs: `docker-compose logs -f`
2. Test API health endpoint
3. Verify model file exists
4. Check CUDA availability if using GPU

Good luck with your deployment! 🚀
