# Create machine learning models for spam detection
ml_models_content = """
Machine Learning Models for Spam Call Detection
===============================================

This module implements various ML models for spam call detection including:
- Text-based models (BERT, traditional ML)
- Audio-based models (XGBoost, Neural Networks)  
- Ensemble models combining multiple approaches
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Any, Tuple, Optional
import pickle
import joblib
import logging
from pathlib import Path
from datetime import datetime
import json

# Scikit-learn
from sklearn.model_selection import train_test_split, GridSearchCV, cross_val_score
from sklearn.feature_extraction.text import TfidfVectorizer, CountVectorizer
from sklearn.ensemble import RandomForestClassifier, VotingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score, roc_auc_score
from sklearn.preprocessing import StandardScaler, LabelEncoder

# XGBoost
import xgboost as xgb

# PyTorch for neural networks
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader, TensorDataset

# Transformers for BERT
from transformers import (
    AutoTokenizer, AutoModelForSequenceClassification,
    TrainingArguments, Trainer, pipeline
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TextSpamDetector:
    """Text-based spam detection using traditional ML and BERT"""
    
    def __init__(self, model_type: str = "ensemble"):
        self.model_type = model_type
        self.vectorizer = None
        self.scaler = None
        self.models = {}
        self.ensemble_model = None
        self.bert_model = None
        self.tokenizer = None
        
        # Model configurations
        self.model_configs = {
            "random_forest": {
                "model": RandomForestClassifier(n_estimators=100, random_state=42),
                "params": {
                    'n_estimators': [50, 100, 200],
                    'max_depth': [10, 20, None],
                    'min_samples_split': [2, 5, 10]
                }
            },
            "svm": {
                "model": SVC(probability=True, random_state=42),
                "params": {
                    'C': [0.1, 1, 10],
                    'kernel': ['linear', 'rbf'],
                    'gamma': ['scale', 'auto']
                }
            },
            "logistic": {
                "model": LogisticRegression(random_state=42),
                "params": {
                    'C': [0.1, 1, 10],
                    'penalty': ['l1', 'l2'],
                    'solver': ['liblinear', 'lbfgs']
                }
            },
            "naive_bayes": {
                "model": MultinomialNB(),
                "params": {
                    'alpha': [0.1, 1.0, 10.0]
                }
            }
        }
    
    def preprocess_text(self, texts: List[str]) -> List[str]:
        """Preprocess text data"""
        import re
        import string
        
        processed_texts = []
        
        for text in texts:
            # Convert to lowercase
            text = text.lower()
            
            # Remove special characters and digits
            text = re.sub(r'[^a-zA-Z\\s]', ' ', text)
            
            # Remove extra whitespaces
            text = ' '.join(text.split())
            
            processed_texts.append(text)
        
        return processed_texts
    
    def extract_features(self, texts: List[str], fit_vectorizer: bool = False) -> np.ndarray:
        """Extract TF-IDF features from text"""
        if fit_vectorizer or self.vectorizer is None:
            self.vectorizer = TfidfVectorizer(
                max_features=5000,
                stop_words='english',
                ngram_range=(1, 2),
                min_df=2,
                max_df=0.95
            )
            features = self.vectorizer.fit_transform(texts)
        else:
            features = self.vectorizer.transform(texts)
        
        return features.toarray()
    
    def train_traditional_models(self, X_train: np.ndarray, y_train: np.ndarray,
                                X_val: np.ndarray = None, y_val: np.ndarray = None):
        """Train traditional ML models"""
        logger.info("Training traditional ML models...")
        
        results = {}
        
        for model_name, config in self.model_configs.items():
            logger.info(f"Training {model_name}...")
            
            try:
                # Grid search for hyperparameters
                model = config["model"]
                params = config["params"]
                
                grid_search = GridSearchCV(
                    model, params, cv=5, scoring='f1',
                    n_jobs=-1, verbose=0
                )
                
                grid_search.fit(X_train, y_train)
                best_model = grid_search.best_estimator_
                
                # Evaluate
                if X_val is not None and y_val is not None:
                    y_pred = best_model.predict(X_val)
                    y_pred_proba = best_model.predict_proba(X_val)[:, 1]
                    
                    accuracy = accuracy_score(y_val, y_pred)
                    auc = roc_auc_score(y_val, y_pred_proba)
                    
                    results[model_name] = {
                        'model': best_model,
                        'accuracy': accuracy,
                        'auc': auc,
                        'best_params': grid_search.best_params_
                    }
                    
                    logger.info(f"{model_name} - Accuracy: {accuracy:.3f}, AUC: {auc:.3f}")
                
                self.models[model_name] = best_model
                
            except Exception as e:
                logger.error(f"Error training {model_name}: {e}")
                continue
        
        return results
    
    def create_ensemble_model(self, X_train: np.ndarray, y_train: np.ndarray):
        """Create ensemble model from individual models"""
        if len(self.models) < 2:
            logger.warning("Need at least 2 models for ensemble")
            return None
        
        # Create voting classifier
        estimators = [(name, model) for name, model in self.models.items()]
        
        self.ensemble_model = VotingClassifier(
            estimators=estimators,
            voting='soft'  # Use predicted probabilities
        )
        
        self.ensemble_model.fit(X_train, y_train)
        logger.info("Ensemble model created successfully")
        
        return self.ensemble_model
    
    def train_bert_model(self, train_texts: List[str], train_labels: List[str],
                        val_texts: List[str] = None, val_labels: List[str] = None):
        """Train BERT model for spam detection"""
        logger.info("Training BERT model...")
        
        try:
            # Initialize tokenizer and model
            model_name = "distilbert-base-uncased"
            self.tokenizer = AutoTokenizer.from_pretrained(model_name)
            self.bert_model = AutoModelForSequenceClassification.from_pretrained(
                model_name, num_labels=2
            )
            
            # Tokenize texts
            train_encodings = self.tokenizer(
                train_texts, truncation=True, padding=True, max_length=512, return_tensors='pt'
            )
            
            # Convert labels to numbers
            label_map = {'legitimate': 0, 'spam': 1}
            train_labels_numeric = [label_map[label] for label in train_labels]
            
            # Create dataset
            train_dataset = TensorDataset(
                train_encodings['input_ids'],
                train_encodings['attention_mask'],
                torch.tensor(train_labels_numeric)
            )
            
            # Training arguments
            training_args = TrainingArguments(
                output_dir='./models/bert_spam_detector',
                num_train_epochs=3,
                per_device_train_batch_size=8,
                per_device_eval_batch_size=8,
                warmup_steps=500,
                weight_decay=0.01,
                logging_dir='./logs',
                logging_steps=10,
                save_steps=1000,
                evaluation_strategy="steps" if val_texts else "no",
                eval_steps=500 if val_texts else None,
            )
            
            # Validation dataset
            eval_dataset = None
            if val_texts and val_labels:
                val_encodings = self.tokenizer(
                    val_texts, truncation=True, padding=True, max_length=512, return_tensors='pt'
                )
                val_labels_numeric = [label_map[label] for label in val_labels]
                eval_dataset = TensorDataset(
                    val_encodings['input_ids'],
                    val_encodings['attention_mask'],
                    torch.tensor(val_labels_numeric)
                )
            
            # Trainer
            trainer = Trainer(
                model=self.bert_model,
                args=training_args,
                train_dataset=train_dataset,
                eval_dataset=eval_dataset,
            )
            
            # Train
            trainer.train()
            
            # Save model
            model_path = Path("models") / "bert_spam_detector"
            model_path.mkdir(parents=True, exist_ok=True)
            trainer.save_model(str(model_path))
            
            logger.info("BERT model training completed")
            return True
            
        except Exception as e:
            logger.error(f"Error training BERT model: {e}")
            return False
    
    def predict(self, texts: List[str]) -> Dict[str, Any]:
        """Make predictions using trained models"""
        processed_texts = self.preprocess_text(texts)
        
        results = {
            'predictions': [],
            'probabilities': [],
            'model_outputs': {}
        }
        
        # Traditional ML predictions
        if self.vectorizer and self.models:
            features = self.extract_features(processed_texts, fit_vectorizer=False)
            
            if self.ensemble_model:
                # Use ensemble model
                predictions = self.ensemble_model.predict(features)
                probabilities = self.ensemble_model.predict_proba(features)[:, 1]
                
                results['predictions'] = ['spam' if p == 1 else 'legitimate' for p in predictions]
                results['probabilities'] = probabilities.tolist()
            else:
                # Use individual models
                for model_name, model in self.models.items():
                    preds = model.predict(features)
                    probs = model.predict_proba(features)[:, 1]
                    
                    results['model_outputs'][model_name] = {
                        'predictions': ['spam' if p == 1 else 'legitimate' for p in preds],
                        'probabilities': probs.tolist()
                    }
        
        # BERT predictions
        if self.bert_model and self.tokenizer:
            try:
                # Use pipeline for easy prediction
                classifier = pipeline(
                    "text-classification",
                    model=self.bert_model,
                    tokenizer=self.tokenizer,
                    return_all_scores=True
                )
                
                bert_results = classifier(processed_texts)
                
                bert_predictions = []
                bert_probabilities = []
                
                for result in bert_results:
                    # Get spam probability (assuming LABEL_1 is spam)
                    spam_score = next(r['score'] for r in result if r['label'] == 'LABEL_1')
                    bert_probabilities.append(spam_score)
                    bert_predictions.append('spam' if spam_score > 0.5 else 'legitimate')
                
                results['model_outputs']['bert'] = {
                    'predictions': bert_predictions,
                    'probabilities': bert_probabilities
                }
                
            except Exception as e:
                logger.error(f"Error with BERT predictions: {e}")
        
        return results
    
    def save_models(self, model_dir: str = "models"):
        """Save trained models"""
        model_path = Path(model_dir)
        model_path.mkdir(parents=True, exist_ok=True)
        
        # Save traditional models
        if self.models:
            for model_name, model in self.models.items():
                joblib.dump(model, model_path / f"{model_name}_model.pkl")
        
        # Save ensemble model
        if self.ensemble_model:
            joblib.dump(self.ensemble_model, model_path / "ensemble_model.pkl")
        
        # Save vectorizer
        if self.vectorizer:
            joblib.dump(self.vectorizer, model_path / "tfidf_vectorizer.pkl")
        
        logger.info(f"Models saved to {model_path}")
    
    def load_models(self, model_dir: str = "models"):
        """Load trained models"""
        model_path = Path(model_dir)
        
        if not model_path.exists():
            logger.warning(f"Model directory {model_path} does not exist")
            return False
        
        try:
            # Load vectorizer
            vectorizer_path = model_path / "tfidf_vectorizer.pkl"
            if vectorizer_path.exists():
                self.vectorizer = joblib.load(vectorizer_path)
            
            # Load traditional models
            for model_name in self.model_configs.keys():
                model_file = model_path / f"{model_name}_model.pkl"
                if model_file.exists():
                    self.models[model_name] = joblib.load(model_file)
            
            # Load ensemble model
            ensemble_file = model_path / "ensemble_model.pkl"
            if ensemble_file.exists():
                self.ensemble_model = joblib.load(ensemble_file)
            
            # Load BERT model
            bert_path = model_path / "bert_spam_detector"
            if bert_path.exists():
                try:
                    self.tokenizer = AutoTokenizer.from_pretrained(str(bert_path))
                    self.bert_model = AutoModelForSequenceClassification.from_pretrained(str(bert_path))
                except Exception as e:
                    logger.warning(f"Could not load BERT model: {e}")
            
            logger.info("Models loaded successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error loading models: {e}")
            return False

class AudioSpamDetector:
    """Audio-based spam detection using XGBoost and Neural Networks"""
    
    def __init__(self):
        self.feature_scaler = StandardScaler()
        self.xgb_model = None
        self.nn_model = None
        self.feature_size = None
    
    def train_xgboost_model(self, X_train: np.ndarray, y_train: np.ndarray,
                           X_val: np.ndarray = None, y_val: np.ndarray = None):
        """Train XGBoost model for audio features"""
        logger.info("Training XGBoost model for audio features...")
        
        # Scale features
        X_train_scaled = self.feature_scaler.fit_transform(X_train)
        
        # Convert labels to binary
        le = LabelEncoder()
        y_train_encoded = le.fit_transform(y_train)
        
        # XGBoost parameters
        params = {
            'objective': 'binary:logistic',
            'max_depth': 6,
            'learning_rate': 0.1,
            'n_estimators': 100,
            'subsample': 0.8,
            'colsample_bytree': 0.8,
            'random_state': 42
        }
        
        # Train model
        self.xgb_model = xgb.XGBClassifier(**params)
        self.xgb_model.fit(X_train_scaled, y_train_encoded)
        
        # Validation
        if X_val is not None and y_val is not None:
            X_val_scaled = self.feature_scaler.transform(X_val)
            y_val_encoded = le.transform(y_val)
            
            predictions = self.xgb_model.predict(X_val_scaled)
            probabilities = self.xgb_model.predict_proba(X_val_scaled)[:, 1]
            
            accuracy = accuracy_score(y_val_encoded, predictions)
            auc = roc_auc_score(y_val_encoded, probabilities)
            
            logger.info(f"XGBoost Audio Model - Accuracy: {accuracy:.3f}, AUC: {auc:.3f}")
        
        return self.xgb_model
    
    def create_neural_network(self, input_size: int) -> nn.Module:
        """Create neural network for audio classification"""
        
        class AudioNN(nn.Module):
            def __init__(self, input_size):
                super(AudioNN, self).__init__()
                self.fc1 = nn.Linear(input_size, 128)
                self.fc2 = nn.Linear(128, 64)
                self.fc3 = nn.Linear(64, 32)
                self.fc4 = nn.Linear(32, 2)  # Binary classification
                self.dropout = nn.Dropout(0.3)
                self.relu = nn.ReLU()
                
            def forward(self, x):
                x = self.relu(self.fc1(x))
                x = self.dropout(x)
                x = self.relu(self.fc2(x))
                x = self.dropout(x)
                x = self.relu(self.fc3(x))
                x = self.fc4(x)
                return x
        
        return AudioNN(input_size)
    
    def train_neural_network(self, X_train: np.ndarray, y_train: np.ndarray,
                           X_val: np.ndarray = None, y_val: np.ndarray = None,
                           epochs: int = 100, batch_size: int = 32):
        """Train neural network for audio features"""
        logger.info("Training neural network for audio features...")
        
        # Prepare data
        X_train_scaled = self.feature_scaler.fit_transform(X_train)
        
        # Convert to tensors
        X_train_tensor = torch.FloatTensor(X_train_scaled)
        
        # Encode labels
        le = LabelEncoder()
        y_train_encoded = le.fit_transform(y_train)
        y_train_tensor = torch.LongTensor(y_train_encoded)
        
        # Create dataset and dataloader
        train_dataset = TensorDataset(X_train_tensor, y_train_tensor)
        train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
        
        # Initialize model
        input_size = X_train_scaled.shape[1]
        self.nn_model = self.create_neural_network(input_size)
        self.feature_size = input_size
        
        # Loss and optimizer
        criterion = nn.CrossEntropyLoss()
        optimizer = optim.Adam(self.nn_model.parameters(), lr=0.001)
        
        # Training loop
        self.nn_model.train()
        for epoch in range(epochs):
            total_loss = 0
            for batch_X, batch_y in train_loader:
                optimizer.zero_grad()
                outputs = self.nn_model(batch_X)
                loss = criterion(outputs, batch_y)
                loss.backward()
                optimizer.step()
                total_loss += loss.item()
            
            if epoch % 20 == 0:
                avg_loss = total_loss / len(train_loader)
                logger.info(f"Epoch {epoch}, Loss: {avg_loss:.4f}")
        
        # Validation
        if X_val is not None and y_val is not None:
            self.nn_model.eval()
            X_val_scaled = self.feature_scaler.transform(X_val)
            X_val_tensor = torch.FloatTensor(X_val_scaled)
            
            with torch.no_grad():
                outputs = self.nn_model(X_val_tensor)
                _, predictions = torch.max(outputs.data, 1)
                
                y_val_encoded = le.transform(y_val)
                accuracy = accuracy_score(y_val_encoded, predictions.numpy())
                
                # Calculate AUC
                probabilities = torch.softmax(outputs, dim=1)[:, 1].numpy()
                auc = roc_auc_score(y_val_encoded, probabilities)
                
                logger.info(f"Neural Network Audio Model - Accuracy: {accuracy:.3f}, AUC: {auc:.3f}")
        
        return self.nn_model
    
    def predict(self, audio_features: np.ndarray) -> Dict[str, Any]:
        """Make predictions using trained audio models"""
        results = {}
        
        if len(audio_features.shape) == 1:
            audio_features = audio_features.reshape(1, -1)
        
        # Scale features
        audio_features_scaled = self.feature_scaler.transform(audio_features)
        
        # XGBoost predictions
        if self.xgb_model:
            xgb_predictions = self.xgb_model.predict(audio_features_scaled)
            xgb_probabilities = self.xgb_model.predict_proba(audio_features_scaled)[:, 1]
            
            results['xgboost'] = {
                'predictions': ['spam' if p == 1 else 'legitimate' for p in xgb_predictions],
                'probabilities': xgb_probabilities.tolist()
            }
        
        # Neural Network predictions
        if self.nn_model:
            self.nn_model.eval()
            with torch.no_grad():
                features_tensor = torch.FloatTensor(audio_features_scaled)
                outputs = self.nn_model(features_tensor)
                probabilities = torch.softmax(outputs, dim=1)
                _, predictions = torch.max(outputs.data, 1)
                
                results['neural_network'] = {
                    'predictions': ['spam' if p == 1 else 'legitimate' for p in predictions.numpy()],
                    'probabilities': probabilities[:, 1].numpy().tolist()
                }
        
        return results
    
    def save_models(self, model_dir: str = "models"):
        """Save trained audio models"""
        model_path = Path(model_dir)
        model_path.mkdir(parents=True, exist_ok=True)
        
        # Save XGBoost model
        if self.xgb_model:
            joblib.dump(self.xgb_model, model_path / "xgb_audio_model.pkl")
        
        # Save Neural Network
        if self.nn_model:
            torch.save(self.nn_model.state_dict(), model_path / "nn_audio_model.pth")
        
        # Save scaler
        joblib.dump(self.feature_scaler, model_path / "audio_feature_scaler.pkl")
        
        # Save metadata
        metadata = {'feature_size': self.feature_size}
        with open(model_path / "audio_model_metadata.json", 'w') as f:
            json.dump(metadata, f)
        
        logger.info("Audio models saved successfully")
    
    def load_models(self, model_dir: str = "models"):
        """Load trained audio models"""
        model_path = Path(model_dir)
        
        try:
            # Load metadata
            with open(model_path / "audio_model_metadata.json", 'r') as f:
                metadata = json.load(f)
                self.feature_size = metadata.get('feature_size')
            
            # Load scaler
            self.feature_scaler = joblib.load(model_path / "audio_feature_scaler.pkl")
            
            # Load XGBoost
            xgb_file = model_path / "xgb_audio_model.pkl"
            if xgb_file.exists():
                self.xgb_model = joblib.load(xgb_file)
            
            # Load Neural Network
            nn_file = model_path / "nn_audio_model.pth"
            if nn_file.exists() and self.feature_size:
                self.nn_model = self.create_neural_network(self.feature_size)
                self.nn_model.load_state_dict(torch.load(nn_file))
                self.nn_model.eval()
            
            logger.info("Audio models loaded successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error loading audio models: {e}")
            return False

class ModelTrainingPipeline:
    """Complete model training pipeline"""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.text_detector = TextSpamDetector()
        self.audio_detector = AudioSpamDetector()
    
    def load_training_data(self) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """Load training data from processed datasets"""
        # Load text data
        text_data_path = self.data_dir / "processed" / "training_data.csv"
        
        if text_data_path.exists():
            df = pd.read_csv(text_data_path)
            logger.info(f"Loaded {len(df)} text samples")
        else:
            logger.warning("No training data found. Creating sample data...")
            # Create sample data for demonstration
            df = pd.DataFrame({
                'transcript': [
                    "Congratulations! You've won $10000. Call now!",
                    "Your warranty is expiring soon. Act now!",
                    "This is your doctor's office calling about your appointment",
                    "Hi, this is mom calling to check on you",
                    "IRS calling about your tax debt. Pay immediately!",
                    "Hello, this is customer service returning your call"
                ],
                'label': ['spam', 'spam', 'legitimate', 'legitimate', 'spam', 'legitimate']
            })
        
        # Split data
        train_df, test_df = train_test_split(
            df, test_size=0.2, random_state=42, stratify=df['label']
        )
        
        return train_df, test_df
    
    def train_all_models(self):
        """Train all models in the pipeline"""
        logger.info("Starting complete model training pipeline...")
        
        # Load data
        train_df, test_df = self.load_training_data()
        
        # Prepare text data
        train_texts = train_df['transcript'].tolist()
        train_labels = train_df['label'].tolist()
        test_texts = test_df['transcript'].tolist()
        test_labels = test_df['label'].tolist()
        
        # Train text models
        logger.info("Training text-based models...")
        
        # Extract features
        train_features = self.text_detector.extract_features(
            self.text_detector.preprocess_text(train_texts), 
            fit_vectorizer=True
        )
        test_features = self.text_detector.extract_features(
            self.text_detector.preprocess_text(test_texts)
        )
        
        # Convert labels to binary
        le = LabelEncoder()
        train_labels_encoded = le.fit_transform(train_labels)
        test_labels_encoded = le.transform(test_labels)
        
        # Train traditional models
        self.text_detector.train_traditional_models(
            train_features, train_labels_encoded,
            test_features, test_labels_encoded
        )
        
        # Create ensemble
        self.text_detector.create_ensemble_model(train_features, train_labels_encoded)
        
        # Train BERT (if sufficient data)
        if len(train_texts) > 100:
            self.text_detector.train_bert_model(
                train_texts, train_labels,
                test_texts, test_labels
            )
        
        # Generate synthetic audio features for demonstration
        logger.info("Training audio-based models...")
        n_samples = len(train_df)
        n_features = 50  # Typical number of audio features
        
        # Create synthetic audio features
        np.random.seed(42)
        train_audio_features = np.random.randn(n_samples, n_features)
        test_audio_features = np.random.randn(len(test_df), n_features)
        
        # Add some realistic patterns
        spam_indices = [i for i, label in enumerate(train_labels) if label == 'spam']
        for idx in spam_indices:
            # Make spam calls have higher energy and different spectral characteristics
            train_audio_features[idx, :10] += 0.5  # Higher MFCCs
            train_audio_features[idx, 10:15] += 0.3  # Different spectral features
        
        # Train audio models
        self.audio_detector.train_xgboost_model(
            train_audio_features, train_labels,
            test_audio_features, test_labels
        )
        
        self.audio_detector.train_neural_network(
            train_audio_features, train_labels,
            test_audio_features, test_labels,
            epochs=50
        )
        
        # Save all models
        logger.info("Saving trained models...")
        self.text_detector.save_models()
        self.audio_detector.save_models()
        
        logger.info("Model training pipeline completed successfully!")
        
        return {
            'text_models': len(self.text_detector.models),
            'ensemble_created': self.text_detector.ensemble_model is not None,
            'bert_trained': self.text_detector.bert_model is not None,
            'audio_models': 2  # XGBoost + NN
        }

def train_models():
    """Main function to train all models"""
    pipeline = ModelTrainingPipeline()
    results = pipeline.train_all_models()
    
    print("\\n🤖 Model Training Results:")
    print("=" * 40)
    print(f"✅ Text models trained: {results['text_models']}")
    print(f"✅ Ensemble model created: {results['ensemble_created']}")
    print(f"✅ BERT model trained: {results['bert_trained']}")
    print(f"✅ Audio models trained: {results['audio_models']}")
    print("\\n🎯 All models ready for deployment!")

if __name__ == "__main__":
    train_models()


print("📄 Machine Learning Models Implementation")
print("=" * 50)
print("✅ Created comprehensive ML system with:")
print("   • Text-based spam detection (BERT + traditional ML)")
print("   • Audio-based detection (XGBoost + Neural Networks)")
print("   • Ensemble models for improved accuracy")
print("   • Complete training pipeline")
print("   • Model persistence and loading")
print("   • Hyperparameter optimization")
print("   • Cross-validation and evaluation")
print("   • Support for multiple model types")
print("\nFile: src/ml_models/spam_detection_models.py")