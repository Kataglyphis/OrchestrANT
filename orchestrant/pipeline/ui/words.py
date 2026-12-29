"""The window's German words, OmniAccelerANT's own where it has the sentence; English is the key."""

from __future__ import annotations


GERMAN = {
    # The camera and profiling pages.
    "Camera": "Kamera",
    "Photo": "Foto",
    "Technical details": "Technische Details",
    "Log": "Protokoll",
    "Waiting for the first picture …": "Warte auf das erste Bild …",
    "Nothing found": "Nichts erkannt",
    "found": "erkannt",
    "Where the time and the machine's load go, since this window opened.": (
        "Wohin die Zeit geht und was der Rechner leistet, seit dieses Fenster offen ist."  # codespell:ignore ist,offen
    ),
    "Frame rate": "Bildrate",
    "Time per picture": "Zeit je Bild",
    "Load": "Auslastung",
    "Camera Input": "Kamera",
    "Inference Latency": "Erkennung je Bild",
    "Frame Budget Used": "Zeitbudget genutzt",
    "GPU Headroom": "Reserve",
    "System CPU": "Prozessor",
    "System RAM": "Arbeitsspeicher",
    "GPU Load": "Grafikkarte",
    "Power": "Leistung",
    "Energy": "Energie",
    "Detection": "Erkennung",
    "Resolution": "Auflösung",
    "Capture": "Aufnahme",
    # The photo page.
    "Choose an image file. It stays on this device: the monitor's own detector looks at it.": (
        "Eine Bilddatei wählen. Sie bleibt auf diesem Gerät: Der Detektor des Monitors sieht sie an."
    ),
    "Pick an image": "Bild wählen",
    "Try an example": "Beispiel ausprobieren",
    "Detecting…": "Erkennung läuft …",
    "Images": "Bilder",
    "Nothing found at {threshold} or more.": "Nichts ab {threshold} gefunden.",
    "{count} found in {time}": "{count} gefunden in {time}",
    "Detection failed: {message}": "Erkennung fehlgeschlagen: {message}",
    "Watch the camera": "Zur Kamera",
    # The devices page.
    "Devices": "Geräte",
    "ESP32-S3 board": "ESP32-S3-Platine",
    "A small board on a USB port. It reports its state here, and you can switch its LED. "
    "Whenever the camera detects something, the LED flashes.": (
        "Eine kleine Platine am USB-Anschluss. Sie meldet hier ihren Zustand, und ihre LED lässt sich schalten. "
        "Sobald die Kamera etwas erkennt, blitzt die LED auf."
    ),
    "This install has no link to the board: it lacks OxidANT's bridge.": (
        "Diese Installation hat keine Verbindung zur Platine: Ihr fehlt OxidANTs Brücke."
    ),
    "There is a problem with the board.": "Mit der Platine gibt es ein Problem.",
    "Serial port": "Serieller Anschluss",
    "No serial port found": "Kein serieller Anschluss gefunden",
    "Rescan serial ports": "Serielle Anschlüsse neu suchen",
    "Attach the board with its USB port and rescan. It appears as a serial device from Espressif.": (
        "Die Platine am USB-Anschluss einstecken und neu suchen. Sie erscheint als serielles Gerät von Espressif."
    ),
    "Connect": "Verbinden",
    "Disconnect": "Trennen",
    "Connected": "Verbunden",
    "Connecting…": "Verbinde …",
    "Disconnected": "Nicht verbunden",
    "Error": "Fehler",
    "Board": "Platine",
    "Uptime": "Laufzeit",
    "Free heap": "Freier Speicher",
    "Chip temperature": "Chip-Temperatur",
    "BOOT button": "BOOT-Taste",
    "held down": "gedrückt",
    "released": "losgelassen",
    "Latest detections": "Letzte Erkennungen",
    "On-device camera": "Kamera der Platine",
    "no hits yet": "noch keine Treffer",
    "{count} hits, {percent} %": "{count} Treffer, {percent} %",
    "Ping (last id {id})": "Ping (letzte ID {id})",
    "Status LED": "Status-LED",
    "The board shows any colour as on and black as off. A detection flashes the LED for 120 to 300 ms.": (
        "Die Platine zeigt jede Farbe als An und Schwarz als Aus. "
        "Eine Erkennung lässt die LED 120 bis 300 ms aufblitzen."
    ),
    "Apply": "Übernehmen",
    "Pulse 0.5 s": "Impuls 0,5 s",
    "Off": "Aus",
    # The assistant.
    "Assistant": "Assistent",
    "Model and settings": "Modell und Einstellungen",
    "Endpoint": "Endpunkt",
    "Local model": "Lokales Modell",
    "This install runs no local model: it has no ONNX Runtime GenAI of the chain.": (
        "Diese Installation führt kein lokales Modell aus: Ihr fehlt das ONNX Runtime GenAI der Chain."
    ),
    "This install has no assistant: it lacks OxidANT's bridge.": (
        "Diese Installation hat keinen Assistenten: Ihr fehlt OxidANTs Brücke."
    ),
    "Execution provider": "Ausführungsanbieter",
    "Base URL (without /v1)": "Basis-URL (ohne /v1)",
    "Model": "Modell",
    "API key": "API-Schlüssel",
    "System prompt": "Systemprompt",
    "Advanced": "Erweitert",
    "Maximum new tokens": "Höchstens neue Tokens",
    "Temperature": "Temperatur",
    "Top-k (0 keeps every token)": "Top-k (0 behält jedes Token)",
    "Seed (empty: a fresh answer each time)": "Seed (leer: jedes Mal eine neue Antwort)",
    "JSON schema for the answer (empty: free text)": "JSON-Schema der Antwort (leer: freier Text)",
    "Stop strings, one per line": "Stoppzeichenfolgen, eine pro Zeile",
    "New conversation": "Neues Gespräch",
    "Try one:": "Zum Ausprobieren:",
    "Language models on this device": "Sprachmodelle auf diesem Gerät",
    "Downloaded from the release OxidANT's model lock names and checked by SHA-256 before it is unpacked.": (
        "Aus dem Release geladen, das OxidANTs Modell-Lock nennt, und vor dem Entpacken per SHA-256 geprüft."
    ),
    "{name}: size not known yet": "{name}: Größe noch unbekannt",
    "Download": "Herunterladen",
    "Use": "Verwenden",
    "In use": "In Verwendung",
    "Cancel download": "Download abbrechen",
    "Downloading and checking: {done} of {total} MB": "Laden und prüfen: {done} von {total} MB",
    "Download a model first": "Erst ein Modell herunterladen",
    "Ask the agent": "Den Agenten fragen",
    "The agent reads the status of the camera, the detection and the board. It asks before every change.": (
        "Der Agent liest den Status von Kamera, Erkennung und Platine. Vor jeder Änderung fragt er."
    ),
    "{name} on this device": "{name} auf diesem Gerät",
    "the endpoint {url} ({model})": "der Endpunkt {url} ({model})",
    "Answered by {source}": "Geantwortet hat {source}",
    "Answers come from {source}.": "Es antwortet {source}.",
    # Why a download or a run failed.
    "The download failed its SHA-256 check and was deleted.": (
        "Der Download hat die SHA-256-Prüfung nicht bestanden und wurde gelöscht."
    ),
    "The download failed.": "Der Download ist fehlgeschlagen.",
    "The model archive was refused.": "Das Modellarchiv wurde abgelehnt.",
    "The model could not be saved.": "Das Modell konnte nicht gespeichert werden.",
    "The download was cancelled; nothing was kept.": "Der Download wurde abgebrochen; nichts wurde behalten.",
    "The model could not be loaded; check the model folder.": (
        "Das Modell ließ sich nicht laden; bitte den Modellordner prüfen."
    ),
    "This install cannot run a model itself; use an endpoint.": (
        "Diese Installation kann kein Modell selbst ausführen; bitte einen Server nutzen."
    ),
    "The chosen device is not available here; pick CPU.": (
        "Das gewählte Gerät gibt es hier nicht; bitte CPU wählen."
    ),
    "The server did not answer properly; check its address and that it runs.": (
        "Der Server hat nicht richtig geantwortet; bitte Adresse und Betrieb prüfen."
    ),
    "The server took too long to answer; try again, or a shorter question.": (
        "Der Server hat zu lange für die Antwort gebraucht; bitte erneut oder kürzer fragen."
    ),
    "The request was refused; check the settings.": (
        "Die Anfrage wurde abgelehnt; bitte die Einstellungen prüfen."
    ),
    "The model build cannot keep to a JSON schema; leave the schema empty.": (
        "Diese Modellversion kann kein JSON-Schema einhalten; bitte das Schema leer lassen."
    ),
    "The conversation is too long for the model; clear it or allow fewer new tokens.": (
        "Das Gespräch ist zu lang für das Modell; bitte leeren oder weniger neue Tokens erlauben."
    ),
    "The model gave no answer; ask again or put the question differently.": (
        "Das Modell hat keine Antwort gegeben; bitte erneut oder anders fragen."
    ),
    "The model stopped with an error while answering.": (
        "Das Modell ist beim Antworten mit einem Fehler abgebrochen."
    ),
    # The owner's page.
    "About me": "Über mich",
    "Read my blog": "Zu meinem Blog",
    "The owner's profile is not part of this install.": "Das Profil des Autors gehört nicht zu dieser Installation.",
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


def word(english: str, language: str, **values: object) -> str:
    """The sentence in the reader's language, its `{names}` filled from `values`."""
    said = GERMAN.get(english, english) if language == "de" else english
    return said.format(**values) if values else said


def problem(kinds: dict[str, str], kind: str) -> str:
    """The sentence for a failure kind."""
    return kinds.get(kind, kinds[""])
