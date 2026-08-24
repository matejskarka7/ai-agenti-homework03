# AI Agents - Homework 03

Pro tento úkol jsem vytvořil jednoduchého Movie Recommendation Agenta pomocí OpenAI Agents SDK.

Agent umí vyhledat film přes TMDB API a podle uložených preferencí uživatele vyhodnotit, jestli je pro něj film vhodný.

Použil jsem tyto nástroje:
- `search_movies()` - vyhledání filmu přes TMDB
- `get_movie_details()` - získání detailních informací o filmu
- `get_user_preferences()` - načtení preferencí ze SQLite databáze
- `calculate_movie_score()` - výpočet doporučovacího skóre

Preference uživatele jsou uložené v jednoduché SQLite databázi. Skóre se počítá podle hodnocení filmu, žánru, jazyka a délky filmu.

## Spuštění

Instalace knihoven:

```bash
pip install -r requirements.txt
```

Je potřeba vytvořit `.env` soubor a doplnit vlastní API klíče:

```text
OPENAI_API_KEY=your_openai_api_key_here
TMDB_API_TOKEN=your_tmdb_api_token_here
```

Vytvoření databáze:

```bash
python create_database.py
```

Spuštění agenta:

```bash
python main.py
```

Příklad dotazu:

```text
Would Interstellar be a good movie for me? Use my stored preferences and calculate a recommendation score.
```