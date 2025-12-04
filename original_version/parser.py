import os

# read one abc file and get all the tunes from it
def parse_abc_file(filepath, book_number):
    with open(filepath, 'r') as file:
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

# get the metadata from a tune's lines
def extract_tune_info(lines, book_number):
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

# load all abc files from the abc_books directory
def load_all_files(books_directory='abc_books'):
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
