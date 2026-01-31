# WebDAV Sync - Interaktives Setup System

## 🎯 Neue Features

✅ **Mehrere Sync-Jobs** - Synchronisiere beliebig viele Ordnerpaare  
✅ **Interaktives Menü** - Komplette Konfiguration über Text-Menü  
✅ **Nextcloud-optimiert** - Speziell für Nextcloud WebDAV  
✅ **Job-Management** - Jobs hinzufügen, bearbeiten, löschen, aktivieren/deaktivieren  
✅ **Einzelne oder alle Jobs** - Führe spezifische Jobs oder alle auf einmal aus  

---

## 🚀 Schnellstart

### 1. Interaktives Setup starten

```bash
python3 setup_sync.py
```

### 2. Im Menü:

1. **WebDAV-Verbindung einrichten** (Nextcloud URL, Username, Passwort)
2. **Sync-Jobs hinzufügen** (z.B. Dokumente, Fotos, Projekte)
3. **Verbindung testen**
4. **Synchronisation ausführen**

### 3. Fertig! 🎉

---

## 📋 Menü-Übersicht

```
╔══════════════════════════════════════════════════════╗
║  WebDAV Sync - Hauptmenü                             ║
╚══════════════════════════════════════════════════════╝

Status:
  WebDAV-Verbindung: ✅
  Sync-Jobs: 3/4 aktiv

Menü:
  [1] WebDAV-Verbindung einrichten
  [2] Neuen Sync-Job hinzufügen
  [3] Sync-Jobs anzeigen
  [4] Sync-Job bearbeiten
  [5] Sync-Job löschen
  [6] Filter-Regeln verwalten
  [7] Synchronisation ausführen
  [t] Verbindung testen
  [s] Konfiguration speichern
  [0] Beenden
```

---

## 🔧 Detaillierte Anleitung

### WebDAV-Verbindung einrichten

**Nextcloud Base URL Format:**
```
https://ihre-nextcloud.de/remote.php/dav/files/USERNAME
```

⚠️ **Wichtig:** Ersetzen Sie `USERNAME` durch Ihren echten Nextcloud-Benutzernamen!

**Beispiele:**
- `https://cloud.example.com/remote.php/dav/files/marco`
- `https://nextcloud.meinedomain.de/remote.php/dav/files/admin`

**App-Passwort empfohlen:**
1. In Nextcloud: Einstellungen → Sicherheit
2. "Neues App-Passwort" erstellen
3. Namen vergeben (z.B. "WebDAV Sync")
4. Generiertes Passwort verwenden

---

### Sync-Jobs hinzufügen

**Beispiel 1: Dokumente sichern**
```
Job Name:        Dokumente
Source:          /Dokumente
Destination:     /Backup/Dokumente
Beschreibung:    Tägliche Dokumenten-Sicherung
Status:          Aktiv
```

**Beispiel 2: Fotos spiegeln**
```
Job Name:        Fotos
Source:          /Fotos/2024
Destination:     /Mirror/Fotos-2024
Beschreibung:    Fotobibliothek 2024
Status:          Aktiv
```

**Beispiel 3: Projektarchiv**
```
Job Name:        Alte Projekte
Source:          /Projekte/Archiv
Destination:     /Backup/Archiv
Beschreibung:    Abgeschlossene Projekte
Status:          Inaktiv (wird nicht synchronisiert)
```

---

### Job-Verwaltung

**Jobs anzeigen:**
```
Konfigurierte Sync-Jobs: 4

[1] Dokumente 🟢 Aktiv
    Source:      /Dokumente
    Destination: /Backup/Dokumente
    Beschreibung: Wichtige Dokumente

[2] Fotos 🟢 Aktiv
    Source:      /Fotos
    Destination: /Backup/Fotos

[3] Projekte 🟢 Aktiv
    Source:      /Projekte
    Destination: /Mirror/Projekte

[4] Archiv 🔴 Inaktiv
    Source:      /Archiv
    Destination: /Backup/Archiv
```

**Job bearbeiten:**
- Status umschalten (Aktiv ↔ Inaktiv)
- Pfade ändern
- Beschreibung aktualisieren

**Job löschen:**
- Mit Sicherheitsabfrage
- Permanent aus Konfiguration entfernen

---

### Filter-Regeln

**Standard-Filter (bereits vorkonfiguriert):**
```
- *.tmp           Temporäre Dateien
- *.log           Log-Dateien
- .DS_Store       macOS Metadaten
- Thumbs.db       Windows Thumbnails
- .git            Git-Repositories
- node_modules    Node.js Dependencies
- __pycache__     Python Cache
```

**Eigene Filter hinzufügen:**
```
Pattern: *.bak           Backup-Dateien ignorieren
Pattern: temp/*          Temp-Ordner ignorieren
Pattern: .cache          Cache-Ordner ignorieren
```

