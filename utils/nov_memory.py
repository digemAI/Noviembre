import glob
import json
import os
import uuid
from datetime import datetime
from pathlib import Path

from utils.nov_rutas import asegurar_carpeta, carpeta_datos, ruta_datos

# How many backups are kept: a copy is made before every save, so without a limit
# they pile up forever. The newest ones are enough to undo a mistake.
MAX_RESPALDOS = 10


def archivo_memoria():
    """The file that holds what Noviembre remembers (this visitor's, in demo mode)."""
    return ruta_datos("noviembre_memory.json")


def _now():
    """Return the current timestamp as an ISO-formatted string."""
    return datetime.now().isoformat(timespec="seconds")


def ensure_storage():
    """Create the Data folder and memory file if they don't exist."""
    asegurar_carpeta()

    if not os.path.exists(archivo_memoria()):
        with open(archivo_memoria(), "w", encoding="utf-8") as f:
            json.dump({"entries": []}, f, indent=2, ensure_ascii=False)


def load_memory():
    """Load and return the current memory state from disk."""
    ensure_storage()
    with open(archivo_memoria(), "r", encoding="utf-8") as f:
        return json.load(f)


def save_memory(data):
    """Persist the given memory state to the JSON file on disk.

    It writes to a temporary file and swaps it in at the end, so a crash halfway
    through never leaves a half-written memory file behind.
    """
    archivo = archivo_memoria()
    temporal = archivo + ".tmp"
    with open(temporal, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    os.replace(temporal, archivo)


def prune_backups(maximo=MAX_RESPALDOS):
    """Delete the oldest backups so only the newest `maximo` stay.

    The timestamp in the name sorts in time order, so sorting the names is enough.
    """
    respaldos = sorted(glob.glob(ruta_datos("noviembre_memory_backup_*.json")))
    for viejo in respaldos[: max(0, len(respaldos) - maximo)]:
        os.remove(viejo)


def backup_if_exists():
    """Back up the current memory file before it gets overwritten."""
    if os.path.exists(archivo_memoria()):
        backup_name = f"noviembre_memory_backup_{_now().replace(':','-')}.json"
        backup_path = os.path.join(carpeta_datos(), backup_name)

        # Copy current file content into a timestamped backup
        with open(archivo_memoria(), "r", encoding="utf-8") as src:
            with open(backup_path, "w", encoding="utf-8") as dst:
                dst.write(src.read())

        # Keep the folder tidy: only the newest backups stay
        prune_backups()


def append_entry(entry):
    """Stamp the given entry dict with an id and a timestamp and store it in memory."""
    backup_if_exists()
    data = load_memory()

    # Copy so the caller's dict isn't mutated, then stamp the id and the time
    entry = dict(entry)
    entry["id"] = uuid.uuid4().hex
    entry["timestamp"] = _now()

    # Add the new entry and persist the full memory back to disk
    data["entries"].append(entry)
    save_memory(data)

    # Callers that need to link another entry to this one keep the id
    return entry["id"]


def update_entry(entry_id, new_text, extra_fields=None):
    """Replace an entry's text, keeping the original and stamping the edit time.

    Return (section, previous_text) when the entry exists, otherwise None.
    """
    backup_if_exists()
    data = load_memory()

    for entry in data["entries"]:
        if entry.get("id") != entry_id:
            continue

        previous_text = entry.get("text")

        # Keep only the very first version, so repeated edits never erase what was written first
        entry.setdefault("original_text", previous_text)

        entry["text"] = new_text
        entry["edited_at"] = _now()

        # Apply anything recalculated from the new text, like the detected emotion
        if extra_fields:
            entry.update(extra_fields)

        save_memory(data)
        return entry.get("section"), previous_text

    return None


def get_entries(section=None):
    """Return all entries, optionally filtered by section."""
    data = load_memory()
    if section:
        return [e for e in data["entries"] if e.get("section") == section]
    return data["entries"]


def get_last_entry():
    """Return the most recently saved memory entry, if any exists."""
    data = load_memory()
    if "entries" in data and len(data["entries"]) > 0:
        return data["entries"][-1]
    return None


def _quitar_de_archivo(ruta, predicado):
    """Remove from one memory file the entries for which `predicado` is true.

    A copy that was kept from a removed entry loses its `from_chat` link, so it
    stands on its own and is counted by the patterns pages. Returns the removed
    entries; the file is left alone when nothing matches.
    """
    try:
        with open(ruta, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return []
    entradas = data.get("entries", []) if isinstance(data, dict) else []
    quitadas = [e for e in entradas if predicado(e)]
    if not quitadas:
        return []

    ids = {e.get("id") for e in quitadas}
    resto = [e for e in entradas if not predicado(e)]
    for e in resto:
        if e.get("from_chat") in ids:
            e.pop("from_chat")
    data["entries"] = resto

    temporal = ruta + ".tmp"
    with open(temporal, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    os.replace(temporal, ruta)
    return quitadas


def quitar_entradas(predicado):
    """Delete entries for good: from the memory file and from every backup of it.

    No new backup is made first, because it would keep the very text being deleted.
    Returns the entries removed from the memory file.
    """
    ensure_storage()
    quitadas = _quitar_de_archivo(archivo_memoria(), predicado)
    for respaldo in glob.glob(ruta_datos("noviembre_memory_backup_*.json")):
        _quitar_de_archivo(respaldo, predicado)
    return quitadas


def agregar_tal_cual(entradas, enlaces=None):
    """Put entries back exactly as they were, keeping their ids and dates.

    `enlaces` maps the id of an entry kept elsewhere (a saved copy) to the id of
    the chat entry it came from, so the copy points at its chat again and the
    patterns pages don't count the two. Returns how many entries went back.
    """
    if not entradas:
        return 0
    backup_if_exists()
    data = load_memory()
    existentes = {e.get("id") for e in data["entries"]}
    nuevas = [dict(e) for e in entradas if e.get("id") not in existentes]
    data["entries"].extend(nuevas)
    for e in data["entries"]:
        if enlaces and e.get("id") in enlaces:
            e["from_chat"] = enlaces[e["id"]]
    save_memory(data)
    return len(nuevas)


def actualizar_campos(entry_id, campos):
    """Set or change fields of an entry (its status, a follow-up mark) without touching its text.

    Returns True when the entry exists.
    """
    backup_if_exists()
    data = load_memory()
    for entry in data["entries"]:
        if entry.get("id") == entry_id:
            entry.update(campos)
            save_memory(data)
            return True
    return False
