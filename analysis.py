"""
Data analysis functions using pandas.

Provides filtering and searching for tune data.
"""

import pandas as pd
from database import get_connection


def load_tunes_dataframe() -> pd.DataFrame:
    """
    Load all tunes into a pandas DataFrame.
    
    Returns:
        DataFrame with all tune data
    """
    conn = get_connection()
    # this reads the whole table into a dataframe
    df = pd.read_sql('SELECT * FROM tunes', conn)
    conn.close()
    return df


def search_by_title(df: pd.DataFrame, search_text: str) -> pd.DataFrame:
    """
    Search for tunes by title (case insensitive).
    
    Args:
        df: DataFrame with tune data
        search_text: Text to search for
    
    Returns:
        Filtered DataFrame
    """
    # if no search text or empty dataframe, return as is
    if df.empty or not search_text:
        return df
    # use pandas string contains to find matches - case=False makes it case insensitive
    return df[df['title'].str.contains(search_text, case=False, na=False)]


def filter_by_book(df: pd.DataFrame, book_number: str) -> pd.DataFrame:
    """
    Filter tunes by book number.
    
    Args:
        df: DataFrame with tune data
        book_number: Book number or 'All'
    
    Returns:
        Filtered DataFrame
    """
    # 'All' means show everything
    if df.empty or book_number == 'All':
        return df
    # filter where book_number column matches
    return df[df['book_number'] == int(book_number)]


def filter_by_type(df: pd.DataFrame, tune_type: str) -> pd.DataFrame:
    """
    Filter tunes by type (jig, reel, etc).
    
    Args:
        df: DataFrame with tune data
        tune_type: Type to search for
    
    Returns:
        Filtered DataFrame
    """
    if df.empty or not tune_type:
        return df
    # search in tune_type column - partial matches allowed
    return df[df['tune_type'].str.contains(tune_type, case=False, na=False)]


def apply_filters(search_text: str = '', book: str = 'All', tune_type: str = '') -> pd.DataFrame:
    """
    Apply multiple filters to tune data.
    
    Args:
        search_text: Optional search term
        book: Book number or 'All'
        tune_type: Optional tune type
    
    Returns:
        Filtered DataFrame
    """
    # start with all tunes from database
    df = load_tunes_dataframe()
    
    # apply search if user provided text
    if search_text:
        df = search_by_title(df, search_text)
    
    # apply book filter if not 'All'
    if book != 'All':
        df = filter_by_book(df, book)
    
    # apply type filter if user provided type
    if tune_type:
        df = filter_by_type(df, tune_type)
    
    return df


def get_tune_type_stats(df: pd.DataFrame) -> pd.Series:
    """
    Get statistics on tune types (how many of each type).

    Args:
        df: DataFrame with tune data

    Returns:
        Series with counts for each tune type
    """
    # count how many tunes of each type - value_counts does this automatically
    return df['tune_type'].value_counts()


def get_most_common_keys(df: pd.DataFrame, top_n: int = 10) -> pd.Series:
    """
    Get the most frequently used key signatures.

    Args:
        df: DataFrame with tune data
        top_n: Number of top keys to return (default 10)

    Returns:
        Series with top N most common keys and their counts
    """
    # count keys and return top N - shows musical preferences
    return df['key_signature'].value_counts().head(top_n)


def export_to_csv(df: pd.DataFrame, filename: str = 'tunes_export.csv') -> str:
    """
    Export DataFrame to CSV file.

    Args:
        df: DataFrame to export
        filename: Output filename (default: tunes_export.csv)

    Returns:
        str: Filename of created CSV
    """
    # export to csv with utf-8 encoding for Bulgarian characters
    df.to_csv(filename, index=False, encoding='utf-8')
    return filename