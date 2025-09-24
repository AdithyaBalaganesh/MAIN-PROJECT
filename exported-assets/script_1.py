# Let's create the main requirements.txt file
requirements_content = """# Core Dependencies
fastapi==0.104.1
uvicorn==0.24.0
pydantic==2.5.0
pandas==2.1.3
numpy==1.24.3
scikit-learn==1.3.2
matplotlib==3.8.2
seaborn==0.13.0
plotly==5.17.0

# MCP Framework
mcp==1.2.0
httpx==0.25.2
asyncio-mqtt==0.16.1

# Machine Learning & AI
transformers==4.36.0
torch==2.1.1
torchaudio==2.1.1
xgboost==2.0.1
lightgbm==4.1.0
joblib==1.3.2

# Audio Processing
librosa==0.10.1
soundfile==0.12.1
pydub==0.25.1
whisper==1.1.10

# Dashboard & Visualization
streamlit==1.28.2
dash==2.14.2
dash-bootstrap-components==1.5.0
bokeh==3.3.2

# Database & Storage
sqlalchemy==2.0.23
sqlite3
redis==5.0.1
pymongo==4.6.0

# Data Processing & APIs
requests==2.31.0
beautifulsoup4==4.12.2
selenium==4.16.0
celery==5.3.4

# Testing & Development
pytest==7.4.3
pytest-asyncio==0.21.1
black==23.11.0
flake8==6.1.0
mypy==1.7.1

# Production & Monitoring
gunicorn==21.2.0
prometheus-client==0.19.0
psutil==5.9.6
"""

print("📄 requirements.txt")
print("=" * 50)
print(requirements_content)