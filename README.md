# Ear Biometric Attendance System

An advanced biometric attendance tracking system that uses ear recognition technology to identify and register student attendance. The system combines deep learning for ear feature extraction with a full-stack web application for management and monitoring.

## 🎯 Project Overview

This project implements an ear-based biometric authentication system with the following key components:

- **Backend API**: FastAPI-based REST API for student management, attendance recording, and inference
- **Frontend Application**: React + Vite web interface for enrollment, attendance marking, and reporting
- **Machine Learning Pipeline**: PyTorch-based deep learning models for ear feature extraction and recognition
- **Database**: SQLAlchemy ORM with SQLite for data persistence

### Key Features

- 👂 **Ear Recognition**: Deep learning-based ear identification using ResNet-18
- 📊 **Attendance Tracking**: Real-time attendance marking through biometric matching
- 👥 **Student Enrollment**: Multi-image enrollment for improved recognition accuracy
- 🎓 **Department Management**: Organize students by department
- 📈 **Confidence Scoring**: Similarity scores for verification confidence
- 🔒 **Secure API**: CORS-enabled, structured data validation with Pydantic
- 🎨 **Modern UI**: Responsive React frontend with real-time updates

---

## 📁 Project Structure

```
ear_biometric/
├── app/                           # FastAPI Backend Application
│   ├── main.py                    # API endpoints and application setup
│   ├── database.py                # SQLAlchemy database configuration
│   ├── models.py                  # SQLAlchemy ORM models
│   ├── schemas.py                 # Pydantic request/response schemas
│   ├── crud.py                    # Database CRUD operations
│   ├── services/                  # Business logic services
│   │   ├── embedding_service.py   # Ear embedding extraction
│   │   └── recognition_service.py # Person recognition matching
│   └── uploads/                   # User uploaded files
│       └── students/              # Student ear images
│
├── ml/                            # Machine Learning Pipeline
│   ├── training/                  # Model training scripts
│   │   ├── train_model.py
│   │   ├── preprocess_dataset.py
│   │   └── split_dataset.py
│   ├── inference/                 # Model inference scripts
│   │   ├── predict_person.py      # Batch prediction
│   │   ├── predict_single_image.py
│   │   ├── extract_embeddings.py  # Feature extraction
│   │   └── match_embeddings.py    # Embedding matching
│   ├── datasets/                  # Dataset storage
│   │   ├── processed/             # Preprocessed data
│   │   └── split/                 # Train/Val/Test splits
│   ├── embeddings/                # Generated embeddings
│   └── saved_models/              # Trained model checkpoints
│       ├── ear_resnet18_best.pth  # Best model weights
│       └── ear_resnet18_last.pth  # Last epoch weights
│
├── frontend/                      # React Frontend Application
│   ├── src/
│   │   ├── pages/                 # Page components
│   │   ├── components/            # Reusable components
│   │   ├── api/                   # API client utilities
│   │   ├── assets/                # Static assets
│   │   ├── styles/                # CSS styles
│   │   └── main.jsx               # Application entry
│   ├── package.json               # Frontend dependencies
│   ├── vite.config.js             # Vite configuration
│   └── index.html                 # HTML template
│
├── Dataset/                       # Raw image dataset
│   └── Images/                    # Person ID directories with ear images
│
├── requirements.txt               # Python dependencies
├── ear_attendance.db              # SQLite database
├── .gitignore                     # Git ignore rules
└── README.md                      # This file
```

---

## 🚀 Quick Start

### Prerequisites

- **Python 3.8+** (Recommended: Python 3.10+)
- **Node.js 16+** (for frontend)
- **Git**

### Installation

#### 1. Clone the Repository

```bash
git clone <repository-url>
cd ear_biometric
```

#### 2. Backend Setup (Python)

**Create Virtual Environment:**
```bash
# Using venv (recommended)
python3 -m venv .venv

# Activate virtual environment
# On Linux/macOS:
source .venv/bin/activate

# On Windows:
.venv\Scripts\activate
```

**Install Python Dependencies:**
```bash
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
```

**Verify Installation:**
```bash
python -c "import torch; import fastapi; import cv2; print('All dependencies installed!')"
```

#### 3. Frontend Setup (Node.js)

**Install Dependencies:**
```bash
cd frontend
npm install
```

**Verify Installation:**
```bash
npm --version
node --version
```

---

## ⚙️ Environment Setup

### Backend Environment Variables

Create a `.env` file in the project root (optional):

