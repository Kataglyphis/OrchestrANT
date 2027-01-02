<!-- Aus privacy.toml gebaut. Dort ändern, dann privacy_facts.py --write aus ANTfrastructure starten. -->

# Datenschutzerklärung für OrchestrANT

Für das installierte Programm und das Python-Paket. Stand: 2. Januar 2027. [English](PRIVACY.md)

**Kurz gesagt:** OrchestrANT arbeitet auf deinem eigenen Gerät. Es gibt kein Konto und keine Werbung, und mir wird nichts gesendet. Es
verbindet sich mit GitHub, wenn du ein Sprachmodell herunterlädst, und mit einem Server, wenn du einen angibst. Ein
Baustein von Microsoft unter Windows kann [an Microsoft berichten](#verbindungen-zu-anderen-firmen).

Verantwortlich: Jonas Heinle, [contact@jonasheinle.de](mailto:contact@jonasheinle.de)

## Womit es arbeitet

| Daten | Was damit geschieht |
| --- | --- |
| Kamerabilder und Fotos | Es sucht darin nach Menschen, Tieren und Gegenständen, auf deinem Gerät. Es speichert sie nicht. |
| Was es gefunden hat | Bleibt im Arbeitsspeicher, damit der Assistent Fragen dazu beantworten kann. Weg, wenn du das Programm schließt. |
| Chats mit einem Modell auf deinem Gerät | Sie bleiben auf deinem Gerät und werden nicht gespeichert. |
| Chats mit einem Server | Gibst du die Adresse eines Servers ein, gehen deine Nachrichten und das Gespräch davor an diesen Server. Sein Betreiber entscheidet, was damit geschieht. Deinen API-Schlüssel speichert das Programm nicht. |
| Deine eigenen Dokumente | Wenn du einen Ordner über die Kommandozeile einliest, kommt der Text seiner Dokumente in eine Index-Datei auf deinem Gerät, an dem Ort, den du angibst. |
| Die Anzeige im Browser (`--web`) | Nur dein eigenes Gerät kann sie öffnen, außer du wählst mit `--host` eine andere Adresse. Dann sieht jeder in diesem Netz das Bild. Es gibt kein Passwort, und die Verbindung ist nicht verschlüsselt. |
| Einstellungen und Sprachmodelle | Unter Windows in `%LOCALAPPDATA%\OrchestrANT`, unter Linux in `~/.local/share/orchestrant`. |
| Ein Protokoll | Was das Programm getan hat, und seine Fehler. Unter Windows in `%LOCALAPPDATA%\OrchestrANT\logs`, unter Linux in `~/.local/state/orchestrant/logs`. Es wird nie gesendet. |

## Verbindungen zu anderen Firmen

### GitHub

- Wann: Du lädst ein Sprachmodell herunter. Die Seite des Assistenten fragt auch nach der Größe der Modelle.
- Sie bekommt: Deine IP-Adresse und was abgerufen wurde
- [Ihre Datenschutzerklärung](https://docs.github.com/privacy)

### Microsoft

- Wann: Unter Windows nutzt die Erkennung auf der Grafikkarte DirectML von Microsoft. Microsoft hat darin einen Nutzungsbericht eingebaut.
- Sie bekommt: Technische Daten zur Nutzung, zum Beispiel Grafikkarte und Fehler. Laut Lizenz von Microsoft kannst du vieles davon abschalten, aber nicht alles. Die Windows-Einstellungen stehen unter *Einstellungen → Datenschutz und Sicherheit → Diagnose und Feedback*. Ich bekomme sie nicht.
- [Ihre Datenschutzerklärung](https://aka.ms/privacy)

Jede Firma behandelt diese Daten nach ihrer eigenen Datenschutzerklärung.

## Deine Daten löschen

Beim Deinstallieren bleiben die oben genannten Ordner liegen. Lösche sie und jede Index-Datei, die du angelegt hast.

## Deine Rechte

Ich bekomme von dem Programm keine Daten. Deshalb habe ich keine, die ich zeigen, berichtigen oder
löschen könnte. Wenn du mir schreibst, nutze ich deine Nachricht nur für die Antwort. Bei Fragen,
oder wenn hier etwas nicht stimmt, schreib an die Adresse oben. Du kannst dich auch bei einer
Datenschutzbehörde beschweren.

## Änderungen

Eine neue Fassung dieser Seite ersetzt diese. Der
[Verlauf](https://github.com/Kataglyphis/OrchestrANT/commits/develop/PRIVACY.de.md) zeigt jede Änderung.
