"""The viewer's sentences in German and French; the English sentence is the key.

The data modules stay English: Windows arm64 loads them by file path, with nothing beside them.
Their sentences are translated where a card shows them.
"""

from __future__ import annotations

import locale
import re
from contextlib import contextmanager
from contextvars import ContextVar
from functools import cache
from typing import TYPE_CHECKING


if TYPE_CHECKING:
    from collections.abc import Iterator

# Each language by its own name.
LANGUAGES = {"de": "Deutsch", "en": "English", "fr": "Français"}

# What the cards say. English: German, French.
SAID = {
    # The page.
    "LLM benchmarks": ("LLM-Benchmarks", "Benchmarks de LLM"),
    "Light / dark": ("Hell / dunkel", "Clair / sombre"),
    "Language": ("Sprache", "Langue"),
    "Failed to load benchmark data": (
        "Die Benchmark-Daten konnten nicht geladen werden",
        "Impossible de charger les données des benchmarks",
    ),
    "Set {name} or run the benchmarks first so the manifest exists.": (
        "{name} setzen oder zuerst die Benchmarks ausführen, damit das Manifest vorhanden ist.",
        "Définissez {name} ou lancez d'abord les benchmarks pour que le manifeste existe.",
    ),
    "Generated {when} · LLM Stack Benchmark Suite": (
        "Erstellt {when} · LLM Stack Benchmark Suite",
        "Généré {when} · LLM Stack Benchmark Suite",
    ),
    # The host and the run.
    "Hardware": ("Hardware", "Matériel"),
    "Field": ("Feld", "Champ"),
    "Value": ("Wert", "Valeur"),
    "Incomplete host record — missing: {fields}. Cross-host comparisons with this run are unreliable.": (
        (
            "Angaben zum Rechner unvollständig, es fehlt: {fields}. "
            "Vergleiche dieses Laufs mit anderen Rechnern sind nicht verlässlich."
        ),
        (
            "Description de la machine incomplète, il manque : {fields}. "
            "Comparer cette exécution à celles d'autres machines n'est pas fiable."
        ),
    ),
    "Model benchmarks": ("Modell-Benchmarks", "Benchmarks du modèle"),
    "Model": ("Modell", "Modèle"),
    "Configs": ("Konfigurationen", "Configurations"),
    "Requests": ("Anfragen", "Requêtes"),
    "Errors": ("Fehler", "Erreurs"),
    "Avg overall tok/s": ("Tok/s gesamt im Mittel", "Tok/s global moyen"),
    "Generated": ("Erstellt", "Généré"),
    # Correctness.
    "Config": ("Konfiguration", "Configuration"),
    "Score": ("Ergebnis", "Score"),
    "Kind": ("Art", "Type"),
    "Expected": ("Erwartet", "Attendu"),
    "Answer": ("Antwort", "Réponse"),
    "ok": ("ok", "ok"),
    "FAIL": ("FALSCH", "ÉCHEC"),
    "yes": ("ja", "oui"),
    "Correctness: not checked": (
        "Richtigkeit: nicht geprüft",
        "Exactitude : non vérifiée",
    ),
    "These runs measured speed only. A model emitting garbage scores excellent tokens/sec, "
    "so speed alone cannot tell a working model from a broken one. Re-run with --correctness to verify.": (
        (
            "Diese Läufe haben nur die Geschwindigkeit gemessen. Auch ein Modell, das Unsinn ausgibt, erreicht "
            "sehr gute Token/s; die Geschwindigkeit allein sagt also nicht, ob ein Modell funktioniert. "
            "Zum Prüfen erneut mit --correctness ausführen."
        ),
        (
            "Ces exécutions n'ont mesuré que la vitesse. Un modèle qui produit n'importe quoi obtient aussi "
            "d'excellents tokens/s : la vitesse seule ne dit pas si un modèle fonctionne. "
            "Relancez avec --correctness pour vérifier."
        ),
    ),
    "Correctness: {headline} — {score}/{total} integrity answers": (
        "Richtigkeit: {headline} — {score}/{total} Integritätsantworten",
        "Exactitude : {headline} — {score}/{total} réponses d'intégrité",
    ),
    "A wrong integrity answer means broken kernels or an over-aggressive quantisation, not a slow model. "
    "Check the GGUF tensor types (inspect_gguf.py) before tuning for speed — the speed numbers below "
    "are meaningless if the output is wrong.": (
        (
            "Eine falsche Integritätsantwort bedeutet defekte Kernel oder eine zu starke Quantisierung, kein "
            "langsames Modell. Vor dem Optimieren die GGUF-Tensortypen prüfen (inspect_gguf.py): Bei falscher "
            "Ausgabe sagen die Geschwindigkeiten unten nichts aus."
        ),
        (
            "Une réponse d'intégrité fausse signale des noyaux défectueux ou une quantification trop forte, pas un "
            "modèle lent. Vérifiez les types de tenseurs GGUF (inspect_gguf.py) avant d'optimiser : si la sortie "
            "est fausse, les vitesses ci-dessous ne veulent rien dire."
        ),
    ),
    # Scored runs.
    "Benchmark": ("Benchmark", "Benchmark"),
    "Score [95% CI]": ("Ergebnis [95-%-KI]", "Score [IC 95 %]"),
    "cut": ("gekürzt", "coupé"),
    "Cut off by a server output cap — unmeasured, not failed": (
        "Von einer Ausgabegrenze des Servers abgeschnitten: nicht gemessen, nicht gescheitert",
        "Coupé par une limite de sortie du serveur : non mesuré, pas échoué",
    ),
    "err": ("Fehler", "err."),
    "Transport failures, excluded from the denominator": (
        "Übertragungsfehler, im Nenner nicht mitgezählt",
        "Erreurs de transport, exclues du dénominateur",
    ),
    "Total (s)": ("Gesamt (s)", "Total (s)"),
    "det.": ("det.", "dét."),
    "Repeats on a deterministic endpoint add no information": (
        "Wiederholungen an einem deterministischen Endpunkt bringen keine neue Information",
        "Répéter sur un serveur déterministe n'apporte aucune information",
    ),
    "Scored runs — coding and tool calling": (
        "Bewertete Läufe: Programmieren und Werkzeugaufrufe",
        "Exécutions notées : programmation et appels d'outils",
    ),
    "Scores carry their 95% interval. Two rows whose intervals overlap are NOT separable at this sample size, "
    "however different the fractions look.": (
        (
            "Jedes Ergebnis steht mit seinem 95-%-Intervall da. Überlappen sich die Intervalle zweier Zeilen, lassen "
            "sie sich bei dieser Stichprobengröße NICHT unterscheiden, egal wie verschieden die Anteile aussehen."
        ),
        (
            "Chaque score est donné avec son intervalle à 95 %. Deux lignes dont les intervalles se chevauchent ne "
            "peuvent PAS être départagées avec cet échantillon, même si les fractions semblent différentes."
        ),
    ),
    # The comparison.
    "Config Comparison": (
        "Vergleich der Konfigurationen",
        "Comparaison des configurations",
    ),
    "Answer (s)": ("Antwort (s)", "Réponse (s)"),
    "Wall time to a finished answer — rank by this, not by T/s": (
        "Zeit bis zur fertigen Antwort: danach ordnen, nicht nach T/s",
        "Temps jusqu'à la réponse complète : classez d'après lui, pas d'après T/s",
    ),
    "Time to first token: what a user waits on before anything appears": (
        "Zeit bis zum ersten Token: so lange wartet man, bis überhaupt etwas erscheint",
        "Temps jusqu'au premier token : l'attente avant que quoi que ce soit n'apparaisse",
    ),
    "Decode tok/s": ("Decode tok/s", "Décodage tok/s"),
    "Tokens after the first over the seconds spent decoding them, all requests pooled — the runner's Decode line": (
        "Token nach dem ersten je Sekunde Decodierzeit, alle Anfragen zusammen: die Decode-Zeile des Runners",
        "Tokens après le premier par seconde de décodage, toutes requêtes confondues : la ligne Decode du runner",
    ),
    "Overall tok/s": ("Tok/s gesamt", "Tok/s global"),
    "Completion tokens over the whole wall time, prefill and thinking included, all requests pooled — "
    "the runner's Overall line": (
        (
            "Ausgegebene Token je Sekunde Gesamtzeit, mit Prefill und Nachdenken, alle Anfragen zusammen: "
            "die Overall-Zeile des Runners"
        ),
        (
            "Tokens générés par seconde de temps total, prefill et réflexion compris, toutes requêtes confondues : "
            "la ligne Overall du runner"
        ),
    ),
    "Think": ("Denken", "Réflexion"),
    "Share of the output spent inside a think block — pure latency for an agent; N unknown = replies cut "
    "before any think marker, left out of the mean": (
        (
            "Anteil der Ausgabe in einem Denkblock, für einen Agenten reine Wartezeit; N unbekannt = Antworten, die "
            "vor jeder Denkmarke abgeschnitten wurden und im Mittel fehlen"
        ),
        (
            "Part de la sortie passée dans un bloc de réflexion, pure latence pour un agent ; N inconnues = réponses "
            "coupées avant toute balise de réflexion, exclues de la moyenne"
        ),
    ),
    "Local GPU utilization during the request; blank when no GPU was readable": (
        "Auslastung der lokalen GPU während der Anfrage; leer, wenn keine GPU auslesbar war",
        "Utilisation du GPU local pendant la requête ; vide si aucun GPU n'était lisible",
    ),
    "Comp. Tokens": ("Ausgabe-Token", "Tokens générés"),
    "Prompt Tokens": ("Prompt-Token", "Tokens du prompt"),
    # The bars.
    "Time to Finished Answer": (
        "Zeit bis zur fertigen Antwort",
        "Temps jusqu'à la réponse complète",
    ),
    "Time to First Token": (
        "Zeit bis zum ersten Token",
        "Temps jusqu'au premier token",
    ),
    "Decode tok/s (no prefill)": (
        "Decode tok/s (ohne Prefill)",
        "Décodage tok/s (sans prefill)",
    ),
    "Overall tok/s (whole request)": (
        "Tok/s gesamt (ganze Anfrage)",
        "Tok/s global (requête entière)",
    ),
    "CPU Usage": ("CPU-Auslastung", "Utilisation du CPU"),
    "RAM Usage": ("RAM-Belegung", "Utilisation de la RAM"),
    "GPU Utilization": ("GPU-Auslastung", "Utilisation du GPU"),
    "No run recorded {key}. Streaming metrics need --stream; older result files predate them.": (
        (
            "Kein Lauf hat {key} aufgezeichnet. Streaming-Werte brauchen --stream; "
            "ältere Ergebnisdateien kennen sie noch nicht."
        ),
        (
            "Aucune exécution n'a enregistré {key}. Les mesures de streaming demandent --stream ; "
            "les anciens fichiers de résultats ne les ont pas encore."
        ),
    ),
    # One run.
    "Drill Down": ("Einzelner Lauf", "Une exécution en détail"),
    "Per-Prompt Results": ("Ergebnisse je Prompt", "Résultats par prompt"),
    "Wall time to a finished answer; cut = stopped at max_tokens": (
        "Zeit bis zur fertigen Antwort; gekürzt = bei max_tokens abgebrochen",
        "Temps jusqu'à la réponse complète ; coupé = arrêté à max_tokens",
    ),
    "First answer (s)": ("Erste Antwort (s)", "Première réponse (s)"),
    "First answer token, after any thinking": (
        "Erstes Token der Antwort, nach dem Nachdenken",
        "Premier token de la réponse, après la réflexion",
    ),
    "Time to first token": (
        "Zeit bis zum ersten Token",
        "Temps jusqu'au premier token",
    ),
    "Decode": ("Decode", "Décodage"),
    "Decode rate excluding prefill": (
        "Decodierrate ohne Prefill",
        "Vitesse de décodage sans le prefill",
    ),
    "Prompt tokens processed per second before the first token": (
        "Prompt-Token je Sekunde vor dem ersten Token",
        "Tokens du prompt traités par seconde avant le premier token",
    ),
    "Share of output inside a think block; ? = cut before any marker": (
        "Anteil der Ausgabe in einem Denkblock; ? = vor jeder Denkmarke abgeschnitten",
        "Part de la sortie dans un bloc de réflexion ; ? = coupé avant toute balise",
    ),
    "Lane cores": ("Kerne der Lane", "Cœurs de la lane"),
    "Cores the serving process tree used during this request": (
        "Kerne, die der Server mit seinen Prozessen während dieser Anfrage nutzte",
        "Cœurs utilisés par le serveur et ses processus pendant cette requête",
    ),
    "Other cores": ("Andere Kerne", "Autres cœurs"),
    "Everything else the machine ran; * derived for an older report": (
        "Alles andere, was auf dem Rechner lief; * bei einem älteren Bericht abgeleitet",
        "Tout ce que la machine exécutait d'autre ; * déduit pour un ancien rapport",
    ),
    "CPU-rail joules per completion token, gross": (
        "Joule der CPU-Versorgung je ausgegebenem Token, brutto",
        "Joules de l'alimentation CPU par token généré, brut",
    ),
    "J/tok net": ("J/tok netto", "J/tok net"),
    "Net of the idle baseline": (
        "Abzüglich des Leerlaufs",
        "Après déduction de la consommation au repos",
    ),
    "Busiest proc": ("Aktivster Prozess", "Processus le plus actif"),
    "Process that burned the most CPU during this request": (
        "Prozess mit der meisten CPU-Zeit während dieser Anfrage",
        "Processus ayant pris le plus de temps CPU pendant cette requête",
    ),
    # Answers, load and energy.
    "Answers, load and energy": (
        "Antworten, Last und Energie",
        "Réponses, charge et énergie",
    ),
    "A reply cut at max_tokens is not an answer, and its time to one was not measured. Energy is the CPU-cluster "
    "rails only -- an NPU lane's own draw has no rail -- per completion token, as a ratio of sums. "
    "A CPU lane's speed is conditional on the other load beside it.": (
        (
            "Eine bei max_tokens abgeschnittene Ausgabe ist keine Antwort, ihre Zeit bis zur Antwort wurde nicht "
            "gemessen. Die Energie umfasst nur die Versorgung der CPU-Kerne (der Verbrauch einer NPU-Lane hat keinen "
            "eigenen Messpunkt), je ausgegebenem Token und als Verhältnis der Summen. Wie schnell eine CPU-Lane ist, "
            "hängt von der übrigen Last ab."
        ),
        (
            "Une sortie coupée à max_tokens n'est pas une réponse, et son temps de réponse n'a pas été mesuré. "
            "L'énergie ne couvre que l'alimentation des cœurs CPU (la consommation d'une lane NPU n'a pas de point de "
            "mesure), par token généré, en rapport de sommes. La vitesse d'une lane CPU dépend du reste de la charge."
        ),
    ),
    "Run": ("Lauf", "Exécution"),
    "Answered": ("Beantwortet", "Répondu"),
    "Replies finished inside max_tokens": (
        "Antworten, die innerhalb von max_tokens fertig wurden",
        "Réponses terminées dans la limite de max_tokens",
    ),
    "Mean time to the first answer token, after any thinking, over the answered replies": (
        "Mittlere Zeit bis zum ersten Token der Antwort, nach dem Nachdenken, über die beantworteten Anfragen",
        "Temps moyen jusqu'au premier token de la réponse, après la réflexion, sur les requêtes répondues",
    ),
    "Share of the output spent thinking; N unknown = cut before any marker": (
        "Anteil der Ausgabe, der auf Nachdenken entfällt; N unbekannt = vor jeder Denkmarke abgeschnitten",
        "Part de la sortie consacrée à la réflexion ; N inconnues = coupées avant toute balise",
    ),
    "Cores the serving process tree used": (
        "Kerne, die der Server mit seinen Prozessen nutzte",
        "Cœurs utilisés par le serveur et ses processus",
    ),
    "Everything else the machine ran, mean (max); * derived as cpu_percent x threads - lane cores for a report "
    "older than the field": (
        (
            "Alles andere, was auf dem Rechner lief, Mittel (Maximum); * bei älteren Berichten berechnet als "
            "cpu_percent x Threads - Kerne der Lane"
        ),
        (
            "Tout ce que la machine exécutait d'autre, moyenne (maximum) ; * pour un ancien rapport, calculé par "
            "cpu_percent x threads - cœurs de la lane"
        ),
    ),
    "Net": ("Netto", "Net"),
    "Whether the idle baseline held between before and after the requests; drifted means read gross": (
        "Ob der Leerlauf vor und nach den Anfragen gleich blieb; bei Abweichung gilt der Bruttowert",
        "Si la consommation au repos est restée la même avant et après les requêtes ; en cas de dérive, lire le brut",
    ),
    "Mean CPU-rail power over the requests": (
        "Mittlere Leistung der CPU-Versorgung während der Anfragen",
        "Puissance moyenne de l'alimentation CPU pendant les requêtes",
    ),
    # The serving runtime.
    "Serving runtime": ("Laufzeit des Servers", "Environnement du serveur"),
    "Two runs of one lane on different builds or flags are different measurements: on GenieX v0.7.0, --log info "
    "alone cost the NPU lane 13 % of its decode rate. 'installed binary' means the lane process was not visible "
    "(a WSL2 client), so the build is the installed one, not proven to be the one serving.": (
        (
            "Zwei Läufe einer Lane mit verschiedenen Builds oder Optionen sind verschiedene Messungen: Bei GenieX v0.7.0 "
            "kostete allein --log info die NPU-Lane 13 % ihrer Decodierrate. „Installiertes Programm“ heißt, dass der "
            "Prozess der Lane nicht sichtbar war (ein WSL2-Client): Genannt ist dann der installierte Build, ohne "
            "Nachweis, dass er auch geantwortet hat."
        ),
        (
            "Deux exécutions d'une lane avec des builds ou des options différents sont des mesures différentes : avec "
            "GenieX v0.7.0, --log info coûtait à lui seul 13 % de la vitesse de décodage de la lane NPU. « Programme "
            "installé » signifie que le processus de la lane n'était pas visible (un client WSL2) : le build indiqué est "
            "celui qui est installé, sans preuve que c'est lui qui a répondu."
        ),
    ),
    "Lane": ("Lane", "Lane"),
    "Endpoint": ("Endpunkt", "Serveur"),
    "Whose runtime is recorded: a lanes report names only its first lane's": (
        "Wessen Laufzeit aufgezeichnet ist: Ein Bericht über mehrere Lanes nennt nur die der ersten",
        "À qui appartient l'environnement enregistré : un rapport de plusieurs lanes ne nomme que celui de la première",
    ),
    "Runtime": ("Laufzeit", "Environnement"),
    "provenance.runtime: server, CLI, QAIRT, llama.cpp": (
        "provenance.runtime: Server, CLI, QAIRT, llama.cpp",
        "provenance.runtime : serveur, CLI, QAIRT, llama.cpp",
    ),
    "Seen": ("Erkannt an", "Vu par"),
    "Where the build was read from": (
        "Woher die Angabe zum Build stammt",
        "D'où vient l'indication du build",
    ),
    "Serve flags": ("Startoptionen", "Options de lancement"),
    "The lane's command line, minus --host": (
        "Die Befehlszeile der Lane ohne --host",
        "La ligne de commande de la lane, sans --host",
    ),
    # The server contract.
    "Server contract": ("Serververtrag", "Contrat du serveur"),
    "What each lane does, asked of the lane itself (orchestrant-bench contract). Highlighted: the answer moved "
    "since the lane's previous run -- what an upgrade changed. Hover a cell for its evidence.": (
        (
            "Was jede Lane tut, bei ihr selbst erfragt (orchestrant-bench contract). Hervorgehoben: Die Antwort weicht "
            "vom vorigen Lauf der Lane ab, etwa nach einem Update. Der Beleg erscheint beim Überfahren einer Zelle."
        ),
        (
            "Ce que fait chaque lane, demandé à la lane elle-même (orchestrant-bench contract). En évidence : la réponse "
            "a changé depuis l'exécution précédente de la lane, par exemple après une mise à jour. Survolez une cellule "
            "pour voir la preuve."
        ),
    ),
    "Check": ("Prüfung", "Vérification"),
}

