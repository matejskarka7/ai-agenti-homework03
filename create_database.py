import sqlite3

# Vytvoření nebo otevření lokální databáze
connection = sqlite3.connect("movie_preferences.db")
cursor = connection.cursor()

# Tabulka pro uložení preferencí uživatele
cursor.execute("""
CREATE TABLE IF NOT EXISTS preferences (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    preference_type TEXT NOT NULL,
    value TEXT NOT NULL
)
""")

# Smazání starých hodnot při novém vytvoření databáze
cursor.execute("DELETE FROM preferences")

# Jednoduché testovací preference uživatele
preferences = [
    ("favorite_genre", "Science Fiction"),
    ("favorite_genre", "Thriller"),
    ("preferred_language", "English"),
    ("minimum_rating", "7.0"),
    ("maximum_runtime", "180"),
    ("avoid_genre", "Horror")
]

cursor.executemany(
    "INSERT INTO preferences (preference_type, value) VALUES (?, ?)",
    preferences
)

connection.commit()
connection.close()

print("Database created successfully.")