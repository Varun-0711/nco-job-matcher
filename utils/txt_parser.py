"""
Text Parser utility for extracting NCO job descriptions from nco_codes.txt
"""
import re
from typing import Dict, List, Tuple

class NCOTxtParser:
    def __init__(self, file_path: str):
        self.file_path = file_path
        self.extracted_data = {}

    def extract_text(self) -> str:
        """Read content from text file"""
        try:
            with open(self.file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except FileNotFoundError:
            print(f"Error: File not found at {self.file_path}")
            return ""

    def parse_nco_data(self) -> Dict[str, Dict]:
        """
        Parse text data using regex splitting.
        Extracts:
        - NCO Codes (e.g., "1211.01")
        - Job Titles
        - Descriptions
        """
        content = self.extract_text()
        if not content:
            return {}

        parsed_data = {}

        # Regex for NCO Code: 4 digits, dot, 2-4 digits
        code_pattern = re.compile(r'(\d{4}\.\d{2,4})')

        # Split content by the code pattern
        # The result list will be: [preamble, code1, text1, code2, text2, ...]
        parts = code_pattern.split(content)
        
        # Loop starting from 1 (skipping preamble), step 2 to get codes
        for i in range(1, len(parts), 2):
            code = parts[i]
            # text content follows the code
            raw_text = parts[i+1] if i+1 < len(parts) else ""
            
            # Split lines and clean up
            lines = [line.strip() for line in raw_text.split('\n') if line.strip()]
            
            if not lines:
                continue
                
            # First line is Title, but sometimes description starts on the same line
            title_line = lines[0]
            
            # Heuristics to separate title from description if they are merged
            # Common patterns where description starts: " These...", " This...", " They..."
            # or if the line is suspiciously long (>80 chars)
            
            potential_split_markers = [" These ", " This ", " They ", " It ", " The "]
            split_idx = -1
            
            # If line is long, check for markers
            if len(title_line) > 60:
                for marker in potential_split_markers:
                    idx = title_line.find(marker)
                    if idx != -1:
                        # Found a marker, split here
                        if split_idx == -1 or idx < split_idx:
                            split_idx = idx
            
            if split_idx != -1:
                title = title_line[:split_idx].strip()
                # potential description part
                desc_start = title_line[split_idx:].strip()
                description = desc_start + " " + " ".join(lines[1:]).strip()
            else:
                title = title_line
                description = " ".join(lines[1:]).strip()
            
            # Use title as description if description is empty
            if not description:
                description = title
            
            parsed_data[code] = {
                'nco_code': code,
                'job_title': title,
                'description': description,
                # Group info is less critical now, but we could infer it if needed.
                # For now, we keep the schema similar to what the app expects.
                'group_code': code.split('.')[0],
                'group_title': '' 
            }

        self.extracted_data = parsed_data
        print(f"DEBUG: Parsed {len(parsed_data)} NCO entries from text file.")
        return parsed_data

    def get_all_descriptions(self) -> List[Tuple[str, str, str]]:
        """Get all NCO codes with their titles and descriptions"""
        if not self.extracted_data:
            self.parse_nco_data()

        result = []
        for nco_code, data in self.extracted_data.items():
            result.append((
                nco_code,
                data['job_title'],
                data['description']
            ))

        return result

    def search_by_code(self, code: str) -> Dict:
        """Search for specific NCO code"""
        if not self.extracted_data:
            self.parse_nco_data()

        return self.extracted_data.get(code, {})
