# 🎯 WebDAV Sync - 5-Minuten Tutorial

## Schritt-für-Schritt Anleitung für Nextcloud

### Vorbereitung (einmalig)

1. **Dateien entpacken:**
   ```bash
   unzip webdav_sync_complete.zip
   cd webdav_sync/
   ```

2. **Dependencies installieren:**
   ```bash
   pip3 install -r requirements.txt
   ```

3. **Scripts ausführbar machen:**
   ```bash
   chmod +x *.py
   ```

---

## 🚀 Erste Einrichtung

### Start des Setup-Tools

```bash
python3 setup_sync.py
```

Du siehst nun das Hauptmenü:

```
╔══════════════════════════════════════════════════════╗
║  WebDAV Sync - Hauptmenü                             ║
╚══════════════════════════════════════════════════════╝

Status:
  WebDAV-Verbindung: ❌
  Sync-Jobs: 0/0 aktiv

Menü:
  [1] WebDAV-Verbindung einrichten
  ...
```

---

### 1️⃣ WebDAV-Verbindung einrichten

**Wähle:** `1`

**Eingaben:**

```
Base URL: https://ihre-nextcloud.de/remote.php/dav/files/IHR-USERNAME

Nextcloud Username: ihr-username

Passwort: ********** (wird nicht angezeigt)
```

**Tipp:** Erstelle ein App-Passwort in Nextcloud:
- Einstellungen → Sicherheit → App-Passwörter
- Name: "WebDAV Sync"
- Passwort kopieren und hier einfügen

**Verbindung testen?** `j` (Ja)

✅ Wenn erfolgreich: Weiter zu Schritt 2

---

### 2️⃣ Ersten Sync-Job anlegen

**Im Hauptmenü:** `2`

**Beispiel: Dokumente synchronisieren**

```
Job Name: Dokumente
Source Path: /Dokumente
Destination Path: /Backup/Dokumente
Beschreibung: Wichtige Dokumente
Job aktiv? [J/n]: j
```

✅ Job wurde hinzugefügt!

**Weitere Jobs hinzufügen?**
- Im Hauptmenü erneut `2` wählen
- Beispiele:
  - Fotos: `/Fotos` → `/Backup/Fotos`
  - Projekte: `/Projekte` → `/Mirror/Projekte`

---

### 3️⃣ Jobs anzeigen

**Im Hauptmenü:** `3`

```
Konfigurierte Sync-Jobs: 2

[1] Dokumente 🟢 Aktiv
    Source:      /Dokumente
    Destination: /Backup/Dokumente
    Beschreibung: Wichtige Dokumente

[2] Fotos 🟢 Aktiv
    Source:      /Fotos
    Destination: /Backup/Fotos
```

---

### 4️⃣ Erste Synchronisation

**Im Hauptmenü:** `7`

**Optionen:**

```
Aktive Sync-Jobs: 2

  [1] Dokumente
  [2] Fotos
  
  [a] Alle Jobs ausführen
  [0] Abbrechen
```

**Wähle:** `a` (Alle Jobs)

**Ausgabe:**

```
INFO: WebDAV Mirror Sync - Gestartet
INFO: Führe 2 Sync-Job(s) aus

INFO: Starte Sync-Job: Dokumente
INFO:   /Dokumente -> /Backup/Dokumente
...
INFO: Job 'Dokumente' abgeschlossen in 2.34s
INFO:   Kopiert: 15 Dateien, 3 Ordner

INFO: Starte Sync-Job: Fotos
...

INFO: Alle Synchronisationen abgeschlossen!
INFO: Jobs: 2 erfolgreich, 0 fehlgeschlagen
```

✅ Fertig! Deine Dateien sind jetzt synchronisiert!

---

### 5️⃣ Konfiguration speichern und beenden

**Im Hauptmenü:** `s` (Speichern)

```
✅ Konfiguration gespeichert!
```

**Dann:** `0` (Beenden)

```
Konfiguration speichern? [J/n]: j
✅ Konfiguration gespeichert!

Auf Wiedersehen!
```

---

## ⏰ Automatisierung einrichten

### Cronjob für automatische Synchronisation

```bash
# Crontab öffnen
crontab -e
```

### Alle 15 Minuten alle Jobs synchronisieren:

```cron
*/15 * * * * /usr/bin/python3 /voller/pfad/zu/webdav_sync.py --config /voller/pfad/zu/sync_config.json
```

**Pfade herausfinden:**

```bash
# Python-Pfad
which python3
# z.B.: /usr/bin/python3

# Aktuelles Verzeichnis
pwd
# z.B.: /home/username/webdav_sync
```

