from pathlib import Path
from typing import Optional
import torch

class ModelManager:
    def __init__(self, model_path: Path):
        self.model_path = model_path
        self.models = {}
        self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
    
    def load_model(self, model_name: str):
        """Load a model into memory"""
        if model_name in self.models:
            return self.models[model_name]
        
        model_file = self.model_path / f"{model_name}.pth"
        
        if not model_file.exists():
            raise FileNotFoundError(f"Model {model_name} not found at {model_file}")
        
        # Import the appropriate model class
        if model_name == "content_classifier":
            from .content_classifier import ContentClassifier
            model = ContentClassifier(str(model_file))
        elif model_name == "context_detector":
            from .context_detector import ContextDetector
            model = ContextDetector(str(model_file))
        else:
            raise ValueError(f"Unknown model: {model_name}")
        
        self.models[model_name] = model
        return model
    
    def unload_model(self, model_name: str):
        """Unload a model from memory"""
        if model_name in self.models:
            del self.models[model_name]
            torch.cuda.empty_cache()
    
    def get_model(self, model_name: str):
        """Get a loaded model or load it if not in memory"""
        return self.load_model(model_name)
    
    def list_available_models(self):
        """List all available models"""
        return [f.stem for f in self.model_path.glob("*.pth")]
    
    def get_model_info(self, model_name: str):
        """Get information about a model"""
        model_file = self.model_path / f"{model_name}.pth"
        
        if not model_file.exists():
            return None
        
        checkpoint = torch.load(model_file, map_location=self.device)
        
        return {
            "name": model_name,
            "accuracy": checkpoint.get('val_acc', 0),
            "epoch": checkpoint.get('epoch', 0),
            "file_size": model_file.stat().st_size / (1024 * 1024),  # MB
        }