# What benchmark_data and lab_data say, their figures already filled in.
TOLD = {
    "{path}: not a manifest (a JSON object)": (
        "{path}: kein Manifest (ein JSON-Objekt)",
        "{path} : pas un manifeste (un objet JSON)",
    ),
    "Architecture": ("Architektur", "Architecture"),
    "Cores / Threads": ("Kerne / Threads", "Cœurs / threads"),
    "{cores} cores / {threads} threads": (
        "{cores} Kerne / {threads} Threads",
        "{cores} cœurs / {threads} threads",
    ),
    "Yes": ("Ja", "Oui"),
    "No": ("Nein", "Non"),
    "Container": ("Container", "Conteneur"),
    "Ollama Host": ("Ollama-Host", "Hôte Ollama"),
    "unknown": ("unbekannt", "inconnu"),
    "unknown ({details})": ("unbekannt ({details})", "inconnu ({details})"),
    "Correct": ("Richtig", "Correct"),
    "Degraded": ("Beeinträchtigt", "Dégradé"),
    "BROKEN": ("DEFEKT", "DÉFECTUEUX"),
    "capability {score}/{total} -- not a kernel verdict": (
        "Fähigkeiten {score}/{total}, kein Urteil über die Kernel",
        "capacités {score}/{total}, sans verdict sur les noyaux",
    ),
    "{share}% ({count} unknown)": (
        "{share}% ({count} unbekannt)",
        "{share}% ({count} inconnues)",
    ),
    "no energy block: the report predates the meter": (
        "keine Energieangaben: Der Bericht ist älter als die Messung",
        "pas de données d'énergie : le rapport est antérieur à la mesure",
    ),
    "no meter": ("keine Messung", "pas de mesure"),
    "unavailable": ("nicht verfügbar", "indisponible"),
    "one idle baseline: its drift is unknown": (
        "Leerlauf nur einmal gemessen: Abweichung unbekannt",
        "repos mesuré une seule fois : dérive inconnue",
    ),
    "steady": ("stabil", "stable"),
    "idle baseline drifted {watts} W": (
        "Der Leerlauf wich um {watts} W ab",
        "la consommation au repos a dérivé de {watts} W",
    ),
    "idle baseline drifted {watts} W between before and after: read gross": (
        "Der Leerlauf wich zwischen vorher und nachher um {watts} W ab: Es gilt der Bruttowert",
        "la consommation au repos a dérivé de {watts} W entre avant et après : lire le brut",
    ),
    "DRIFTED {watts} W": ("ABWEICHUNG {watts} W", "DÉRIVE {watts} W"),
    "gross only": ("nur brutto", "brut seulement"),
    "no idle baseline, so nothing was netted": (
        "Leerlauf nicht gemessen, daher nichts abgezogen",
        "repos non mesuré, donc rien n'a été déduit",
    ),
    "older report: net was taken against one idle baseline, so its drift was never measured": (
        "älterer Bericht: Der Leerlauf wurde nur einmal gemessen, seine Abweichung also nie",
        "ancien rapport : le repos n'a été mesuré qu'une fois, sa dérive n'est donc pas connue",
    ),
    "not recorded": ("nicht aufgezeichnet", "non enregistré"),
    "not recorded; {flags}": (
        "nicht aufgezeichnet; {flags}",
        "non enregistré ; {flags}",
    ),
    "{lane} (runtime not recorded)": (
        "{lane} (Laufzeit nicht aufgezeichnet)",
        "{lane} (environnement non enregistré)",
    ),
    "lane process": ("Prozess der Lane", "processus de la lane"),
    "installed binary": ("installiertes Programm", "programme installé"),
    "not asked in this run": (
        "in diesem Lauf nicht gefragt",
        "pas demandé dans cette exécution",
    ),
}