```env
# Database
DATABASE_URL=sqlite:///./ear_attendance.db

# API Configuration
API_TITLE=Ear Biometric Attendance System
API_VERSION=1.0.0

# Model Configuration
MODEL_PATH=ml/saved_models/ear_resnet18_best.pth
EMBEDDINGS_FILE=ml/embeddings/ear_embeddings.npz
IMAGE_SIZE=224

# Upload Configuration
UPLOAD_ROOT=app/uploads/students
MAX_UPLOAD_SIZE=10485760  # 10MB in bytes
```

### Python Requirements

The project uses the following major dependencies:

```
FastAPI==0.104.1          # Web framework
Uvicorn==0.24.0          # ASGI server
SQLAlchemy==2.0.23       # ORM database
Pydantic==2.5.0          # Data validation
PyTorch==2.0+            # Deep learning
TorchVision==0.15+       # Vision models
OpenCV-Python==4.8.0     # Image processing
NumPy==1.24.0            # Numerical computing
Pandas==2.0.0            # Data manipulation
scikit-learn==1.3.0      # Machine learning utilities
Pillow==10.0.0           # Image library
```

See `requirements.txt` for complete list.

---

## 🏃 Running the Application

### Start Backend API Server

```bash
# Make sure you're in the project root and virtual environment is activated
source .venv/bin/activate

# Run FastAPI server (development)
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# The API will be available at: http://localhost:8000
# API Docs: http://localhost:8000/docs
# Alternative Docs: http://localhost:8000/redoc
```

### Start Frontend Development Server

```bash
cd frontend

# Install dependencies (if not done already)
npm install

# Start Vite dev server
npm run dev

# The frontend will be available at: http://localhost:5173
```

### Production Build

**Frontend:**
```bash
cd frontend
npm run build
# Build output in frontend/dist/
```

**Backend:**
```bash
# Use production server like Gunicorn
pip install gunicorn
gunicorn app.main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

---

## 🤖 Machine Learning Pipeline

### 1. Dataset Preparation

**Preprocess Dataset:**
```bash
source .venv/bin/activate
cd ml
python training/preprocess_dataset.py --input Dataset/Images --output datasets/processed
```

**Split Dataset:**
```bash
python training/split_dataset.py \
  --input datasets/processed \
  --output datasets/split \
  --train 0.7 \
  --val 0.15 \
  --test 0.15
```

### 2. Model Training

**Train ResNet-18 Model:**
```bash
python training/train_model.py \
  --data-dir datasets/split \
  --epochs 50 \
  --batch-size 32 \
  --learning-rate 0.001 \
  --save-path saved_models/
```

### 3. Feature Extraction (Embedding Generation)

**Extract Embeddings for All Training Images:**
```bash
python inference/extract_embeddings.py \
  --model-path saved_models/ear_resnet18_best.pth \
  --image-dir datasets/split/train \
  --output-path embeddings/
```

### 4. Inference

**Single Image Prediction:**
```bash
python inference/predict_person.py \
  --image path/to/ear/image.jpg

# Example:
python inference/predict_person.py \
  --image "ml/datasets/split/val/001.Person_Name/001 (1).jpg"
```

**Batch Processing:**
```bash
python inference/match_embeddings.py \
  --embeddings embeddings/ear_embeddings.npz \
  --test-images datasets/split/test \
  --output results.csv
```

---

## 📡 API Endpoints

### Student Management

**Create Student:**
```bash
curl -X POST http://localhost:8000/students \
  -H "Content-Type: application/json" \
  -d '{
    "student_code": "STU001",
    "full_name": "John Doe",
    "department": "Computer Science"
  }'
```

**List All Students:**
```bash
curl http://localhost:8000/students
```

**Get Student Details:**
```bash
curl http://localhost:8000/students/1
```

### Enrollment

**Upload Ear Images for Enrollment:**
```bash
curl -X POST http://localhost:8000/students/1/enroll-images \
  -F "files=@image1.jpg" \
  -F "files=@image2.jpg" \
  -F "files=@image3.jpg"
```

### Attendance

**Record Attendance (via Image):**
```bash
curl -X POST http://localhost:8000/attendance/record \
  -F "image=@ear_image.jpg"
```

**Get Attendance Records:**
```bash
curl http://localhost:8000/attendance/records
```

**Get Student Attendance History:**
```bash
curl "http://localhost:8000/attendance/student/1"
```

### Interactive API Documentation

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

---

## 🧪 Testing

### Test Backend Inference

```bash
# Test with 5 random validation images
find ml/datasets/split/val -type f | shuf -n 5 > test_images.txt

