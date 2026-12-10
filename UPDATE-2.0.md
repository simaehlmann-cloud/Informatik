# Bit für Bit – Entwicklungsstand 2.0.0

Stand: 10. Dezember 2026. Grundlage: bereitgestelltes Projekt der Version 1.0.1.

## Ergebnis
Vollständiges aktualisiertes Quellprojekt, noch kein veröffentlichter oder signierter App-Store-Build. 12 Themen, 48 Stationen, je drei Stufen (144 Lerneinheiten). Alle 36 bisherigen Stationen und ihre IDs bleiben erhalten. Deutsch und Englisch, weiterhin ohne Internet, Cloud-Konto, Werbung oder neue laufende Kosten. Die bisherige Bundle-ID und Mindestversion iOS 15 bleiben unverändert.

### Neue Inhalte
- Algorithmen: klare und ausführbare Anweisungen, Reihenfolge, EVA, Flussdiagramme, Bedingungen und Wiederholungen. Eigenständige Alltagsbeispiele (z. B. Fahrkartenautomat, Taschenlampe, Akku, Eintrittskarte), eigenständig gezeichnete Diagramme. Die vorgelegten Buchseiten wurden nur als fachliche Orientierung verwendet; keine Buchtexte, Bilder oder Aufgaben übernommen.
- Digitale Logik: UND, ODER, NICHT, XOR, visualisierte Eingänge und Ausgänge; die richtige Lösung zeigt den Ausgang.
- KI: feste Regeln gegenüber gelernten Mustern, Trainingsbeispiele, Turing-Test, kritische Prüfung von Ergebnissen. Keine live angebundene KI, keine Anbieternamen, keine aktuellen Modellversionen. Der Turing-Test ist kein Nachweis von Bewusstsein.
- Keine neuen Themen Datenbanken oder textbasierte Programmierung.

### Bedienung, Förderung und Technik
- Startseite mit nächster/zuletzt geöffneter Station, gezielter Wiederholung (nach Sternen auf der eigenen Stufe) und fünf gemischten Kurztrainingsfragen. Kurztraining verändert den regulären Stationsfortschritt nicht.
- Fortsetzung auf Stationsebene: eine zuletzt unvollendete Station wird neu gestartet; kein Speichern einzelner laufender Aufgaben. Einsteiger bleiben kurze Einheiten mit wenigen Antwortoptionen, Tipps und Erklärungen.
- Rückmeldungen vor Doppelbedienung geschützt, Lösungskontrollen abgesichert, Antwortoptionen vorlesbar, reduzierte Animationen bei entsprechender Systemeinstellung. Kein vollständiges Accessibility-Audit.
- Lokal nach Lernstufe getrennte neue Statistiken und Speicherung der letzten Station. Alte aggregierte Statistik bleibt erhalten und wird nicht nachträglich geschätzt. QR-Format bleibt kompatibel und überträgt weiterhin nur aggregierte Fehlerstatistik; nach Stufe gefilterte Auswertung kann deshalb für Alt-/QR-Daten nur Sterne verwenden.
- Testzugang in nativer App und regulärem Webbetrieb nicht als window.__test verfügbar. Lokaler HTTP-Testbetrieb bleibt möglich. Das ist keine manipulationssichere Prüfung.
- Reihenfolge beim Start korrigiert, damit leere lokale Daten nicht die Rücksicherung aus nativen Preferences verhindern. Native Wiederherstellung muss auf einem Gerät getestet werden.

### Korrekturen an bestehenden Übungen
- Dateigrößen mit konkreten Beispielwerten statt nicht eindeutig vergleichbarer Dateitypen; ASCII-Buchstaben statt pauschal ein Byte pro Buchstabe; Zugriffsgeschwindigkeit mit Szenario.
- Tabellen-Mittelwert 8,64 EUR bezieht sich auf den Gesamtpreis pro Tabellenzeile, nicht den Einzelpreis. ANZAHL/COUNT ignoriert leere Zellen. Formelparser weist mehrere ungültige Syntaxfälle ab. Zusammenhang in Diagrammen bedeutet nicht automatisch Ursache.
- Passwort-Lernstoff: lange, einzigartige, zufällige Passwörter; Regelspiel explizit als Spiel. Das Brute-Force-Zeitmodell ist eine theoretische maximale Suchdauer bei festgelegter Rate ohne Sperre. Bestehende Profil-Passwortregeln bleiben absichtlich unverändert, damit niemand ausgesperrt wird.
- Datenschutz-Lernstoff: Art. 8 DSGVO auf direkt Kindern angebotene Online-Dienste mit Einwilligung als Grundlage begrenzt; Löschungsrecht und AGB präzisiert; besonderer Schutz biometrischer Daten im Kontext eindeutiger Identifikation.
- Die bestehende Prüfsuite kontrolliert u. a. Lösbarkeit, Antwortwerte, Caesar/Vigenère, Binärwerte, Tabellenformeln, Roboterpfade, PC-Konfiguration, Einsteigergrenzen, Texte, Übersetzungen und QR-Codes. Zusätzlich wurden die oben genannten inhaltlichen Unschärfen manuell korrigiert. Das ersetzt keine vollständige unabhängige fachliche Einzelredaktion jedes Texts.

## Testprotokoll

### Statische Prüfung
`node validate.js` — **18.895 Prüfungen, 0 Fehler**. Enthält neu die Prüfung der unveränderten ersten 36 Stations-IDs, einen Abgabecode mit 36 Stationen, leere Zellen und fehlerhafte Formelsyntax. Alter Abgabecode in der ursprünglichen Reihenfolge wurde erfolgreich dekodiert.

