from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import torch
import torch.nn.functional as F
import numpy as np
import os
from werkzeug.utils import secure_filename
import io
from PIL import Image
import base64
import logging

app = Flask(__name__)
CORS(app)

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max

# Global model
model = None
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

def load_model():
    """Load the PyTorch model"""
    global model
    try:
        model_path = 'best.pt'
        if not os.path.exists(model_path):
            logger.error(f"Model file not found at {model_path}")
            return False
        
        model = torch.load(model_path, map_location=device)
        
        # If it's a state dict, wrap it in a model
        if isinstance(model, dict) and not isinstance(model, torch.nn.Module):
            logger.info("Model is a state dict, you may need to define the architecture")
            # For demonstration, we'll keep it as is
        
        model.eval()
        logger.info(f"Model loaded successfully on device: {device}")
        return True
    except Exception as e:
        logger.error(f"Error loading model: {str(e)}")
        return False

@app.route('/', methods=['GET'])
def index():
    """Serve the web interface"""
    return send_from_directory('static', 'index.html')

@app.route('/static/<path:path>', methods=['GET'])
def serve_static(path):
    """Serve static files"""
    return send_from_directory('static', path)

@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'ok',
        'model_loaded': model is not None,
        'device': str(device),
        'cuda_available': torch.cuda.is_available()
    })

@app.route('/api/predict', methods=['POST'])
def predict():
    """Run inference on uploaded image or provided data"""
    try:
        if model is None:
            return jsonify({'error': 'Model not loaded'}), 500
        
        # Handle image upload
        if 'file' in request.files:
            file = request.files['file']
            if file.filename == '':
                return jsonify({'error': 'No file selected'}), 400
            
            if not allowed_file(file.filename):
                return jsonify({'error': 'Invalid file type'}), 400
            
            # Read and preprocess image
            img = Image.open(io.BytesIO(file.read())).convert('RGB')
            img_array = preprocess_image(img)
            
        # Handle base64 image data
        elif 'image_data' in request.json:
            image_data = request.json['image_data']
            if image_data.startswith('data:image'):
                image_data = image_data.split(',')[1]
            
            img = Image.open(io.BytesIO(base64.b64decode(image_data))).convert('RGB')
            img_array = preprocess_image(img)
        
        # Handle raw tensor data
        elif 'data' in request.json:
            data = request.json['data']
            img_array = torch.tensor(data, dtype=torch.float32).to(device)
        
        else:
            return jsonify({'error': 'No image or data provided'}), 400
        
        # Run inference
        with torch.no_grad():
            output = model(img_array)
        
        # Process output
        result = process_output(output)
        
        return jsonify({
            'success': True,
            'prediction': result,
            'device': str(device)
        })
    
    except Exception as e:
        logger.error(f"Prediction error: {str(e)}")
        return jsonify({'error': str(e)}), 500

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def preprocess_image(img, target_size=224):
    """Preprocess image for model input"""
    # Resize
    img = img.resize((target_size, target_size), Image.Resampling.LANCZOS)
    
    # Convert to tensor
    img_array = np.array(img) / 255.0
    img_array = img_array.astype(np.float32)
    
    # Normalize (ImageNet normalization)
    mean = np.array([0.485, 0.456, 0.406])
    std = np.array([0.229, 0.224, 0.225])
    img_array = (img_array - mean) / std
    
    # Convert to tensor and add batch dimension
    img_tensor = torch.from_numpy(img_array).permute(2, 0, 1).unsqueeze(0).to(device)
    
    return img_tensor

def process_output(output):
    """Process model output based on task type"""
    try:
        if isinstance(output, dict):
            # If output is a dictionary, convert tensors to lists
            result = {}
            for key, value in output.items():
                if isinstance(value, torch.Tensor):
                    result[key] = value.cpu().numpy().tolist()
                else:
                    result[key] = value
            return result
        
        elif isinstance(output, torch.Tensor):
            # Classification output
            if output.dim() == 2 and output.shape[1] > 1:
                probabilities = F.softmax(output, dim=1)
                confidence, predicted_class = torch.max(probabilities, 1)
                return {
                    'class': int(predicted_class[0]),
                    'confidence': float(confidence[0]),
                    'probabilities': probabilities[0].cpu().numpy().tolist()
                }
            # Regression or single output
            else:
                return output.cpu().numpy().tolist()
        
        else:
            return str(output)
    
    except Exception as e:
        logger.error(f"Output processing error: {str(e)}")
        return {'raw_output': str(output)}

@app.route('/api/model-info', methods=['GET'])
def model_info():
    """Get model information"""
    info = {
        'loaded': model is not None,
        'device': str(device),
        'cuda_available': torch.cuda.is_available()
    }
    
    if model is not None:
        try:
            info['model_type'] = str(type(model))
            if isinstance(model, torch.nn.Module):
                # Count parameters
                total_params = sum(p.numel() for p in model.parameters())
                trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
                info['total_parameters'] = total_params
                info['trainable_parameters'] = trainable_params
        except Exception as e:
            logger.error(f"Error getting model info: {str(e)}")
    
    return jsonify(info)

if __name__ == '__main__':
    # Load model on startup
    if load_model():
        logger.info("Model loaded successfully")
    else:
        logger.warning("Failed to load model - API will return errors")
    
    # Run Flask app
    app.run(host='0.0.0.0', port=5000, debug=False)