---

### Synchronisation ausführen

**Alle aktiven Jobs:**
```bash
[7] Synchronisation ausführen
[a] Alle Jobs ausführen
```

**Einzelnen Job:**
```bash
[7] Synchronisation ausführen
[1] Dokumente
```

**Ausgabe:**
```
INFO: WebDAV Mirror Sync - Gestartet
INFO: Führe 3 Sync-Job(s) aus

INFO: Starte Sync-Job: Dokumente
INFO:   /Dokumente -> /Backup/Dokumente
INFO: Job 'Dokumente' abgeschlossen in 2.34s
INFO:   Kopiert: 5 Dateien, 1 Ordner
INFO:   Gelöscht: 2 Dateien, 0 Ordner

INFO: Starte Sync-Job: Fotos
...

INFO: Alle Synchronisationen abgeschlossen!
INFO: Jobs: 3 erfolgreich, 0 fehlgeschlagen
INFO: Dateien: 48 kopiert, 7 gelöscht
```

---

## 💻 Kommandozeilen-Verwendung

### Alle Jobs ausführen
```bash
python3 webdav_sync.py
```

### Einzelnen Job ausführen
```bash
python3 webdav_sync.py --job "Dokumente"
```

### Mit eigener Config
```bash
python3 webdav_sync.py --config meine_config.json
```

### Verbindung testen
```bash
python3 test_webdav.py
```

---

## ⏰ Automatisierung mit Cron

### Alle Jobs alle 15 Minuten
```cron
*/15 * * * * /usr/bin/python3 /pfad/zu/webdav_sync.py --config /pfad/zu/sync_config.json >> /var/log/webdav_sync.log 2>&1
```

### Verschiedene Jobs zu verschiedenen Zeiten

**Dokumente stündlich:**
```cron
0 * * * * /usr/bin/python3 /pfad/zu/webdav_sync.py --job "Dokumente" --config /pfad/zu/sync_config.json
```

**Fotos täglich um 3 Uhr:**
```cron
0 3 * * * /usr/bin/python3 /pfad/zu/webdav_sync.py --job "Fotos" --config /pfad/zu/sync_config.json
```

**Archiv wöchentlich Sonntags:**
```cron
0 2 * * 0 /usr/bin/python3 /pfad/zu/webdav_sync.py --job "Archiv" --config /pfad/zu/sync_config.json
```

---

## 📁 Config-Datei Struktur

```json
{
  "webdav": {
    "base_url": "https://cloud.example.com/remote.php/dav/files/username",
    "username": "dein-username",
    "password": "dein-passwort"
  },
  
  "sync_jobs": [
    {
      "name": "Dokumente",
      "source_path": "/Dokumente",
      "destination_path": "/Backup/Dokumente",
      "description": "Wichtige Dokumente",
      "active": true
    },
    {
      "name": "Fotos",
      "source_path": "/Fotos",
      "destination_path": "/Backup/Fotos",
      "active": true
    }
  ],
  
  "filters": {
    "exclude": ["*.tmp", ".git", "node_modules"]
  },
  
  "logging": {
    "log_file": "webdav_sync.log"
  }
}
```

---

## 🔍 Troubleshooting

### Problem: "WebDAV-Verbindung fehlgeschlagen"

**Lösung:**
1. Im Menü: `[t] Verbindung testen`
2. Prüfe Base URL (mit Browser testen)
3. Prüfe Username/Passwort
4. Bei Nextcloud: App-Passwort verwenden

### Problem: "Job nicht gefunden"

**Lösung:**
- Prüfe Job-Name (Groß-/Kleinschreibung beachten!)
- Liste Jobs: `[3] Sync-Jobs anzeigen`
- Bearbeite Job bei Bedarf: `[4] Sync-Job bearbeiten`

### Problem: "Source-Ordner existiert nicht"

**Lösung:**
- Prüfe Pfad in Nextcloud Web-Interface
- Pfad ist relativ zur WebDAV-Root
- Muss mit `/` beginnen
- Beispiel: `/Dokumente` nicht `Dokumente`

### Problem: Zu viele/wenige Dateien synchronisiert

**Lösung:**
1. Prüfe Filter: `[6] Filter-Regeln verwalten`
2. Log-Datei ansehen: `tail -100 webdav_sync.log`
3. Suche nach "Ausgeschlossen:" im Log

---

## 📊 Log-Auswertung

### Letzte Sync-Vorgänge
```bash
tail -50 webdav_sync.log
```

### Nur Fehler anzeigen
```bash
grep "ERROR\|WARNING" webdav_sync.log
```

