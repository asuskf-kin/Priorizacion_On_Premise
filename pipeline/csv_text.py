"""Texto de los CSV de prospectos: JSON de Dataplor aplanado y sin comillas.

El agente de limpieza (data_cleaning, 2026-11-23) escribe los prospectos gold con el JSON
de Dataplor aplanado a ``clave: valor | clave: valor`` para que el CSV abra bien en Google
Sheets y LibreOffice (con JSON entre comillas se partía en columnas). Este módulo lee las
dos formas y escribe los CSV de la priorización con el mismo formato.
"""

import json
import math

FLAT_SEPARATOR = " | "
KEY_SEPARATOR = ": "


def parse_scores(value):
    """``{fecha: score}`` desde JSON, texto aplanado o un dict; vacío si no hay datos."""
    if isinstance(value, dict):
        return value
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return {}
    text = str(value).strip()
    if not text or text == "{}":
        return {}
    if text.startswith("{"):
        parsed = json.loads(text)
        return parsed if isinstance(parsed, dict) else {}
    scores = {}
    for part in text.split(FLAT_SEPARATOR.strip()):
        key, sep, raw = part.strip().rpartition(KEY_SEPARATOR.strip())
        if not sep or not key.strip():
            continue
        try:
            scores[key.strip()] = float(raw)
        except ValueError:
            continue
    return scores


def _flat_value(value):
    if isinstance(value, dict):
        if not value:
            return "{}"
        # Atributos booleanos: solo los nombres que valen True (como el agente)
        if all(isinstance(v, bool) for v in value.values()):
            return FLAT_SEPARATOR.join(k for k, v in value.items() if v)
        return FLAT_SEPARATOR.join(f"{k}{KEY_SEPARATOR}{v}" for k, v in value.items())
    if isinstance(value, list):
        return FLAT_SEPARATOR.join(str(v) for v in value)
    return value


def flat_text(value):
    """Un valor listo para un CSV sin comillas: JSON aplanado, sin comas ni comillas dobles."""
    if isinstance(value, str):
        text = value.strip()
        if text.startswith(("{", "[")):
            try:
                value = json.loads(text)
            except ValueError:
                pass
    value = _flat_value(value)
    if not isinstance(value, str):
        return value
    return (
        value.replace("\r", " ").replace("\n", " ").replace(",", " -").replace('"', "'")
    )


def flatten_frame(df):
    """Copia del DataFrame con las columnas de texto aplanadas (para ``save_csv``)."""
    out = df.copy()
    for column in out.columns:
        if out[column].dtype == object:
            out[column] = out[column].map(flat_text)
    return out
