"""
Automated training system that learns from user interactions
"""
import pandas as pd
from datetime import datetime
from sentence_transformers import SentenceTransformer, InputExample, losses
from torch.utils.data import DataLoader
import os

class AutoTrainer:
    def __init__(self, feedback_file='data/user_feedback.csv', model_name='all-MiniLM-L6-v2'):
        self.feedback_file = feedback_file
        self.model_name = model_name
        self.model = None
        
    def collect_feedback_automatically(self):
        """Load feedback data collected from user interactions"""
        if not os.path.exists(self.feedback_file):
            print("No feedback data found yet. Users need to interact with the system first.")
            return None
        
        df = pd.read_csv(self.feedback_file)
        print(f"Found {len(df)} user interactions")
        return df
    
    def prepare_training_data(self, feedback_df):
        """Convert user feedback into training examples"""
        training_examples = []
        
        # Group by query to find which jobs users selected
        for query, group in feedback_df.groupby('query'):
            # Get the jobs users clicked on (positive examples)
            selected_jobs = group[group['was_helpful'] == True]
            
            for _, row in selected_jobs.iterrows():
                # Create positive pair: query -> selected job
                training_examples.append(InputExample(
                    texts=[query, row['selected_job_title']],
                    label=1.0  # High similarity
                ))
        
        print(f"Created {len(training_examples)} training examples")
        return training_examples
    
    def train_from_feedback(self, min_examples=50):
        """Automatically train model from collected feedback"""
        # Load feedback
        feedback_df = self.collect_feedback_automatically()
        if feedback_df is None or len(feedback_df) < min_examples:
            print(f"Need at least {min_examples} feedback examples. Current: {len(feedback_df) if feedback_df is not None else 0}")
            return False
        
        # Prepare training data
        train_examples = self.prepare_training_data(feedback_df)
        if len(train_examples) < 10:
            print("Not enough positive examples to train")
            return False
        
        # Load base model
        print(f"Loading base model: {self.model_name}")
        self.model = SentenceTransformer(self.model_name)
        
        # Create DataLoader
        train_dataloader = DataLoader(train_examples, shuffle=True, batch_size=16)
        
        # Define loss
        train_loss = losses.CosineSimilarityLoss(self.model)
        
        # Train
        print("Starting training...")
        self.model.fit(
            train_objectives=[(train_dataloader, train_loss)],
            epochs=5,
            warmup_steps=50,
            output_path='models/auto_trained_model',
            show_progress_bar=True
        )
        
        print("✓ Training complete! Model saved to models/auto_trained_model")
        print("Update semantic_model.py to use: model_name='models/auto_trained_model'")
        return True
    
    def schedule_auto_training(self, check_interval_hours=24):
        """Schedule automatic retraining when enough new data is collected"""
        import time
        
        print(f"Auto-training scheduler started. Checking every {check_interval_hours} hours...")
        
        while True:
            feedback_df = self.collect_feedback_automatically()
            
            if feedback_df is not None and len(feedback_df) >= 50:
                print(f"\n{len(feedback_df)} feedback examples collected. Starting training...")
                success = self.train_from_feedback()
                
                if success:
                    # Archive processed feedback
                    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                    archive_file = f'data/feedback_archive_{timestamp}.csv'
                    feedback_df.to_csv(archive_file, index=False)
                    
                    # Clear feedback file for new data
                    pd.DataFrame(columns=feedback_df.columns).to_csv(self.feedback_file, index=False)
                    print(f"Feedback archived to {archive_file}")
            
            
            # Wait before next check
            time.sleep(check_interval_hours * 3600)

    def train_from_synthetic_data(self, data_path='data/auto_generated_training.csv', use_full_dataset=False, epochs=1, limit=None):
        """Train model using auto-generated data"""
        if not os.path.exists(data_path):

            print(f"Data file not found: {data_path}")
            return False

        print(f"Loading training data from {data_path}...")
        df = pd.read_csv(data_path)
        
        if limit:
            print(f"Limiting dataset to {limit} examples as requested.")
            df = df.sample(n=min(limit, len(df)), random_state=42)
        elif not use_full_dataset and len(df) > 3000:
            print(f"Dataset too large ({len(df)}). Sampling 3k high-quality examples for speed...")
            # Ensure text columns are strings to avoid TypeError with len()
            df['description'] = df['description'].fillna('').astype(str)
            df['correct_job_title'] = df['correct_job_title'].fillna('').astype(str)
            
            # Calculate description length to identify rich PDF data
            df['desc_len'] = df['description'].apply(len)
            df['title_len'] = df['correct_job_title'].apply(len)
            
            # Prioritize rows where description is significantly longer than title (likely real PDF data)
            # (Synthetic data corresponds to description == title)
            rich_data = df[df['desc_len'] > df['title_len'] + 5]
            synthetic_data = df[df['desc_len'] <= df['title_len'] + 5]
            
            print(f"Found {len(rich_data)} rich examples and {len(synthetic_data)} synthetic examples")
            
            # Take all rich data
            sampled_df = rich_data.copy()
            
            # Fill remaining spots with synthetic data
            remaining_slots = 3000 - len(sampled_df)
            if remaining_slots > 0 and not synthetic_data.empty:
                 synthetic_sample = synthetic_data.sample(n=min(remaining_slots, len(synthetic_data)), random_state=42)
                 sampled_df = pd.concat([sampled_df, synthetic_sample])
            
            df = sampled_df
            print(f"Final training set size: {len(df)}")
        elif use_full_dataset:
            print(f"Using full dataset: {len(df)} examples for maximum accuracy.")
            # Ensure text columns are strings
            df['description'] = df['description'].fillna('').astype(str)
            
            # --- MERGE WITH EMBEDDINGS CSV ---
            embeddings_csv_path = 'data/EmbeddingsV-0.2.csv'
            if os.path.exists(embeddings_csv_path):
                print(f"Merging data from {embeddings_csv_path}...")
                extra_df = pd.read_csv(embeddings_csv_path)
                
                # Normalize columns: code, title, description -> correct_nco_code, query, description
                extra_df = extra_df.rename(columns={
                    'code': 'correct_nco_code',
                    'title': 'query'
                    # description is already named correctly
                })
                
                # Add missing column 'correct_job_title' (same as query/title)
                extra_df['correct_job_title'] = extra_df['query']
                
                # Select only relevant columns
                extra_df = extra_df[['query', 'correct_nco_code', 'correct_job_title', 'description']]
                
                # Concatenate
                original_len = len(df)
                df = pd.concat([df, extra_df], ignore_index=True)
                
                # Deduplicate
                df.drop_duplicates(subset=['query', 'correct_nco_code'], inplace=True)
                
                print(f"Merged {len(extra_df)} extra rows. Total dataset size: {len(df)} (was {original_len})")
            else:
                 print(f"Warning: {embeddings_csv_path} not found.")
            # ---------------------------------

        training_examples = []
        for _, row in df.iterrows():
            training_examples.append(InputExample(
                texts=[str(row['query']), str(row['description'])],
                label=1.0
            ))
            
        print(f"Prepared {len(training_examples)} training pairs")
        
        # Load base model
        print(f"Loading base model: {self.model_name}")
        self.model = SentenceTransformer(self.model_name)
        
        # Create DataLoader
        train_dataloader = DataLoader(training_examples, shuffle=True, batch_size=16)
        
        # Define loss
        train_loss = losses.CosineSimilarityLoss(self.model)
        
        # Train
        print("Starting training (optimized for speed)...")
        output_path = 'models/fine_tuned_nco_model'
        self.model.fit(
            train_objectives=[(train_dataloader, train_loss)],
            epochs=epochs, # Use configured epochs
            warmup_steps=100,
            output_path=output_path,
            show_progress_bar=True
        )
        
        print(f"SUCCESS: Training complete! Model saved to {output_path}")
        return True


if __name__ == "__main__":
    import sys
    
    trainer = AutoTrainer()
    
    if len(sys.argv) > 1 and sys.argv[1] == '--schedule':
        # Run as background scheduler
        trainer.schedule_auto_training(check_interval_hours=24)
    elif len(sys.argv) > 1 and sys.argv[1] == '--synthetic':
        # Train from synthetic data
        use_full = '--full' in sys.argv
        
        limit = None
        if '--limit' in sys.argv:
            try:
                limit_idx = sys.argv.index('--limit')
                limit = int(sys.argv[limit_idx + 1])
            except (ValueError, IndexError):
                print("Invalid limit provided. Using default.")
        
        trainer.train_from_synthetic_data(use_full_dataset=use_full, limit=limit)
    else:
        # Run training once
        if not trainer.train_from_feedback(min_examples=10):
            print("No feedback data available. checking for synthetic data...")
            trainer.train_from_synthetic_data()
