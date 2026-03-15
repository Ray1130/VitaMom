import os
import pandas as pd
import torch
from torch.utils.data import DataLoader
from datasets import Dataset
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch.optim as optim

# =====================
# CACHE CONFIG
# =====================

os.environ["HF_HOME"] = "D:/hf_cache"
os.environ["HF_DATASETS_CACHE"] = "D:/hf_cache/datasets"

CACHE_DIR = "D:/hf_cache"

# =====================
# CONFIG
# =====================

MODEL_NAME = "prajjwal1/bert-tiny"
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")

LABELS = [
    "bleeding",
    "dizziness",
    "fever",
    "abdominal_pain",
    "headache",
    "vomiting",
    "swelling",
    "fatigue"
]

print(f"Using device: {DEVICE}")
print("Loading data...")

# =====================
# LOAD DATA
# =====================

train_df = pd.read_csv("data/train.csv")
test_df = pd.read_csv("data/test.csv")

train_dataset = Dataset.from_pandas(train_df)
test_dataset = Dataset.from_pandas(test_df)

# =====================
# TOKENIZER
# =====================

print("Loading tokenizer...")
tokenizer = AutoTokenizer.from_pretrained(
    MODEL_NAME,
    cache_dir=CACHE_DIR
)

def tokenize_function(examples):
    return tokenizer(
        examples["text"],
        padding="max_length",
        truncation=True,
        max_length=128
    )

print("Tokenizing data...")
train_dataset = train_dataset.map(tokenize_function, batched=True)
test_dataset = test_dataset.map(tokenize_function, batched=True)

# =====================
# FORMAT LABELS
# =====================

def format_labels(example):
    example["labels"] = [float(example[label]) for label in LABELS]
    return example

print("Formatting labels...")
train_dataset = train_dataset.map(format_labels)
test_dataset = test_dataset.map(format_labels)

# Keep only needed columns
columns_to_keep = ["input_ids", "attention_mask", "labels"]
train_dataset = train_dataset.remove_columns(
    [col for col in train_dataset.column_names if col not in columns_to_keep]
)
test_dataset = test_dataset.remove_columns(
    [col for col in test_dataset.column_names if col not in columns_to_keep]
)

train_dataset.set_format(type="torch")
test_dataset.set_format(type="torch")

# =====================
# MODEL
# =====================

print("Loading model...")
model = AutoModelForSequenceClassification.from_pretrained(
    MODEL_NAME,
    num_labels=len(LABELS),
    problem_type="multi_label_classification",
    cache_dir=CACHE_DIR
)
model.to(DEVICE)

# =====================
# TRAINING
# =====================

batch_size = 8
lr = 2e-5
epochs = 2

train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
optimizer = optim.Adam(model.parameters(), lr=lr)
loss_fn = torch.nn.BCEWithLogitsLoss()

print(f"Starting training for {epochs} epochs...")
print(f"Total batches per epoch: {len(train_loader)}")

model.train()

for epoch in range(epochs):
    total_loss = 0
    for batch_idx, batch in enumerate(train_loader):
        # Move batch to device
        input_ids = batch["input_ids"].to(DEVICE)
        attention_mask = batch["attention_mask"].to(DEVICE)
        labels = batch["labels"].to(DEVICE)
        
        # Forward pass
        optimizer.zero_grad()
        outputs = model(
            input_ids=input_ids,
            attention_mask=attention_mask
        )
        logits = outputs.logits
        
        # Compute loss
        loss = loss_fn(logits, labels)
        
        # Backward pass
        loss.backward()
        optimizer.step()
        
        total_loss += loss.item()
        
        if (batch_idx + 1) % 10 == 0:
            print(f"Epoch {epoch + 1}/{epochs}, Batch {batch_idx + 1}/{len(train_loader)}, Loss: {loss.item():.4f}")
    
    avg_loss = total_loss / len(train_loader)
    print(f"Epoch {epoch + 1} completed. Average Loss: {avg_loss:.4f}")

# =====================
# SAVE MODEL  
# =====================

print("Saving model...")
model.save_pretrained("symptom_nlp_model")
tokenizer.save_pretrained("symptom_nlp_model")

print("Training complete!")
