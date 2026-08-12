"""
Automatically scrape job descriptions from the web to create training data
"""
import pandas as pd
# import requests
# from bs4 import BeautifulSoup
import time
import os

class JobDataScraper:
    def __init__(self):
        self.training_data = []
    
    def scrape_job_portals(self):
        """
        Scrape job descriptions from public job portals
        Match them with NCO codes automatically
        """
        # Example: Scrape from government job sites
        # This is a template - adjust URLs based on actual sites
        
        job_sites = [
            "https://www.ncs.gov.in/",  # National Career Service
            # Add more government job portals
        ]
        
        print("Scraping job descriptions from public sources...")
        # Implementation would go here
        pass
    
    def use_existing_nco_descriptions(self, nco_txt_path='data/nco_codes.txt'):
        """
        Extract detailed descriptions from NCO Text File
        These become automatic training examples
        """
        from utils.txt_parser import NCOTxtParser
        
        parser = NCOTxtParser(nco_txt_path)
        nco_data = parser.parse_nco_data()
        
        training_examples = []
        for nco_code, data in nco_data.items():
            # Each NCO description is a training example
            training_examples.append({
                'query': data['job_title'],
                'correct_nco_code': nco_code,
                'correct_job_title': data['job_title'],
                'description': data['description']
            })
        
        print(f"Extracted {len(training_examples)} training examples from NCO Text File")
        return training_examples
    
    def generate_synthetic_queries(self, nco_data):
        """
        Automatically generate variations of job titles
        No manual work needed!
        """
        import random
        
        variations = []
        
        for nco_code, data in nco_data.items():
            title = data['job_title']
            
            # Generate automatic variations
            synthetic_queries = [
                title.lower(),  # lowercase
                title.upper(),  # uppercase
                title.replace(',', ''),  # remove punctuation
                title.split(',')[0] if ',' in title else title,  # first part only
            ]
            
            # Add common synonyms automatically
            synonyms = {
                'Teacher': ['Educator', 'Instructor', 'Tutor'],
                'Engineer': ['Professional', 'Specialist'],
                'Manager': ['Head', 'Director', 'Chief'],
                'Doctor': ['Physician', 'Medical Professional'],
            }
            
            for word, syns in synonyms.items():
                if word in title:
                    for syn in syns:
                        synthetic_queries.append(title.replace(word, syn))
            
            # Heavy augmentation templates
            templates = [
                "Looking for a {} job",
                "Vacancy for {}",
                "I want to work as a {}",
                "{} position available",
                "Hiring for {}",
                "Career in {}",
                "Job role: {}",
                "Need a {}",
                "Experienced {}",
                "Junior {}",
                "Senior {}",
                "{} opening",
                "Apply for {}",
                "Recruitment for {}"
            ]
            
            # Apply templates to the clean title
            for template in templates:
                synthetic_queries.append(template.format(title))
                synthetic_queries.append(template.format(title.lower()))

            # Add each variation as training data
            for query in synthetic_queries:
                variations.append({
                    'query': query,
                    'correct_nco_code': nco_code,
                    'correct_job_title': title
                })
        
        print(f"Generated {len(variations)} synthetic training examples")
        return variations
    
    def create_training_dataset(self):
        """
        Automatically create a complete training dataset
        """
        all_examples = []
        
        # 1. Try to use NCO Text File descriptions
        try:
            from utils.txt_parser import NCOTxtParser
            parser = NCOTxtParser('data/nco_codes.txt')
            # nco_data = parser.parse_nco_data() 
            # Use sample data if parsing fails (for robustness)
            nco_data = parser.parse_nco_data()
            if not nco_data:
                 print("Text parsing returned empty, using CSV approach only")
            
            txt_examples = self.use_existing_nco_descriptions()
            all_examples.extend(txt_examples)
            
            # 2. Generate synthetic variations from Text data
            synthetic_examples = self.generate_synthetic_queries(nco_data)
            all_examples.extend(synthetic_examples)
        except Exception as e:
            print(f"Error processing Text File: {e}")

        # 3. Use CSV data ensuring we have something
        try:
            csv_path = 'data/nco_codes.csv'
            if os.path.exists(csv_path):
                 df_csv = pd.read_csv(csv_path)
                 print(f"Loaded CSV with {len(df_csv)} rows")
                 csv_examples = []
                 for _, row in df_csv.iterrows():
                     code = str(row.get('NCO 2015 Code', ''))
                     title = str(row.get('Job Title', ''))
                     
                     if code and title and title.lower() != 'nan':
                         # Title as query
                         csv_examples.append({
                             'query': title,
                             'correct_nco_code': code,
                             'correct_job_title': title,
                             'description': title # Fallback description
                         })
                         # Synthetic variations for CSV
                         variations = [title.lower(), title.upper()]
                         
                         # Heavy augmentation templates
                         templates = [
                             "Looking for a {} job",
                             "Vacancy for {}",
                             "I want to work as a {}",
                             "{} position available",
                             "Hiring for {}",
                             "Career in {}",
                             "Job role: {}",
                             "Need a {}",
                             "Experienced {}",
                             "Junior {}",
                             "Senior {}",
                             "{} opening",
                             "Apply for {}",
                             "Recruitment for {}"
                         ]
                         
                         for template in templates:
                             variations.append(template.format(title))
                             variations.append(template.format(title.lower()))
                         
                         for v in variations:
                             csv_examples.append({
                                 'query': v,
                                 'correct_nco_code': code,
                                 'correct_job_title': title,
                                 'description': title
                             })
                 print(f"Generated {len(csv_examples)} examples from CSV")
                 all_examples.extend(csv_examples)
        except Exception as e:
            print(f"Error processing CSV: {e}")
        
        # 4. Save to CSV
        if not all_examples:
             print("No training data generated!")
             return pd.DataFrame()

        df = pd.DataFrame(all_examples)
        df.drop_duplicates(subset=['query', 'correct_nco_code'], inplace=True) # Remove dupes
        df.to_csv('data/auto_generated_training.csv', index=False)
        
        print(f"Created training dataset with {len(df)} examples")
        print("Saved to: data/auto_generated_training.csv")
        
        return df


if __name__ == "__main__":
    scraper = JobDataScraper()
    training_data = scraper.create_training_dataset()
    print(f"\nReady to train with {len(training_data)} examples!")
    print("Run: python auto_train.py")
