import json
import torch
import random
import pandas as pd
from sentence_transformers import SentenceTransformer, InputExample, losses
from torch.utils.data import DataLoader

def train_with_hard_negatives():
    data_path = 'training_data.json'
    print(f"Loading data from {data_path}...")
    with open(data_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
        
    print(f"Loaded {len(data)} training examples.")
    
    # Load NCO descriptions to align training embeddings with testing index
    nco_df = pd.read_csv("data/nco_codes.csv")
    title_to_desc = {str(row['nco_title']).strip().lower(): str(row['nco_description']).strip() 
                     for _, row in nco_df.iterrows()}

    def get_full_text(title):
        title_stripped = str(title).strip()
        desc = title_to_desc.get(title_stripped.lower(), "")
        if desc:
            return f"{title_stripped} {desc}"
        return title_stripped
    
    # Prepare training examples suitable for MultipleNegativesRankingLoss
    # Format: texts = [Anchor (query), Positive (correct job), Hard Negative 1, Hard Negative 2...]
    train_examples = []
    
    for row in data:
        query = row.get("query", "")
        raw_positive = row.get("positive_job", "")
        hard_negatives = row.get("hard_negatives", [])
        
        # We need at least query and positive
        if not query or not raw_positive:
            continue
            
        positive = get_full_text(raw_positive)
        texts = [query, positive]
        
        # Add hard negatives, ensuring they aren't empty and are distinct from positive
        valid_negatives = [get_full_text(n) for n in hard_negatives if n and n != raw_positive]
        texts.extend(valid_negatives)
        
        # Only add valid examples
        if len(texts) >= 2:
            train_examples.append(InputExample(texts=texts))

    print(f"Prepared {len(train_examples)} InputExample objects for MultipleNegativesRankingLoss.")
    
    # Shuffle data
    random.shuffle(train_examples)

    # Load base model
    model_name = 'all-MiniLM-L6-v2'
    print(f"Loading base model: {model_name}")
    model = SentenceTransformer(model_name)
    
    # Recommend batch size depending on available memory. 
    # For MultipleNegativesRankingLoss, higher batch size provides more in-batch negatives.
    # 16 is a good default for common environments.
    batch_size = 16
    train_dataloader = DataLoader(train_examples, shuffle=True, batch_size=batch_size)
    
    # MultipleNegativesRankingLoss naturally handles [anchor, positive, hard_neg_1, ...]
    print("Initializing MultipleNegativesRankingLoss...")
    train_loss = losses.MultipleNegativesRankingLoss(model)
    
    output_path = 'models/fine_tuned_nco_model_triplet'
    
    # Train
    print("Starting training with hard negatives...")
    epochs = 10  # Standard for fine-tuning on top of pre-trained
    model.fit(
        train_objectives=[(train_dataloader, train_loss)],
        epochs=epochs,
        warmup_steps=int(len(train_dataloader) * 0.1),  # 10% warmup
        output_path=output_path,
        show_progress_bar=True
    )
    
    print(f"Training complete! Model saved to {output_path}")

if __name__ == "__main__":
    train_with_hard_negatives()
