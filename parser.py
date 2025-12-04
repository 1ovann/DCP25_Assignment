"""
ABC notation file parser.

Reads ABC music files and extracts tune metadata.
"""

import os
from typing import List, Dict, Optional


def parse_abc_file(filepath: str, book_number: int) -> List[Dict]:
    """
    Read an ABC file and extract all tunes.
    
    Args:
        filepath: Path to the ABC file
        book_number: Book number from folder name
    
    Returns:
        List of tune dictionaries
    """
    with open(filepath, 'r', encoding='utf-8') as file:
        content = file.read()
    
    tunes = []
    lines = content.split('\n')
    
    current_tune = []
    for line in lines:
        # each tune starts with X: so when we see X: and already have lines,
        # that means previous tune is complete
        if line.startswith('X:') and current_tune:
            tune = extract_tune_info(current_tune, book_number)
            if tune:
                tunes.append(tune)
            current_tune = [line]  # start collecting new tune
        else:
            current_tune.append(line)
    
    # don't forget the last tune in the file
    if current_tune:
        tune = extract_tune_info(current_tune, book_number)
        if tune:
            tunes.append(tune)
    
    return tunes


def extract_tune_info(lines: List[str], book_number: int) -> Optional[Dict]:
    """
    Extract metadata from ABC notation lines.
    
    Looks for ABC headers:
        X: - Tune number
        T: - Title
        R: - Rhythm/type
        K: - Key signature
    
    Args:
        lines: Lines from ABC file
        book_number: Book number for this tune
    
    Returns:
        Dictionary with tune data, or None if no title
    """
    tune = {
        'tune_number': None,
        'title': None,
        'tune_type': None,
        'key_signature': None,
        'book_number': book_number,
        'full_notation': '\n'.join(lines)  # save complete abc text
    }
    
    # go through lines and look for the headers
    for line in lines:
        line = line.strip()
        if line.startswith('X:'):
            # X: is the tune number
            tune['tune_number'] = line.split(':')[1].strip()
        elif line.startswith('T:'):
            # T: is the title
            tune['title'] = line.split(':', 1)[1].strip()
        elif line.startswith('R:'):
            # R: is the rhythm/type (jig, reel, etc)
            tune['tune_type'] = line.split(':', 1)[1].strip()
        elif line.startswith('K:'):
            # K: is the key signature
            tune['key_signature'] = line.split(':', 1)[1].strip()
    
    # only return the tune if it has a title
    # (some incomplete tunes might not have titles)
    if tune['title']:
        return tune
    return None


def load_all_files(books_directory: str = 'abc_books') -> int:
    """
    Load all ABC files from the directory into database.
    
    Args:
        books_directory: Path to folder containing book folders
    
    Returns:
        Total number of tunes loaded
    """
    from database import setup_database, save_tune
    
    # clear the database first
    setup_database()
    
    total_count = 0
    
    # look through each folder in abc_books
    for folder in os.listdir(books_directory):
        folder_path = os.path.join(books_directory, folder)
        
        # only process numbered folders (like '1', '2')
        if os.path.isdir(folder_path) and folder.isdigit():
            book_number = int(folder)
            
            # process all .abc files in this folder
            for filename in os.listdir(folder_path):
                if filename.endswith('.abc'):
                    filepath = os.path.join(folder_path, filename)
                    tunes = parse_abc_file(filepath, book_number)
                    
                    # save each tune to database
                    for tune in tunes:
                        save_tune(tune)
                        total_count += 1
    
    return total_count
