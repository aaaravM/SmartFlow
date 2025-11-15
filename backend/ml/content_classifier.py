# backend/ml/content_classifier.py

import torch
import torch.nn as nn
import numpy as np
from transformers import AutoTokenizer, AutoModel
from pathlib import Path

class ContentClassifierHybrid(nn.Module):
    def __init__(self, num_classes=6):
        super().__init__()
        self.bert = AutoModel.from_pretrained('distilbert-base-uncased')
        self.heuristic_dim = 25
        
        self.fusion = nn.Sequential(
            nn.Linear(768 + self.heuristic_dim, 384),
            nn.LayerNorm(384),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(384, 128),
            nn.LayerNorm(128),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(128, num_classes)
        )
    
    def extract_heuristic_features(self, texts):
        batch_size = len(texts)
        features = torch.zeros(batch_size, self.heuristic_dim)
        
        for i, text in enumerate(texts):
            text_len = max(len(text), 1)
            features[i, 0] = text.count(',') / text_len
            features[i, 1] = text.count('\t') / text_len
            features[i, 2] = text.count('|') / text_len
            features[i, 3] = text.count('\n') / text_len
            features[i, 4] = text.count('{') / text_len
            features[i, 5] = text.count('[') / text_len
            features[i, 6] = text.count(':') / text_len
            features[i, 7] = 1 if '"' in text and ':' in text else 0
            features[i, 8] = (text.count('def ') + text.count('function ') + text.count('class ')) / text_len
            features[i, 9] = (text.count('import ') + text.count('require(') + text.count('#include')) / text_len
            features[i, 10] = text.count('=') / text_len
            features[i, 11] = text.count(';') / text_len
            features[i, 12] = sum(c in '{}[]()' for c in text) / text_len
            features[i, 13] = 1 if text.strip().startswith('http') else 0
            features[i, 14] = text.count('://') / text_len
            features[i, 15] = text.count('.com') + text.count('.org') + text.count('.net')
            features[i, 16] = 1 if '(' in text and ')' in text and '.' in text and any(c.isdigit() for c in text) else 0
            features[i, 17] = text.count('et al')
            features[i, 18] = sum(c.isupper() for c in text) / text_len
            features[i, 19] = sum(c.isdigit() for c in text) / text_len
            features[i, 20] = len(text.split()) / 100
            features[i, 21] = len(text) / 1000
            features[i, 22] = text.count('<') + text.count('>')
            features[i, 23] = text.count('&') / text_len
            features[i, 24] = text.count('//') / text_len
        
        return features
    
    def forward(self, input_ids, attention_mask, texts):
        outputs = self.bert(input_ids=input_ids, attention_mask=attention_mask)
        bert_features = outputs.last_hidden_state[:, 0, :]
        
        heuristic_features = self.extract_heuristic_features(texts)
        heuristic_features = heuristic_features.to(bert_features.device)
        
        combined = torch.cat([bert_features, heuristic_features], dim=1)
        logits = self.fusion(combined)
        
        return logits

class ContentClassifier:
    def __init__(self, model_path="saved_models/content_classifier.pth", 
                 classes_path="saved_models/content_label_classes.npy"):
        self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
        self.max_length = 256
        
        # Load classes
        classes_path = Path(model_path).parent / "content_label_classes.npy"
        self.classes = np.load(classes_path)
        
        # Load tokenizer
        self.tokenizer = AutoTokenizer.from_pretrained('distilbert-base-uncased')
        
        # Initialize model
        self.model = ContentClassifierHybrid(num_classes=len(self.classes))
        
        # Load weights
        checkpoint = torch.load(model_path, map_location=self.device)
        self.model.load_state_dict(checkpoint['model_state_dict'])
        self.model.to(self.device)
        self.model.eval()
        
        print(f"✓ Content classifier loaded (Acc: {checkpoint.get('val_acc', 0):.2f}%)")
    
    def predict(self, text):
        with torch.no_grad():
            encoding = self.tokenizer(
                text,
                max_length=self.max_length,
                padding='max_length',
                truncation=True,
                return_tensors='pt'
            )
            
            input_ids = encoding['input_ids'].to(self.device)
            attention_mask = encoding['attention_mask'].to(self.device)
            
            logits = self.model(input_ids, attention_mask, [text])
            probs = torch.softmax(logits, dim=1)
            
            prob, idx = probs.max(1)
            predicted_class = self.classes[idx.item()]
            confidence = prob.item()
            
            all_probs = {self.classes[i]: probs[0, i].item() for i in range(len(self.classes))}
            
            return {
                'type': predicted_class,
                'confidence': confidence,
                'all_probabilities': all_probs
            }
    
    def analyze(self, text):
        prediction = self.predict(text)
        content_type = prediction['type']
        
        result = {
            'type': content_type,
            'confidence': prediction['confidence'],
            'structure': None
        }
        
        if content_type == 'table':
            result['structure'] = self._parse_table(text)
        elif content_type == 'json':
            result['structure'] = self._parse_json(text)
        elif content_type == 'code':
            result['structure'] = self._detect_language(text)
        
        return result
    
    def _parse_table(self, text):
        lines = text.strip().split('\n')
        if not lines:
            return None
        
        delimiters = [',', '\t', '|']
        delimiter = ','
        
        for delim in delimiters:
            if delim in lines[0]:
                delimiter = delim
                break
        
        rows = [line.split(delimiter) for line in lines]
        
        return {
            'rows': len(rows),
            'columns': len(rows[0]) if rows else 0,
            'delimiter': delimiter,
            'has_header': True
        }
    
    def _parse_json(self, text):
        import json
        try:
            obj = json.loads(text)
            return {
                'valid': True,
                'type': type(obj).__name__,
                'keys': list(obj.keys()) if isinstance(obj, dict) else None,
                'length': len(obj) if isinstance(obj, (list, dict)) else None
            }
        except:
            return {'valid': False}
    
    def _detect_language(self, text):
        if 'def ' in text or 'import ' in text:
            return {'language': 'python'}
        elif 'function ' in text or 'const ' in text:
            return {'language': 'javascript'}
        elif 'public class' in text:
            return {'language': 'java'}
        elif '#include' in text:
            return {'language': 'cpp'}
        else:
            return {'language': 'unknown'}