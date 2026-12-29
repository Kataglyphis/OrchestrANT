"""The window's sentences in German and French; the English sentence is the key.

What OmniAccelerANT says too stands in ANThology's catalogues, the app's own sentences stand here.
"""

from __future__ import annotations

import json
from functools import cache

from orchestrant.paths import l10n_dir


LANGUAGES = ("de", "en", "fr")

# English: German, French.
OWN = {
    # The camera and profiling pages.
    "Live": ("Live", "Direct"),
    "Log": ("Protokoll", "Journal"),
    "Waiting for the first picture …": (
        "Warte auf das erste Bild …",
        "En attente de la première image…",
    ),
    "found": ("gefunden", "trouvés"),
    "Profiling": ("Profiling", "Profilage"),
    "Where the time and the machine's load go, since this window opened.": (
        "Wohin die Zeit geht und was der Rechner leistet, seit dieses Fenster offen ist.",  # codespell:ignore ist,offen
        "Où passent le temps et la charge de la machine depuis l'ouverture de cette fenêtre.",
    ),
    "Time per picture": ("Zeit je Bild", "Temps par image"),
    "Time per step": ("Zeit je Schritt", "Temps par étape"),
    "The median of the latest pictures. Each bar starts where the one above ended.": (
        "Der Median der letzten Bilder. Jeder Balken beginnt, wo der darüber endet.",
        "La médiane des dernières images. Chaque barre commence où la précédente s'arrête.",
    ),
    "Wait for the next picture": (
        "Auf das nächste Bild warten",
        "Attendre l'image suivante",
    ),
    "Draw into the picture": ("Ins Bild zeichnen", "Dessiner dans l'image"),
    "Hand it over to the window": ("An das Fenster übergeben", "Remettre à la fenêtre"),
    "Load": ("Auslastung", "Charge"),
    "Camera Input": ("Kamera", "Caméra"),
    "Inference Latency": ("Erkennung je Bild", "Détection par image"),
    "Frame Budget Used": ("Zeitbudget genutzt", "Budget de temps utilisé"),
    "GPU Headroom": ("Reserve", "Réserve"),
    "System CPU": ("Prozessor", "Processeur"),
    "System RAM": ("Arbeitsspeicher", "Mémoire vive"),
    "GPU Load": ("Grafikkarte", "Carte graphique"),
    "Power": ("Leistung", "Puissance"),
    "Energy": ("Energie", "Énergie"),
    "Capture": ("Aufnahme", "Capture"),
    # The photo page.
    "Choose an image file. It stays on this device: the monitor's own detector looks at it.": (
        "Eine Bilddatei wählen. Sie bleibt auf diesem Gerät: Der Detektor des Monitors sieht sie an.",
        "Choisissez un fichier image. Il reste sur cet appareil : le détecteur du moniteur l'examine ici.",
    ),
    "{count} found in {time}": (
        "{count} gefunden in {time}",
        "{count} trouvés en {time}",
    ),
    # The devices page.
    "This install has no link to the board: it lacks OxidANT's bridge.": (
        "Diese Installation hat keine Verbindung zur Platine: Ihr fehlt OxidANTs Brücke.",
        "Cette installation n'a pas de liaison avec la carte : il lui manque le pont d'OxidANT.",
    ),
    # The assistant.
    "Chat": ("Chat", "Discussion"),
    "This install runs no local model: it has no ONNX Runtime GenAI of the chain.": (
        "Diese Installation führt kein lokales Modell aus: Ihr fehlt das ONNX Runtime GenAI der Chain.",
        "Cette installation n'exécute aucun modèle local : il lui manque l'ONNX Runtime GenAI de la chaîne.",
    ),
    "This install has no assistant: it lacks OxidANT's bridge.": (
        "Diese Installation hat keinen Assistenten: Ihr fehlt OxidANTs Brücke.",
        "Cette installation n'a pas d'assistant : il lui manque le pont d'OxidANT.",
    ),
    "{name} on this device": ("{name} auf diesem Gerät", "{name} sur cet appareil"),
    # Why a download or a run failed.
    "The download failed its SHA-256 check and was deleted.": (
        "Der Download hat die SHA-256-Prüfung nicht bestanden und wurde gelöscht.",
        "Le téléchargement n'a pas passé la vérification SHA-256 et a été supprimé.",
    ),
    "The download failed.": (
        "Der Download ist fehlgeschlagen.",
        "Le téléchargement a échoué.",
    ),
    "The model archive was refused.": (
        "Das Modellarchiv wurde abgelehnt.",
        "L'archive du modèle a été refusée.",
    ),
    "The model could not be saved.": (
        "Das Modell konnte nicht gespeichert werden.",
        "Le modèle n'a pas pu être enregistré.",
    ),
    "This install cannot run a model itself; use an endpoint.": (
        "Diese Installation kann kein Modell selbst ausführen; bitte einen Server nutzen.",
        "Cette installation ne peut pas exécuter de modèle elle-même ; utilisez un serveur.",
    ),
    "The model build cannot keep to a JSON schema; leave the schema empty.": (
        "Diese Modellversion kann kein JSON-Schema einhalten; bitte das Schema leer lassen.",
        "Cette version du modèle ne peut pas respecter un schéma JSON ; laissez le schéma vide.",
    ),
    # The owner's page.
    "The owner's profile is not part of this install.": (
        "Das Profil des Autors gehört nicht zu dieser Installation.",
        "Le profil de l'auteur ne fait pas partie de cette installation.",
    ),
}

# What each failure kind of OxidANT means to the reader; another kind is told as the last.
DOWNLOAD_PROBLEMS = {
    "hash_mismatch": "The download failed its SHA-256 check and was deleted.",
    "archive": "The model archive was refused.",
    "storage": "The model could not be saved.",
    "cancelled": "The download was cancelled; nothing was kept.",
    "": "The download failed.",
}
RUN_PROBLEMS = {
    "model_load_failed": "The model could not be loaded; check the model folder.",
    "library_unavailable": "This install cannot run a model itself; use an endpoint.",
    "provider_unavailable": "The chosen device is not available here; pick CPU.",
    "endpoint_unreachable": "The server did not answer properly; check its address and that it runs.",
    "endpoint_status": "The server did not answer properly; check its address and that it runs.",
    "endpoint_timed_out": "The server took too long to answer; try again, or a shorter question.",
    "invalid_options": "The request was refused; check the settings.",
    "json_schema_unsupported": "The model build cannot keep to a JSON schema; leave the schema empty.",
    "context_length_exceeded": "The conversation is too long for the model; clear it or allow fewer new tokens.",
    "no_answer": "The model gave no answer; ask again or put the question differently.",
    "": "The model stopped with an error while answering.",
}


@cache
def shared(language: str) -> dict[str, str]:
    """ANThology's sentences in `language` by their English text; none where an install lacks the catalogues."""
    folder = l10n_dir()
    if folder is None:
        return {}
    english, other = (
        json.loads((folder / f"anthology_{code}.arb").read_text(encoding="utf-8"))
        for code in ("en", language)
    )
    return {
        english[key]: text for key, text in other.items() if not key.startswith("@")
    }


def word(english: str, language: str, **values: object) -> str:
    """The sentence in the reader's language, its `{names}` filled from `values`."""
    said = english
    if language != "en":
        own = OWN.get(english)
        german = language == "de"
        said = (
            own[0 if german else 1] if own else shared(language).get(english, english)
        )
    return said.format(**values) if values else said


def problem(kinds: dict[str, str], kind: str) -> str:
    """The sentence for a failure kind."""
    return kinds.get(kind, kinds[""])
