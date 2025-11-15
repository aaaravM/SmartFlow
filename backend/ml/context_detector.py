# backend/ml/context_detector.py

import torch
import torch.nn as nn
import numpy as np
from transformers import AutoTokenizer, AutoModel
from pathlib import Path

class ContextDetectorTransformer(nn.Module):
    def __init__(self, num_classes=5):
        super().__init__()
        self.bert = AutoModel.from_pretrained('distilbert-base-uncased')
        
        self.classifier = nn.Sequential(
            nn.Dropout(0.3),
            nn.Linear(768, 256),
            nn.LayerNorm(256),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(256, 64),
            nn.ReLU(),
            nn.Linear(64, num_classes)
        )
    
    def forward(self, input_ids, attention_mask):
        outputs = self.bert(input_ids=input_ids, attention_mask=attention_mask)
        pooled = outputs.last_hidden_state[:, 0, :]
        logits = self.classifier(pooled)
        return logits

class ContextDetector:
    def __init__(self, model_path="saved_models/context_detector.pth",
                 classes_path="saved_models/context_label_classes.npy"):
        self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
        self.max_length = 128
        
        # Load classes
        classes_path = Path(model_path).parent / "context_label_classes.npy"
        self.classes = np.load(classes_path)
        
        # Load tokenizer
        self.tokenizer = AutoTokenizer.from_pretrained('distilbert-base-uncased')
        
        # Initialize model
        self.model = ContextDetectorTransformer(num_classes=len(self.classes))
        
        # Load weights
        checkpoint = torch.load(model_path, map_location=self.device)
        self.model.load_state_dict(checkpoint['model_state_dict'])
        self.model.to(self.device)
        self.model.eval()
        
        print(f"✓ Context detector loaded (Acc: {checkpoint.get('val_acc', 0):.2f}%)")
    
    def predict(self, window_title):
        with torch.no_grad():
            encoding = self.tokenizer(
                window_title,
                max_length=self.max_length,
                padding='max_length',
                truncation=True,
                return_tensors='pt'
            )
            
            input_ids = encoding['input_ids'].to(self.device)
            attention_mask = encoding['attention_mask'].to(self.device)
            
            logits = self.model(input_ids, attention_mask)
            probs = torch.softmax(logits, dim=1)
            
            prob, idx = probs.max(1)
            predicted_class = self.classes[idx.item()]
            confidence = prob.item()
            
            all_probs = {self.classes[i]: probs[0, i].item() for i in range(len(self.classes))}
            
            return {
                'app_type': predicted_class,
                'confidence': confidence,
                'all_probabilities': all_probs
            }
    
    def get_paste_affordances(self, app_type):
        affordances = {
            'email': ['html_table', 'plain_text', 'formatted_text', 'url'],
            'document': ['html_table', 'formatted_text', 'plain_text', 'citation'],
            'chat': ['code_block', 'plain_text', 'url'],
            'ide': ['code', 'json', 'plain_text'],
            'browser': ['url', 'plain_text', 'html']
        }
        
        return affordances.get(app_type, ['plain_text'])