"""
GUI application for ABC Tunes Database.

Simple Tkinter interface based on basic tutorials.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import threading
from parser import load_all_files
from analysis import apply_filters, load_tunes_dataframe


class TunesApp:
    """Main application window."""

    def __init__(self, root: tk.Tk):
        """Initialize the application."""
        self.root = root
        self.root.title("ABC Tunes Database")
        self.root.geometry("900x600")

        # center the main window on screen
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() // 2) - (900 // 2)
        y = (self.root.winfo_screenheight() // 2) - (600 // 2)
        self.root.geometry(f'900x600+{x}+{y}')

        # create all the widgets
        self.setup_gui()

        # load the data when app starts
        self.load_data()

    def setup_gui(self):
        """Create all the GUI widgets."""

        # title at top
        title = tk.Label(self.root, text="ABC Tunes Database", font=('Arial', 16, 'bold'))
        title.pack(pady=10)

        # search section
        search_frame = tk.Frame(self.root)
        search_frame.pack(pady=10)

        tk.Label(search_frame, text="Search:").grid(row=0, column=0, padx=5)
        self.search_entry = tk.Entry(search_frame, width=30)
        self.search_entry.grid(row=0, column=1, padx=5)

        # save button reference so we can disable it
        self.search_btn = tk.Button(search_frame, text="Search", command=self.do_search)
        self.search_btn.grid(row=0, column=2, padx=5)

        # filters section
        filter_frame = tk.Frame(self.root)
        filter_frame.pack(pady=10)

        # book dropdown
        tk.Label(filter_frame, text="Book:").grid(row=0, column=0, padx=5)
        self.book_var = tk.StringVar(value='All')
        self.book_menu = ttk.Combobox(filter_frame, textvariable=self.book_var,
                                 values=['All', '1', '2'], state='readonly', width=10)
        self.book_menu.grid(row=0, column=1, padx=5)

        # type entry
        tk.Label(filter_frame, text="Type:").grid(row=0, column=2, padx=5)
        self.type_entry = tk.Entry(filter_frame, width=20)
        self.type_entry.grid(row=0, column=3, padx=5)

        # save button references
        self.filter_btn = tk.Button(filter_frame, text="Apply Filters", command=self.do_filter)
        self.filter_btn.grid(row=0, column=4, padx=5)

        self.clear_btn = tk.Button(filter_frame, text="Clear", command=self.do_clear)
        self.clear_btn.grid(row=0, column=5, padx=5)

        # add statistics button
        self.stats_btn = tk.Button(filter_frame, text="Statistics", command=self.show_statistics)
        self.stats_btn.grid(row=0, column=6, padx=5)

        # add export csv button
        self.export_btn = tk.Button(filter_frame, text="Export CSV", command=self.do_export)
        self.export_btn.grid(row=0, column=7, padx=5)

        # results table
        table_frame = tk.Frame(self.root)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # create the treeview (table)
        columns = ('ID', 'Number', 'Title', 'Type', 'Key', 'Book')
        self.tree = ttk.Treeview(table_frame, columns=columns, show='headings')

        # setup columns
        for col in columns:
            self.tree.heading(col, text=col)

        # make title column wider since tune names can be long
        self.tree.column('ID', width=50)
        self.tree.column('Number', width=70)
        self.tree.column('Title', width=350)
        self.tree.column('Type', width=120)
        self.tree.column('Key', width=70)
        self.tree.column('Book', width=50)

        # add scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        # pack everything
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # status bar at bottom
        self.status = tk.Label(self.root, text="", relief=tk.SUNKEN, anchor=tk.W)
        self.status.pack(side=tk.BOTTOM, fill=tk.X)

    def load_data(self):
        """Load all ABC files into database on startup."""

        # create popup loading window
        popup = tk.Toplevel(self.root)
        popup.title("Loading")
        popup.geometry("250x80")

        # center the popup on screen
        popup.update_idletasks()
        x = (popup.winfo_screenwidth() // 2) - (250 // 2)
        y = (popup.winfo_screenheight() // 2) - (80 // 2)
        popup.geometry(f'250x80+{x}+{y}')

        # make it stay on top of main window
        popup.transient(self.root)
        popup.grab_set()  # blocks main window interaction

        # add loading message and progress bar
        tk.Label(popup, text="Loading files...", font=('Arial', 11)).pack(pady=10)
        progress = ttk.Progressbar(popup, mode='indeterminate', length=200)
        progress.pack(pady=5)
        progress.start(10)  # start animation

        popup.update()  # force display

        # load data in background thread
        def load_in_background():
            try:
                count = load_all_files()
                # close popup and show results
                self.root.after(0, lambda: self.finish_loading(popup, count))
            except Exception as e:
                self.root.after(0, lambda: self.loading_error(popup, str(e)))

        thread = threading.Thread(target=load_in_background)
        thread.daemon = True
        thread.start()

    def finish_loading(self, popup, count):
        """Called when loading completes successfully."""
        popup.destroy()  # close the popup
        self.status.config(text=f"Loaded {count} tunes")
        # show all tunes in table
        self.show_all()

    def loading_error(self, popup, error):
        """Called when loading fails."""
        popup.destroy()
        self.status.config(text="Error loading files")
        messagebox.showerror("Error", f"Could not load files: {error}")

    def show_all(self):
        """Display all tunes in the table."""

        # get all tunes and display them
        df = load_tunes_dataframe()
        self.show_results(df)

    def do_search(self):
        """Handle search button click."""

        # search button clicked
        search_text = self.search_entry.get().strip()
        if not search_text:
            messagebox.showwarning("Warning", "Enter search text")
            return

        # get filtered results
        df = apply_filters(search_text=search_text)
        self.show_results(df)
        self.status.config(text=f"Found {len(df)} results")

    def do_filter(self):
        """Handle filter button click."""

        # filter button clicked
        book = self.book_var.get()
        tune_type = self.type_entry.get().strip()

        # apply filters
        df = apply_filters(book=book, tune_type=tune_type)
        self.show_results(df)
        self.status.config(text=f"Found {len(df)} results")

    def show_results(self, df):
        """
        Display results in the table.

        Args:
            df: pandas DataFrame with tune data
        """

        # clear the table first
        for item in self.tree.get_children():
            self.tree.delete(item)

        # check if empty
        if df.empty:
            self.status.config(text="No results")
            return

        # add each row to table
        for idx, row in df.iterrows():
            self.tree.insert('', tk.END, values=(
                row['id'],
                row['tune_number'],
                row['title'],
                row['tune_type'],
                row['key_signature'],
                row['book_number']
            ))

    def do_clear(self):
        """Handle clear button click."""

        # clear all inputs
        self.search_entry.delete(0, tk.END)
        self.type_entry.delete(0, tk.END)
        self.book_var.set('All')
        # show all tunes again
        self.show_all()
        self.status.config(text="Cleared")

    def do_export(self):
        """Handle export CSV button click."""
        from analysis import export_to_csv

        # get current displayed data
        df = load_tunes_dataframe()

        try:
            filename = export_to_csv(df)
            self.status.config(text=f"Exported to {filename}")
            messagebox.showinfo("Success", f"Exported {len(df)} tunes to {filename}")
        except Exception as e:
            self.status.config(text="Export failed")
            messagebox.showerror("Error", f"Could not export: {e}")

    def show_statistics(self):
        """Show statistics popup window."""
        from analysis import get_tune_type_stats, get_most_common_keys

        # get current data
        df = load_tunes_dataframe()

        # create popup window
        stats_window = tk.Toplevel(self.root)
        stats_window.title("Statistics")
        stats_window.geometry("400x550")

        # center the window
        stats_window.update_idletasks()
        x = (stats_window.winfo_screenwidth() // 2) - (400 // 2)
        y = (stats_window.winfo_screenheight() // 2) - (550 // 2)
        stats_window.geometry(f'400x550+{x}+{y}')

        # title
        tk.Label(stats_window, text="Database Statistics",
                font=('Arial', 14, 'bold')).pack(pady=10)

        # total count
        tk.Label(stats_window, text=f"Total Tunes: {len(df)}",
                font=('Arial', 11)).pack(pady=5)

        # tune types section
        tk.Label(stats_window, text="\nTune Types:",
                font=('Arial', 12, 'bold')).pack(pady=5)

        # get tune type stats
        type_stats = get_tune_type_stats(df)

        # create frame for type stats with scrollbar
        type_frame = tk.Frame(stats_window)
        type_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=5)

        # create text widget for type stats
        type_text = tk.Text(type_frame, height=6, width=40)
        type_scroll = tk.Scrollbar(type_frame, command=type_text.yview)
        type_text.configure(yscrollcommand=type_scroll.set)

        type_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        type_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        # insert type stats
        for tune_type, count in type_stats.items():
            type_text.insert(tk.END, f"{tune_type}: {count}\n")
        type_text.config(state='disabled')  # make read-only

        # key signatures section
        tk.Label(stats_window, text="\nMost Common Keys:",
                font=('Arial', 12, 'bold')).pack(pady=5)

        # get key stats
        key_stats = get_most_common_keys(df, top_n=10)

        # create frame for key stats
        key_frame = tk.Frame(stats_window)
        key_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=5)

        # create text widget for key stats
        key_text = tk.Text(key_frame, height=6, width=40)
        key_scroll = tk.Scrollbar(key_frame, command=key_text.yview)
        key_text.configure(yscrollcommand=key_scroll.set)

        key_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        key_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        # insert key stats
        for key, count in key_stats.items():
            key_text.insert(tk.END, f"{key}: {count}\n")
        key_text.config(state='disabled')  # make read-only

        # close button
        close_btn = tk.Button(stats_window, text="Close",
                             command=stats_window.destroy)
        close_btn.pack(pady=10)

def run_app() -> None:
    """Create and run the application."""
    root = tk.Tk()
    app = TunesApp(root)
    root.mainloop()