# Run predictions on test images
source .venv/bin/activate
python ml/inference/predict_person.py --image <image_path>
```

### Test API Endpoints

```bash
# Health check
curl http://localhost:8000/

# List students
curl http://localhost:8000/students

# View API documentation
# Open http://localhost:8000/docs in browser
```

---

## 🔍 Database Schema

### Students Table
```sql
CREATE TABLE students (
  id INTEGER PRIMARY KEY,
  student_code VARCHAR UNIQUE NOT NULL,
  full_name VARCHAR NOT NULL,
  department VARCHAR,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

### Attendance Records Table
```sql
CREATE TABLE attendance (
  id INTEGER PRIMARY KEY,
  student_id INTEGER FOREIGN KEY,
  attendance_date DATE NOT NULL,
  attendance_time TIME NOT NULL,
  confidence FLOAT,
  status VARCHAR,
  matched_name VARCHAR,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

### Student Ear Images Table
```sql
CREATE TABLE student_ear_images (
  id INTEGER PRIMARY KEY,
  student_id INTEGER FOREIGN KEY NOT NULL,
  image_path TEXT NOT NULL,
  embedding_path TEXT NOT NULL,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

---

## 🛠️ Development

### Code Structure Best Practices

- **Models**: Define database schema in `app/models.py`
- **Schemas**: Define request/response validation in `app/schemas.py`
- **CRUD**: Database operations in `app/crud.py`
- **Services**: Business logic in `app/services/`
- **Main**: API routes and initialization in `app/main.py`

### Adding New Features

1. **Backend**:
   - Add model in `app/models.py`
   - Add schema in `app/schemas.py`
   - Add CRUD function in `app/crud.py`
   - Add endpoint in `app/main.py`

2. **Frontend**:
   - Create component in `frontend/src/components/`
   - Create page in `frontend/src/pages/`
   - Add API call in `frontend/src/api/`

3. **ML**:
   - Add training script in `ml/training/`
   - Add inference script in `ml/inference/`

### Running Linters

```bash
# Frontend
cd frontend
npm run lint

# Backend (optional - install pylint/flake8)
pip install pylint flake8
pylint app/
flake8 app/
```

---

## 📊 Model Information

### Architecture
- **Base Model**: ResNet-18 (pre-trained on ImageNet)
- **Feature Layer**: Average pooling after layer4 (512-dimensional embeddings)
- **Training Framework**: PyTorch
- **Loss Function**: CrossEntropyLoss
- **Optimizer**: Adam

### Performance
- **Input Size**: 224×224 pixels
- **Batch Size**: 32 (training)
- **Learning Rate**: 0.001 (Adam)
- **Number of Epochs**: 50
- **Validation Accuracy**: Typically 90%+

### Model Files
- `ear_resnet18_best.pth` (Best checkpoint - used for inference)
- `ear_resnet18_last.pth` (Last epoch checkpoint)

---

## 🐛 Troubleshooting

### Python Issues

**`ModuleNotFoundError: No module named 'torch'`**
```bash
# Reinstall PyTorch
source .venv/bin/activate
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
# Or GPU version if available
```

**`No module named 'app'`**
```bash
# Run from project root
cd /path/to/ear_biometric
python -m uvicorn app.main:app --reload
```

### Frontend Issues

**Port 5173 already in use:**
```bash
# Kill process on port 5173
lsof -ti:5173 | xargs kill -9
# Or specify different port
npm run dev -- --port 3000
```

**`npm ERR! code ERESOLVE`**
```bash
npm install --legacy-peer-deps
```

### Model Issues

**`FileNotFoundError: model file not found`**
```bash
# Ensure model files exist in saved_models/
ls -la ml/saved_models/
# Download or train model if missing
```

**CUDA out of memory:**
```bash
# Reduce batch size in training/inference
# Or use CPU
CUDA_VISIBLE_DEVICES="" python ml/inference/predict_person.py --image path/to/image.jpg
```

---

## 📝 Configuration Files

### requirements.txt
Complete list of Python dependencies with versions for reproducible installations.

### vite.config.js
Frontend build configuration, development server settings, and plugin configurations.

### eslint.config.js
Code linting rules for maintaining code quality in the frontend.

### package.json
Frontend project metadata, dependencies, and NPM scripts.

### .gitignore
Specifies which files/directories to exclude from version control (models, datasets, uploads, etc.).

---

## 👥 Authors

**Namith N**

---

**Last Updated**: April 2, 2026
**Version**: 1.0.0
