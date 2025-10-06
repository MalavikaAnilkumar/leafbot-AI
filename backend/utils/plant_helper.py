import pandas as pd

def load_dataset(path: str):
    """Load plant dataset from CSV."""
    return pd.read_csv(path)

def search_plants(df, query):
    """Search for plants by name (case-insensitive)."""
    query = query.lower()
    results = df[df['Common Name'].str.lower().str.contains(query)]
    return results

def match_plant_in_text(df, text):
    """Try to find a plant name mentioned in GPT result text."""
    for name in df['Common Name']:
        if name.lower() in text.lower():
            return df[df['Common Name'].str.lower() == name.lower()]
    return None
