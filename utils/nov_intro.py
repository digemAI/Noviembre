"""What Noviembre says the very first time someone opens it. No Streamlit here."""
from utils.nov_idioma import t


def es_primer_uso(entries, chat_id):
    """True while everything saved belongs to this one chat, or nothing is saved yet.

    A person who already wrote in Emotions, Goals, etc. or has an older chat is not
    new, so they never see the introduction again.
    """
    return all(
        e.get("section") == "chat" and e.get("chat_id") == chat_id
        for e in entries
    )


def mensajes_de_bienvenida(nombre):
    """Three short bubbles: what this is, what it is not, and what it keeps.

    The last one says what is saved without saying where, so it stays true
    whether the app runs on this computer or on a public address.
    """
    return t("intro", n=nombre)