**Komplettes Beispiel:**

```cron
*/15 * * * * /usr/bin/python3 /home/username/webdav_sync/webdav_sync.py --config /home/username/webdav_sync/sync_config.json >> /home/username/webdav_sync/cron.log 2>&1
```

---

## 🔧 Tipps & Tricks

### Job temporär deaktivieren

1. Setup-Tool starten: `python3 setup_sync.py`
2. Menü: `4` (Job bearbeiten)
3. Job-Nummer wählen
4. Status ändern: `j`

→ Job wird bei nächster Sync übersprungen

### Filter anpassen

1. Setup-Tool starten
2. Menü: `6` (Filter-Regeln verwalten)
3. `[a]` Filter hinzufügen
4. Pattern eingeben (z.B. `*.bak`)

### Logs anschauen

```bash
# Letzte 50 Zeilen
tail -50 webdav_sync.log

# Live verfolgen
tail -f webdav_sync.log

# Nur Fehler
grep ERROR webdav_sync.log
```

### Verbindung prüfen

```bash
# Im Setup-Tool
python3 setup_sync.py
→ [t] Verbindung testen

# Oder direkt
python3 test_webdav.py
```

---

## ❓ Häufige Probleme

### "401 Unauthorized"

**Ursache:** Falsches Passwort oder Username

**Lösung:**
1. App-Passwort in Nextcloud erstellen
2. Im Setup-Tool: `[1]` WebDAV-Verbindung neu einrichten
3. Neues App-Passwort eingeben

### "404 Not Found" bei Source

**Ursache:** Ordner existiert nicht in Nextcloud

**Lösung:**
1. In Nextcloud Web-Interface prüfen ob Ordner existiert
2. Pfad muss mit `/` beginnen
3. Pfad ist case-sensitive!

### Jobs werden nicht ausgeführt

**Ursache:** Job ist inaktiv

**Lösung:**
1. Setup-Tool: `[3]` Jobs anzeigen
2. Prüfe Status (🟢 Aktiv / 🔴 Inaktiv)
3. Bei Bedarf: `[4]` Job bearbeiten und aktivieren

### Zu viele Dateien werden synchronisiert

**Ursache:** Filter zu wenig restriktiv

**Lösung:**
1. Setup-Tool: `[6]` Filter-Regeln
2. Weitere Patterns hinzufügen
3. Log prüfen welche Dateien kopiert werden

---

## 📚 Weitere Dokumentation

- **Vollständige Anleitung:** `README_SETUP.md`
- **Technische Details:** `README.md`
- **Schnelleinstieg:** `QUICKSTART.md`

---

## 🎓 Beispiel-Szenarien

### Szenario 1: Persönliches Backup

**Jobs:**
- Dokumente → Backup/Dokumente
- Fotos → Backup/Fotos
- Desktop → Backup/Desktop

**Cron:** Täglich um 2 Uhr nachts
```cron
0 2 * * * /usr/bin/python3 .../webdav_sync.py
```

### Szenario 2: Team-Synchronisation

**Jobs:**
- Projekt-A → Mirror/Projekt-A (alle 15 Min)
- Projekt-B → Mirror/Projekt-B (alle 15 Min)
- Archiv → Backup/Archiv (wöchentlich)

**Cron:**
```cron
*/15 * * * * ... --job "Projekt-A"
*/15 * * * * ... --job "Projekt-B"
0 3 * * 0 ... --job "Archiv"
```

### Szenario 3: Selektives Backup

**Jobs:**
- Wichtig → Backup/Wichtig (stündlich, aktiv)
- Weniger-Wichtig → Backup/Normal (täglich, aktiv)
- Alt → Backup/Archiv (monatlich, inaktiv - manuell aktivieren)

---

## ✅ Checkliste für Ersteinrichtung

- [ ] Dateien entpackt
- [ ] Dependencies installiert (`pip3 install -r requirements.txt`)
- [ ] Setup-Tool gestartet (`python3 setup_sync.py`)
- [ ] WebDAV-Verbindung eingerichtet
- [ ] Verbindung erfolgreich getestet
- [ ] Mindestens einen Sync-Job angelegt
- [ ] Erste Synchronisation durchgeführt
- [ ] Konfiguration gespeichert
- [ ] Cronjob eingerichtet (optional)
- [ ] Log-Datei überprüft

---

**Fertig! Viel Erfolg mit WebDAV Sync! 🎉**

Bei Fragen oder Problemen:
1. Log-Datei prüfen: `tail -50 webdav_sync.log`
2. Verbindung testen: `python3 test_webdav.py`
3. Setup-Tool nutzen: `python3 setup_sync.py`
