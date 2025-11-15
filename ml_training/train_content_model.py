import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
from transformers import AutoTokenizer, AutoModel, get_linear_schedule_with_warmup
import numpy as np
from pathlib import Path
from tqdm import tqdm
import json

class ContentDataset(Dataset):
    def __init__(self, texts, labels, tokenizer, max_length=256):
        self.texts = texts
        self.labels = labels
        self.tokenizer = tokenizer
        self.max_length = max_length
    
    def __len__(self):
        return len(self.texts)
    
    def __getitem__(self, idx):
        text = self.texts[idx]
        label = self.labels[idx]
        
        encoding = self.tokenizer(
            text,
            max_length=self.max_length,
            padding='max_length',
            truncation=True,
            return_tensors='pt'
        )
        
        return {
            'text': text,
            'input_ids': encoding['input_ids'].squeeze(),
            'attention_mask': encoding['attention_mask'].squeeze(),
            'label': torch.tensor(label, dtype=torch.long)
        }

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

def train_epoch(model, dataloader, optimizer, scheduler, criterion, device):
    model.train()
    total_loss = 0
    correct = 0
    total = 0
    
    progress_bar = tqdm(dataloader, desc='Training')
    
    for batch in progress_bar:
        input_ids = batch['input_ids'].to(device)
        attention_mask = batch['attention_mask'].to(device)
        labels = batch['label'].to(device)
        texts = batch['text']
        
        optimizer.zero_grad()
        
        outputs = model(input_ids, attention_mask, texts)
        loss = criterion(outputs, labels)
        
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        optimizer.step()
        scheduler.step()
        
        total_loss += loss.item()
        
        _, predicted = outputs.max(1)
        total += labels.size(0)
        correct += predicted.eq(labels).sum().item()
        
        progress_bar.set_postfix({
            'loss': f'{loss.item():.4f}',
            'acc': f'{100.*correct/total:.2f}%'
        })
    
    return total_loss / len(dataloader), 100. * correct / total

def evaluate(model, dataloader, criterion, device):
    model.eval()
    total_loss = 0
    correct = 0
    total = 0
    
    with torch.no_grad():
        for batch in tqdm(dataloader, desc='Evaluating'):
            input_ids = batch['input_ids'].to(device)
            attention_mask = batch['attention_mask'].to(device)
            labels = batch['label'].to(device)
            texts = batch['text']
            
            outputs = model(input_ids, attention_mask, texts)
            loss = criterion(outputs, labels)
            
            total_loss += loss.item()
            
            _, predicted = outputs.max(1)
            total += labels.size(0)
            correct += predicted.eq(labels).sum().item()
    
    return total_loss / len(dataloader), 100. * correct / total

def main():
    print("="*60)
    print("🚀 TRAINING CONTENT CLASSIFIER (HYBRID DISTILBERT)")
    print("="*60 + "\n")
    
    # Load synthetic data
    data_path = Path('data/synthetic_content_data.json')
    if not data_path.exists():
        print("❌ Error: synthetic_content_data.json not found!")
        print("Run generate_synthetic_data.py first.")
        return
    
    with open(data_path, 'r') as f:
        data = json.load(f)
    
    texts = data['texts']
    labels = data['labels']
    label_classes = data['label_classes']
    
    print(f"✓ Loaded {len(texts)} samples")
    print(f"✓ Classes: {label_classes}\n")
    
    # Split data
    split_idx = int(0.8 * len(texts))
    train_texts, val_texts = texts[:split_idx], texts[split_idx:]
    train_labels, val_labels = labels[:split_idx], labels[split_idx:]
    
    # Initialize tokenizer
    tokenizer = AutoTokenizer.from_pretrained('distilbert-base-uncased')
    
    # Create datasets
    train_dataset = ContentDataset(train_texts, train_labels, tokenizer)
    val_dataset = ContentDataset(val_texts, val_labels, tokenizer)
    
    train_loader = DataLoader(train_dataset, batch_size=16, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=16)
    
    # Initialize model
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    print(f"✓ Using device: {device}\n")
    
    model = ContentClassifierHybrid(num_classes=len(label_classes))
    model = model.to(device)
    
    # Training setup
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.AdamW(model.parameters(), lr=2e-5, weight_decay=0.01)
    
    total_steps = len(train_loader) * 10  # 10 epochs
    scheduler = get_linear_schedule_with_warmup(
        optimizer,
        num_warmup_steps=int(0.1 * total_steps),
        num_training_steps=total_steps
    )
    
    # Training loop
    best_val_acc = 0
    epochs = 10
    
    for epoch in range(epochs):
        print(f"\n{'='*60}")
        print(f"Epoch {epoch+1}/{epochs}")
        print('='*60)
        
        train_loss, train_acc = train_epoch(model, train_loader, optimizer, scheduler, criterion, device)
        val_loss, val_acc = evaluate(model, val_loader, criterion, device)
        
        print(f"\nTrain Loss: {train_loss:.4f} | Train Acc: {train_acc:.2f}%")
        print(f"Val Loss: {val_loss:.4f} | Val Acc: {val_acc:.2f}%")
        
        # Save best model
        if val_acc > best_val_acc:
            best_val_acc = val_acc
            save_path = Path('../saved_models')
            save_path.mkdir(exist_ok=True, parents=True)
            
            torch.save({
                'model_state_dict': model.state_dict(),
                'optimizer_state_dict': optimizer.state_dict(),
                'val_acc': val_acc,
                'epoch': epoch
            }, save_path / 'content_classifier.pth')
            
            np.save(save_path / 'content_label_classes.npy', np.array(label_classes))
            
            print(f"✅ Saved best model (Val Acc: {val_acc:.2f}%)")
    
    print(f"\n{'='*60}")
    print(f"✅ TRAINING COMPLETE!")
    print(f"Best Validation Accuracy: {best_val_acc:.2f}%")
    print('='*60)

if __name__ == '__main__':
    main()