### Chromium-DOM-Integrationstest
`CHROMIUM_PATH=/usr/bin/chromium python tools/dom-test.py` — **985 gezählte Prüfungen, 0 Fehler**.

| Sprache | Stufe | Stationen | erfolgreich durchlaufene Aufgabenrunden | Fehler |
|---|---:|---:|---:|---:|
| Deutsch | 1 | 48 | 153 | 0 |
| Deutsch | 2 | 48 | 226 | 0 |
| Deutsch | 3 | 48 | 246 | 0 |
| Englisch | 1 | 48 | 153 | 0 |
| Englisch | 2 | 48 | 226 | 0 |
| Englisch | 3 | 48 | 246 | 0 |
| Gesamt | | 288 | 1250 | 0 |

Die 288 Durchläufe umfassen 216 Kombinationen der 36 bestehenden Stationen sowie 72 Kombinationen der neuen Stationen. Test läuft mit den echten JS-Dateien und Browser-DOM, eingebautem Lösungsmechanismus, simuliertem Storage und ohne native Brücke. Geprüft sind u. a. Erreichen des Abschlusses, drei Sterne, stufenspezifische Statistik, ausgewählte falsche Quizantworten mit Wiederholung, Caesar-Fehler und Überspringen, Dashboard, fünf Fragen im Kurztraining und fehlende öffentliche Testattribute. Nicht jeder mögliche falsche Lösungsweg, jede Drag-and-drop-Geste oder jede Geräteauflösung wurde damit geprüft.

### Nicht verifiziert
- Kein Xcode/Mac, keine Signatur, kein iOS-Simulator und keine echten iOS-Geräte in der Testumgebung. Kein bestätigtes Xcode-27-Archiv.
- Kein vollständiges adaptives Aufgabenmodell auf Einzelfragenebene, kein separater Wissenscheck, keine neuen Abzeichen, keine QR-Unterrichtsaufträge, Wochenpläne, PDF-Berichte oder manuelle Backup-/Importfunktion. Diese sind bewusst nicht in diesem Entwicklungsstand enthalten; zuerst Stabilität und einfache Lernoberfläche sichern.

## Nachtrag 10.12.2026 (zweiter TestFlight-Build 2.0.0)
- Tippfehler „Pflaumenn“ korrigiert (KI → Aus Beispielen lernen).
- NICHT-Schaltung: doppelte Frage (NICHT 0) auf Stufe 2 durch „Wie viele Eingänge hat ein NICHT-Gatter?“ ersetzt.
- Klassenauswertung mit Stufenfilter: Gibt es keine Statistik je Stufe (QR-Abgaben, ältere Daten), wird wieder die Gesamtstatistik herangezogen (wie in 1.0.1). Vorher zählte jede Station mit ≥ 2 Sternen als „sicher“, unabhängig von den Fehlern.
- `smoketest.py` läuft wieder vollständig (3.026 Prüfungen, 0 Fehler).
- Rechtstexte im Web ziehen um nach https://simaehlmann-cloud.github.io/rechtliches/bit-fuer-bit/ (Erzeugung in `docs/rechtliches/bit-fuer-bit/`); die alten Dateien in `docs/` bleiben bis zur Veröffentlichung von 2.0 liegen.
- Workflows: „Prüfen“ nur noch von Hand und automatisch als Linux-Vorstufe von „iOS TestFlight“.
- Screenshots und Vorschauvideos für 2.0 neu erzeugt.

## Xcode 27 und Freigabe
- Capacitor 8.6.x, Swift Package Manager, UIScene-Lebenszyklus; überflüssiger UISceneStoryboardFile-Eintrag entfernt.
- iOS-TestFlight-Workflow auf Xcode-27-Runner und Xcode-27-Auswahl eingestellt, prüft zusätzlich Xcode und iPhoneOS-SDK auf Hauptversion >=27. Apple-Vorgabe für App-Store-Uploads ab April 2027: iOS-27-SDK oder neuer. iOS-Mindestversion weiterhin 15.
- Versionsnummern 2.0.0 in package.json, package-lock.json, APP und Xcode-Projekt; Rechtstexte neu generiert.

Vor Veröffentlichung: bestehendes GitHub-Repository sichern; Dateien in separatem Branch übernehmen (keine Secrets ändern); Workflow „Prüfen“ grün abwarten; „iOS TestFlight“ ausführen und Xcode-/SDK-Ausgabe sowie Signatur prüfen. Auf einem Testgerät mit bestehender Version 1.0.1 zuerst reale Test-Lernstände anlegen und dann aktualisieren (ohne Löschen der App). Prüfen: Sterne, Profil-/Elternpasswörter, Klassen, alte QR-Abgaben, native Sicherung bei Neustart, Gastmodus, Kamera/Foto/Textcode, CSV-Export, Vorlesen, Dark Mode, große Schrift, VoiceOver und iPad-Layout. Test mit iOS 27 und möglichst einem älteren unterstützten iOS-Gerät. Erst nach bestandener TestFlight-Freigabe in App Store Connect veröffentlichen.

Fachliche Referenzen: NIST SP 800-63B-4 (Passwortempfehlungen, https://pages.nist.gov/800-63-4/sp800-63b.html), DSGVO Art. 8 und 9 (https://eur-lex.europa.eu/eli/reg/2016/679/oj), Apple Developer (https://developer.apple.com/news/upcoming-requirements/), Capacitor-Dokumentation (https://capacitorjs.com/docs).
