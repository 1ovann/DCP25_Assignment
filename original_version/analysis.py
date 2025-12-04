import pandas as pd
from database import get_connection


# load all tunes into a pandas dataframe
def load_tunes_dataframe():
    conn = get_connection()
    # this reads the whole table into a dataframe
    df = pd.read_sql('SELECT * FROM tunes', conn)
    conn.close()
    return df


# search for tunes by title (case insensitive)
def search_by_title(df, search_text):
    # if no search text or empty dataframe, return as is
    if df.empty or not search_text:
        return df
    # use pandas string contains to find matches
    return df[df['title'].str.contains(search_text, case=False, na=False)]


# filter tunes by book number
def filter_by_book(df, book_number):
    # 'All' means show everything
    if df.empty or book_number == 'All':
        return df
    # filter where book_number matches
    return df[df['book_number'] == int(book_number)]


# filter tunes by type (jig, reel, etc)
def filter_by_type(df, tune_type):
    if df.empty or not tune_type:
        return df
    # search in tune_type column
    return df[df['tune_type'].str.contains(tune_type, case=False, na=False)]


# apply all the filters at once
def apply_filters(search_text='', book='All', tune_type=''):
    # start with all tunes
    df = load_tunes_dataframe()

    # apply search if provided
    if search_text:
        df = search_by_title(df, search_text)

    # apply book filter if not 'All'
    if book != 'All':
        df = filter_by_book(df, book)

    # apply type filter if provided
    if tune_type:
        df = filter_by_type(df, tune_type)

    return df


# get statistics on tune types
def get_tune_type_stats(df):
    # count how many tunes of each type
    return df['tune_type'].value_counts()


# get most common key signatures
def get_most_common_keys(df, top_n=10):
    # count keys and return top N
    return df['key_signature'].value_counts().head(top_n)

# export dataframe to csv file
def export_to_csv(df, filename='tunes_export.csv'):
    # save to csv with utf-8 for cyrillic characters
    df.to_csv(filename, index=False, encoding='utf-8')
    return filename