_language: ContextVar[str] = ContextVar("language", default="en")


def system_language() -> str:
    """The system's language if the viewer speaks it, else English; Windows says "German_Germany"."""
    code = (locale.getlocale()[0] or "").lower()
    return {"de": "de", "ge": "de", "fr": "fr"}.get(code[:2], "en")


@contextmanager
def speaking(language: str) -> Iterator[None]:
    """Cards built inside speak `language`; one server shows several readers their own."""
    before = _language.set(language)
    try:
        yield
    finally:
        _language.reset(before)


def word(english: str, **values: object) -> str:
    """The sentence in the reader's language, its `{names}` filled from `values`."""
    said = _in(_language.get(), english) or english
    return said.format(**values) if values else said


def told(english: str) -> str:
    """A data module's sentence in the reader's language; a name or a figure stays as it is."""
    language = _language.get()
    if language == "en":
        return english
    if said := _in(language, english):
        return said
    for sentence, shape in _shapes():
        if found := shape.fullmatch(english):
            return word(sentence, **found.groupdict())
    return english


def _in(language: str, english: str) -> str | None:
    known = SAID.get(english) or TOLD.get(english)
    if known is None or language == "en":
        return None
    return known[0 if language == "de" else 1]


@cache
def _shapes() -> list[tuple[str, re.Pattern[str]]]:
    """The told sentences with figures, each as a pattern that finds them."""
    return [
        (
            sentence,
            re.compile(re.sub(r"\\\{(\w+)\\\}", r"(?P<\1>.+)", re.escape(sentence))),
        )
        for sentence in TOLD
        if "{" in sentence
    ]
