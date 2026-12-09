import csv
import re
from pathlib import Path

def clean_artist_name(name):
    """Clean and normalize artist names"""
    if not name:
        return ""
    name = name.strip()
    name = name.replace('"', '').replace("'", '')
    name = ' '.join(name.split())
    return name

ARTIST_EXCEPTIONS = {
    "The Orchestra & Chorus Of Gordon Jenkins",
    "John Scott Trotter & His Orchestra",
    "Henri Rene And His Orchestra",
    "Mitchell Ayres And His Orchestra",
    "John & Yoko/The Plastic Ono Band",
    "Tyler, The Creator",
    "King Gizzard and The Lizard Wizard",
}

def split_artists(artist_string):
    """
    Split grouped artists into individual artists.
    Handles: x, featuring, feat., &, with, commas, and
    """
    if not artist_string:
        return []
    
    # Clean the input
    artist_string = clean_artist_name(artist_string)

    exception_map = {}
    for i, exception in enumerate(ARTIST_EXCEPTIONS):
        if exception in artist_string:
            placeholder = f"___EXC{i}___"
            exception_map[placeholder] = exception
            artist_string = artist_string.replace(exception, placeholder)
        
    # Replace common separators with a standard delimiter
    # Order matters - do longer patterns first
    
    # Handle "featuring" and "feat."
    artist_string = re.sub(r'\s+featuring\s+', '|', artist_string, flags=re.IGNORECASE)
    artist_string = re.sub(r'\s+feat\.\s+', '|', artist_string, flags=re.IGNORECASE)
    artist_string = re.sub(r'\s+feat\s+', '|', artist_string, flags=re.IGNORECASE)
    
    # Handle "with"
    artist_string = re.sub(r'\s+with\s+', '|', artist_string, flags=re.IGNORECASE)
    
    # Handle " x " and " X "
    artist_string = re.sub(r'\s+x\s+', '|', artist_string, flags=re.IGNORECASE)

    # Handle "y" (slash separator)
    artist_string = re.sub(r'\s+y\s+', '|', artist_string, flags=re.IGNORECASE)

    # Handle "&"
    artist_string = re.sub(r'\s*&\s*', '|', artist_string)

    # Handle "+"
    artist_string = re.sub(r'\s*\+\s*', '|', artist_string)

    # Handle ", " (comma separator)
    artist_string = re.sub(r',\s*', '|', artist_string)
    
    # Handle " and " (usually before last artist in list)
    artist_string = re.sub(r'\s+and\s+', '|', artist_string, flags=re.IGNORECASE)
    
    # Split on our standard delimiter
    artists = artist_string.split('|')
    
    # Clean each artist
    artists = [clean_artist_name(a) for a in artists]
    
    # Remove empty strings
    artists = [a for a in artists if a]

    # Restore exceptions
    artists = [exception_map.get(a, a) for a in artists]
    
    return artists


def clean_csv(input_file, output_file='artists_cleaned.csv'):
    """
    Read a CSV, split grouped artists, write cleaned CSV
    """
    all_artists = set()
    
    # Read input CSV
    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            for row in reader:
                if row:  # Skip empty rows
                    artist_string = row[0]
                    
                    # Split grouped artists
                    individual_artists = split_artists(artist_string)
                    
                    for artist in individual_artists:
                        all_artists.add(artist)
    
    except FileNotFoundError:
        print(f"Error: {input_file} not found")
        return
    except Exception as e:
        print(f"Error reading file: {e}")
        return
    
    # Write output CSV
    try:
        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            # Sort for consistency
            for artist in sorted(all_artists):
                writer.writerow([artist])
        
        print(f"✓ Cleaned {len(all_artists)} unique artists")
        print(f"✓ Saved to {output_file}")
    
    except Exception as e:
        print(f"Error writing file: {e}")


def main():
    """Main function"""
    input_file = 'artists.csv'  # Change this to your input file
    output_file = 'artists_cleaned.csv'  # Change this to your output file
    
    print(f"Reading {input_file}...")
    clean_csv(input_file, output_file)


if __name__ == '__main__':
    main()