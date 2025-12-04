# ABC Tunes Database

**Name:** Ivan Kubskyi

**Student Number:** C24763491

---

## Description

A desktop application for managing ABC music notation files. Uses a simple Tkinter GUI to search and filter tunes from Bulgarian and Irish traditional music collections.

**Dataset:** 4,330 tunes from 2 books  
- Book 1: 3,329 Bulgarian folk tunes
- Book 2: 1,001 Irish traditional tunes

---

## Features

- **Parse ABC files** - Extracts tune metadata (title, type, key)
- **SQLite database** - Stores all tunes
- **Pandas analysis** - Fast searching and filtering
- **Statistics** - View tune type distribution and popular keys
- **Export to CSV** - Save filtered data to spreadsheet
- **Simple GUI** - Easy to use interface

### Search & Filter
- Search by title (case insensitive)
- Filter by book (1 or 2)
- Filter by tune type (jig, reel, etc.)
- View results in table

### Analytics
- View tune type statistics (how many jigs, reels, etc.)
- See most common key signatures (top 10)
- Compare musical preferences between collections

### Export
- Export all tunes to CSV file
- Preserves UTF-8 encoding for Bulgarian characters
- Can open in Excel or other spreadsheet software

---

## File Structure

| File | Purpose |
|------|---------|
| `main.py` | Entry point - runs the app |
| `database.py` | SQLite operations |
| `parser.py` | ABC file parsing |
| `analysis.py` | Pandas filtering |
| `gui.py` | Tkinter interface |
| `original_version/` | Code before AI improvements |

---

## How It Works

### 1. Parsing (parser.py)
Reads ABC files line by line. Each tune starts with `X:` header:
- Split file when we see new `X:`
- Extract metadata: `T:` (title), `R:` (type), `K:` (key)
- Use `split(':')` to separate header from value
- Only save tunes that have titles

### 2. Database (database.py)
Simple SQLite table:
```sql
CREATE TABLE tunes (
    id, tune_number, title, tune_type, 
    key_signature, book_number, full_notation
)
```
Drops and recreates table on each load to avoid duplicates.

### 3. Analysis (analysis.py)
Uses pandas for filtering, statistics, and export:

**Filtering:**
- Load: `pd.read_sql('SELECT * FROM tunes', conn)`
- Search: `df[df['title'].str.contains(text, case=False)]`
- Filter: `df[df['book_number'] == number]`

**Analytics:**
- Tune types: `df['tune_type'].value_counts()`
- Top keys: `df['key_signature'].value_counts().head(10)`

**Export:**
- CSV export: `df.to_csv(filename, encoding='utf-8')`

Pandas is easier than writing multiple SQL queries. The `value_counts()` method automatically groups and counts data.

### 4. GUI (gui.py)
Basic Tkinter layout:
- Title label at top
- Search section (Entry + Button)
- Filter section (Combobox + Entry + Buttons)
- Results table (Treeview widget)
- Status bar at bottom

**Loading popup:**
Loading 4,330 tunes takes a few seconds. I use a popup window with progress bar:
```python
popup = tk.Toplevel(self.root)
popup.grab_set()  # blocks main window
progress = ttk.Progressbar(popup, mode='indeterminate')
progress.start()  # animates
```

The popup blocks all interaction with main window until loading finishes. Then `popup.destroy()` closes it.

Data loads in background thread so the popup animation stays smooth.
---

## Installation

### Requirements
```bash
pip install pandas
```

### Running
```bash
python main.py
```

The app will automatically load all ABC files on startup (takes a few seconds).

---

## Usage

1. **Search**: Type text and click Search
2. **Filter by book**: Select 1 or 2 from dropdown
3. **Filter by type**: Type tune type (e.g. "jig")
4. **Apply Filters**: Click to filter
5. **Clear**: Reset everything
6. **Statistics**: Click to view analytics popup
   - See total tune count
   - View tune type distribution
   - Check most common keys
7. **Export CSV**: Save all tunes to spreadsheet file
   - Opens save dialog to choose location
   - Creates CSV file with UTF-8 encoding
   - Can be opened in Excel or Google Sheets

---

## What I Learned

**ABC Notation**: I learned how music notation works in text format. It's interesting that both Bulgarian and Irish music use the same system.

**Tkinter basics**: I learned how to create GUI with Frame, Label, Entry, Button, Treeview, and Text widgets. The pack() manager was easier than grid() for simple layouts. Used Toplevel for popup windows.

**Pandas filtering and analytics**: Using DataFrames is much simpler than writing SQL WHERE clauses. I can chain operations: load → search → filter → display. The `value_counts()` method makes it easy to analyze data distribution. The `to_csv()` method with `encoding='utf-8'` preserves Bulgarian characters when exporting.

**File parsing**: Reading files line by line and looking for patterns (like `X:` headers) is a useful skill I can use for other text file formats.

**Threading**: Background threads keep the GUI responsive during long operations. Using `thread.daemon = True` and `root.after()` to safely update GUI from background.

---

## Challenges

**Tune boundaries**: Finding where one tune ends and another begins took some debugging. Solution was to look for `X:` headers and process the previous tune before starting new one.

**Encoding**: Bulgarian tune names have special characters. Had to add `encoding='utf-8'` when opening files.

**User experience during loading**: Loading 4,330 tunes takes several seconds. I created a popup window with `grab_set()` to block user interaction during loading. Used `threading.Thread` to load data in background so the progress bar animation stays smooth. After loading completes, `popup.destroy()` closes the popup automatically.

**Statistics display**: Needed scrollable Text widgets to show all tune types and keys. Used Tkinter Text with Scrollbar widgets and made them read-only with `state='disabled'`.

---

## Category 3 AI Usage

This project follows Category 3 requirements:

✅ **Original version**: In `original_version/` folder  
✅ **AI improvements**: Added docstrings and type hints  
✅ **Documentation**: See `AI_ASSISTANCE.md`

All code logic and functionality is my own work. AI only helped with documentation style.

---

## References

- [ABC Notation](https://abcnotation.com/)
- [Tkinter Tutorial](https://realpython.com/python-gui-tkinter/)
- [Pandas Basics](https://pandas.pydata.org/docs/getting_started/intro_tutorials/)
- [Python Threading](https://docs.python.org/3/library/threading.html)
- [SQLite 3 Guide](https://docs.python.org/3/library/sqlite3.html)