import sqlite3

DB_NAME = "database.db"


def init_db():
    """Create the registros table if it doesn't exist yet."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS registros (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tipo TEXT,
            contenido TEXT,
            extra TEXT,
            fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()


def insertar(tipo, contenido, extra=""):
    """Insert a new record into the registros table as historial."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("""
        INSERT INTO registros (tipo, contenido, extra)
        VALUES (?, ?, ?)
    """, (tipo, contenido, extra))
    conn.commit()
    conn.close()


# Types each section is stored under in SQLite. Older rows used Spanish
# names, so both spellings are matched when an entry gets edited.
TIPOS_POR_SECCION = {
    "emotions": ("emotion", "emocion"),
    "reflections": ("reflection", "reflexion"),
    "goals": ("goal", "meta"),
    "moments": ("moment", "momento"),
    "chat": ("chat",),
}


def actualizar_texto(seccion, texto_anterior, texto_nuevo):
    """Update the newest record of a section whose text matches the old one.

    Return True if a row was changed.
    """
    tipos = TIPOS_POR_SECCION.get(seccion)
    if not tipos or not isinstance(texto_anterior, str):
        return False

    placeholders = ", ".join("?" for _ in tipos)

    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    # TRIM on both sides: pages save the text untrimmed in SQLite but trimmed in the JSON
    c.execute(f"""
        UPDATE registros SET contenido = ?
        WHERE id = (
            SELECT id FROM registros
            WHERE tipo IN ({placeholders}) AND TRIM(contenido) = ?
            ORDER BY id DESC LIMIT 1
        )
    """, (texto_nuevo, *tipos, texto_anterior.strip()))

    cambiado = c.rowcount > 0
    conn.commit()
    conn.close()
    return cambiado


def leer_todo():
    """Return every stored record ordered from oldest to newest."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT * FROM registros ORDER BY fecha ASC")
    data = c.fetchall()
    conn.close()
    return data
