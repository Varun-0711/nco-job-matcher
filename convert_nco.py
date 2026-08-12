import re
import csv
import os

def convert_nco_txt_to_csv(input_path, output_path):
    print(f"Reading from: {input_path}")
    
    if not os.path.exists(input_path):
        print(f"Error: File not found: {input_path}")
        return

    with open(input_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    # Regex to identify NCO Code at the start of a line
    # Format appears to be: 1234.56 or 1234.5678
    code_pattern = re.compile(r'^(\d{4}\.\d{2,4})')
    
    records = []
    current_code = None
    current_title = None
    current_description_lines = []
    
    # State tracking: 
    # 0: Searching for Code
    # 1: Expecting Title (Line immediately after Code)
    # 2: Reading Description (Lines after Title until next Code)
    state = 0 
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        # Check if line starts with a code
        code_match = code_pattern.match(line)
        
        if code_match:
            # Save previous record if it exists
            if current_code:
                records.append({
                    'nco_code': current_code,
                    'nco_title': current_title,
                    'nco_description': " ".join(current_description_lines).strip()
                })
            
            # Start new record
            current_code = code_match.group(1)
            current_title = None
            current_description_lines = []
            
            # The rest of this line might be trash or empty, usually the code is on its own line
            # But just in case there is text after the code on the same line, we should check user intent.
            # User said: "consider the codes if they are at the start of a newline , the next line is the title"
            # This implies the line with the code contains ONLY the code (or we ignore the rest).
            # The sample shows "1: 1211.01" then newline "2: General Manager, Bank"
            # So the code line is JUST the code.
            
            state = 1 # Expecting title next
            
        elif state == 1:
            # We just found a code, so this line must be the title.
            # Check if description is merged in this line.
            # Heuristic: Split on common starting words for descriptions if they appear in the middle of the line.
            # Patterns: " These ", " They ", " This "
            
            merged_split_pattern = re.compile(r'(.*?)(\s+(These|They|This|Directors|Managers|Officials|Proprietors)\b.*)')
            match = merged_split_pattern.match(line)
            
            if match:
                current_title = match.group(1).strip()
                current_description_lines.append(match.group(2).strip())
                # If we found content, we are technically in description mode now, 
                # but continues to next line which will be appended to description anyway.
            else:
                current_title = line
                
            state = 2 # Now expecting description
            
        elif state == 2:
            # We are reading description lines
            current_description_lines.append(line)
            
    # Add the last record
    if current_code:
        records.append({
            'nco_code': current_code,
            'nco_title': current_title,
            'nco_description': " ".join(current_description_lines).strip()
        })
        
    print(f"Found {len(records)} records.")
    
    # Write to CSV
    with open(output_path, 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['nco_code', 'nco_title', 'nco_description']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        
        writer.writeheader()
        for record in records:
            writer.writerow(record)
            
    print(f"Successfully wrote to: {output_path}")

if __name__ == "__main__":
    input_file = r'd:\MINIPROJECT\nco-job-matcher\data\nco_codes.txt'
    output_file = r'd:\MINIPROJECT\nco-job-matcher\data\nco_codes.csv'
    convert_nco_txt_to_csv(input_file, output_file)
