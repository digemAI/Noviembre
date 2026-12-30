"""Summarize the demo's anonymous usage counts. Run from the project root:

    python scripts/resumen_uso.py                       # reads Data/noviembre_uso.jsonl
    python scripts/resumen_uso.py logs_del_host.txt     # or a log saved from the host

Any line that starts with NOVIEMBRE_USO is read; everything else in a log is ignored.
Nothing here can show what anyone wrote, because it was never recorded.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.nov_uso import ARCHIVO, leer_eventos, resumir  # noqa: E402


def mostrar(resumen):
    def bloque(titulo, datos):
        print(f"\n{titulo}")
        if not datos:
            print("  (nada todavía)")
        for clave, valor in datos.items():
            print(f"  {clave}: {valor}")

    print(f"Del {resumen['desde']} al {resumen['hasta']}")
    print(f"\nVisitas: {resumen['visitas']}  (con al menos un mensaje: {resumen['visitas_con_mensaje']})")
    print(f"Mensajes: {resumen['mensajes']}  (por visita: mediana {resumen['mensajes_por_visita_mediana']}, máximo {resumen['mensajes_por_visita_max']})")
    print(f"Mensajes leídos con reglas de respaldo después de intentar la API: {resumen['con_respaldo_local']}")
    print(f"Exportaciones: {resumen['exportaciones']}   Importaciones: {resumen['importaciones']}")
    bloque("Visitas por día", resumen["visitas_por_dia"])
    bloque("Mensajes por motor", resumen["por_motor"])
    bloque("Páginas abiertas", resumen["paginas"])
    bloque("Guardados desde el chat, por sección", resumen["guardados_desde_el_chat"])
    bloque("Claude encendido o apagado", resumen["api_encendida_o_apagada"])
    bloque("Errores de la API, por tipo", resumen["errores_api"])


if __name__ == "__main__":
    ruta = sys.argv[1] if len(sys.argv) > 1 else ARCHIVO
    try:
        with open(ruta, "r", encoding="utf-8", errors="ignore") as f:
            eventos = leer_eventos(f)
    except OSError:
        print(f"No encontré {ruta}. Pásame el archivo con los registros.")
        sys.exit(1)
    if not eventos:
        print("No hay eventos en ese archivo todavía.")
        sys.exit(0)
    mostrar(resumir(eventos))