### Heute synchronisierte Dateien zählen
```bash
grep "$(date +%Y-%m-%d)" webdav_sync.log | grep "Datei kopiert" | wc -l
```

### Nach spezifischem Job suchen
```bash
grep "Sync-Job: Dokumente" webdav_sync.log -A 10
```

---

## 🎯 Best Practices

### Ordner-Struktur

**Empfohlen:**
```
/Dokumente              → /Backup/Dokumente
/Fotos/2024             → /Backup/Fotos-2024
/Projekte/Aktiv         → /Mirror/Projekte
```

**Vermeiden:**
```
/A                      → /B  (Unklare Namen)
/test                   → /backup/test/mirror  (Zu tief verschachtelt)
```

### Job-Naming

**Gut:**
- "Dokumente-Backup"
- "Fotos-2024-Mirror"
- "Projekt-XYZ-Sync"

**Schlecht:**
- "sync1", "job2"  (Nicht aussagekräftig)
- "test"  (Zu generisch)

### Performance

- **Kleine Jobs:** Häufiger synchronisieren (alle 15 Min)
- **Große Jobs:** Seltener synchronisieren (stündlich/täglich)
- **Viele Filter:** Reduziert Sync-Zeit erheblich

### Sicherheit

1. **App-Passwörter** statt Haupt-Passwort verwenden
2. **Config-Datei** schützen: `chmod 600 sync_config.json`
3. **Log-Rotation** einrichten (siehe Haupt-README)
4. **Regelmäßig testen** ob Sync funktioniert

---

## 🆕 Migration von alter Config

Alte Config (eine Sync):
```json
{
  "sync": {
    "source_path": "/Dokumente",
    "destination_path": "/Backup"
  }
}
```

Neue Config (mehrere Syncs):
```json
{
  "sync_jobs": [
    {
      "name": "Dokumente",
      "source_path": "/Dokumente",
      "destination_path": "/Backup",
      "active": true
    }
  ]
}
```

**Automatische Migration:**
Das Script erkennt alte Configs und führt sie als "default" Job aus mit Warnung im Log.

**Manuelle Migration:**
1. Setup-Tool starten: `python3 setup_sync.py`
2. Alten Job als neuen Job hinzufügen
3. Konfiguration speichern

---

## ❓ FAQ

**Q: Kann ich einen Job temporär deaktivieren?**  
A: Ja! Im Menü: `[4] Sync-Job bearbeiten` → Status auf Inaktiv setzen

**Q: Werden inaktive Jobs in Cron ausgeführt?**  
A: Nein, nur aktive Jobs werden synchronisiert

**Q: Kann ich verschiedene Filter für verschiedene Jobs haben?**  
A: Aktuell gelten Filter für alle Jobs. Feature für job-spezifische Filter geplant.

**Q: Was passiert wenn Source und Destination vertauscht werden?**  
A: Destination wird zu exakter Kopie von Source! ⚠️ Datenverlust möglich!

**Q: Unterstützt das Script Zwei-Wege-Sync?**  
A: Nein, nur Mirror (A → B). Änderungen in B werden überschrieben!

**Q: Funktioniert das mit ownCloud?**  
A: Ja! Base URL Format: `https://cloud.de/remote.php/webdav`

**Q: Kann ich mehrere Nextcloud-Accounts synchronisieren?**  
A: Aktuell nur ein Account pro Config. Erstelle mehrere Configs für mehrere Accounts.

---

## 📞 Support

Bei Problemen:
1. **Verbindungstest:** `python3 test_webdav.py`
2. **Log prüfen:** `tail -100 webdav_sync.log`
3. **Konfiguration validieren:** Mit JSON-Validator prüfen
4. **Menü-Tool nutzen:** `python3 setup_sync.py` für interaktive Hilfe

---

## 🎓 Beispiel-Workflows

### Workflow 1: Tägliches Backup
```
Jobs:
  - Dokumente (täglich 2:00 Uhr)
  - Fotos (täglich 3:00 Uhr)
  - Konfigurationen (täglich 4:00 Uhr)

Cron:
0 2 * * * ... --job "Dokumente"
0 3 * * * ... --job "Fotos"
0 4 * * * ... --job "Konfigurationen"
```

### Workflow 2: Kontinuierliche Synchronisation
```
Jobs:
  - Aktive-Projekte (alle 15 Min)
  - Entwürfe (alle 30 Min)
  
Cron:
*/15 * * * * ... --job "Aktive-Projekte"
*/30 * * * * ... --job "Entwürfe"
```

### Workflow 3: Wochenend-Archivierung
```
Jobs:
  - Vollständiges-Archiv (Sonntag 1:00 Uhr)
  
Cron:
0 1 * * 0 ... --job "Vollständiges-Archiv"
```

---

**Viel Erfolg mit WebDAV Sync! 🚀**
