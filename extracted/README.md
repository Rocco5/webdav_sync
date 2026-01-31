# WebDAV Mirror Sync Script

Automatische Mirror-Synchronisation zwischen zwei WebDAV-Ordnern mit serverseitigen COPY-Befehlen.

## Features

✅ **Mirror-Synchronisation**: Ordner B wird exakte Spiegelung von Ordner A
✅ **Serverseitige COPY**: Keine Downloads nötig, alles direkt auf dem Server
✅ **Filterbare Synchronisation**: Ausschluss von Dateien/Ordnern per Config
✅ **Detailliertes Logging**: Log-Datei + Konsolen-Zusammenfassung
✅ **Cron-Ready**: Optimiert für regelmäßige automatische Ausführung

## Voraussetzungen

```bash
# Python 3.7 oder höher
python3 --version

# Erforderliche Pakete installieren
pip3 install requests
```

## Installation

1. **Dateien herunterladen:**
   ```bash
   # Script ausführbar machen
   chmod +x webdav_sync.py
   ```

2. **Konfiguration anpassen:**
   ```bash
   # Config-Datei bearbeiten
   nano sync_config.json
   ```

## Konfiguration

Bearbeite `sync_config.json`:

### WebDAV-Verbindung

```json
"webdav": {
  "base_url": "https://cloud.example.com/remote.php/dav/files/username",
  "username": "dein-username",
  "password": "dein-passwort"
}
```

**Beispiele für verschiedene WebDAV-Server:**

- **Nextcloud:**
  ```
  https://ihre-cloud.de/remote.php/dav/files/username
  ```

- **ownCloud:**
  ```
  https://ihre-cloud.de/remote.php/webdav
  ```

- **Apache mod_dav:**
  ```
  https://server.de/webdav
  ```

### Sync-Pfade

```json
"sync": {
  "source_path": "/Dokumente",
  "destination_path": "/Backup/Dokumente"
}
```

**Wichtig:** Pfade sind relativ zur base_url!

### Filter

```json
"filters": {
  "exclude": [
    "*.tmp",           // Temporäre Dateien
    "*.swp",           // Vim-Swap-Dateien
    ".DS_Store",       // macOS Metadaten
    "Thumbs.db",       // Windows Thumbnails
    ".git",            // Git-Verzeichnisse
    "node_modules",    // Node.js Dependencies
    "__pycache__"      // Python Cache
  ]
}
```

**Filter-Syntax:**
- `*.tmp` - Alle Dateien mit .tmp Endung
- `.git` - Ordner/Datei exakt mit diesem Namen
- `.git/*` - Alles innerhalb von .git Ordnern
- Wildcards `*` und `?` werden unterstützt

## Verwendung

### Manueller Start

```bash
# Mit Standard-Config
python3 webdav_sync.py

# Mit eigener Config
python3 webdav_sync.py --config meine_config.json
```

### Ausgabe

**Konsole (kurze Zusammenfassung):**
```
INFO: Starte Mirror-Sync: /Source -> /Backup
INFO: Analysiere Source-Ordner...
INFO: Analysiere Destination-Ordner...
INFO: Gefunden: 145 Items in Source, 142 in Destination
INFO: Aktionen: 5 neu, 138 zu prüfen, 2 zu löschen
INFO: Synchronisation abgeschlossen!
INFO: Dauer: 3.45 Sekunden
INFO: Dateien kopiert: 5
INFO: Dateien gelöscht: 2
INFO: Verzeichnisse erstellt: 1
INFO: Verzeichnisse gelöscht: 0
```

**Log-Datei (detailliert):**
```
2025-11-05 14:30:15 - INFO - Starte Mirror-Sync: /Source -> /Backup
2025-11-05 14:30:15 - DEBUG - Ausgeschlossen: /Source/.git
2025-11-05 14:30:16 - DEBUG - Datei kopiert: dokument.pdf
2025-11-05 14:30:16 - DEBUG - Verzeichnis erstellt: /Backup/Neuer-Ordner
2025-11-05 14:30:17 - DEBUG - Datei gelöscht: alte_datei.txt
2025-11-05 14:30:18 - INFO - Synchronisation abgeschlossen!
```

## Automatische Ausführung mit Cron

### Crontab bearbeiten

```bash
crontab -e
```

### Beispiele

**Alle 15 Minuten:**
```cron
*/15 * * * * /usr/bin/python3 /pfad/zu/webdav_sync.py --config /pfad/zu/sync_config.json >> /var/log/webdav_sync_cron.log 2>&1
```

**Stündlich:**
```cron
0 * * * * /usr/bin/python3 /pfad/zu/webdav_sync.py --config /pfad/zu/sync_config.json
```

**Täglich um 2:00 Uhr nachts:**
```cron
0 2 * * * /usr/bin/python3 /pfad/zu/webdav_sync.py --config /pfad/zu/sync_config.json
```

**Werktags um 9:00, 12:00 und 17:00 Uhr:**
```cron
0 9,12,17 * * 1-5 /usr/bin/python3 /pfad/zu/webdav_sync.py --config /pfad/zu/sync_config.json
```

**Alle 30 Minuten während der Arbeitszeit (8-18 Uhr, Mo-Fr):**
```cron
*/30 8-18 * * 1-5 /usr/bin/python3 /pfad/zu/webdav_sync.py --config /pfad/zu/sync_config.json
```

### Python-Pfad herausfinden

```bash
which python3
# Ausgabe z.B.: /usr/bin/python3
```

## Systemd Service (Alternative zu Cron)

Für einen systemd-Timer erstelle `/etc/systemd/system/webdav-sync.service`:

```ini
[Unit]
Description=WebDAV Mirror Sync
After=network.target

[Service]
Type=oneshot
User=dein-username
ExecStart=/usr/bin/python3 /pfad/zu/webdav_sync.py --config /pfad/zu/sync_config.json
```

Und `/etc/systemd/system/webdav-sync.timer`:

```ini
[Unit]
Description=WebDAV Sync Timer
Requires=webdav-sync.service

[Timer]
OnCalendar=*:0/15
Persistent=true

[Install]
WantedBy=timers.target
```

Aktivieren:
```bash
sudo systemctl enable webdav-sync.timer
sudo systemctl start webdav-sync.timer
sudo systemctl status webdav-sync.timer
```

## Sicherheit

### Passwort-Schutz

**Option 1: Umgebungsvariablen**

Modifiziere das Script, um Passwort aus Umgebungsvariable zu lesen:

```bash
export WEBDAV_PASSWORD="dein-geheimes-passwort"
```

**Option 2: Separate Credentials-Datei**

```json
// credentials.json (Berechtigungen: chmod 600)
{
  "username": "user",
  "password": "pass"
}
```

**Option 3: Config-Datei Berechtigungen**

```bash
chmod 600 sync_config.json
```

Nur der Besitzer kann lesen/schreiben.

## Troubleshooting

### Problem: "Connection refused" oder Timeout

**Lösung:**
- Prüfe base_url (mit Browser testen)
- Firewall-Regeln checken
- VPN aktiv?

### Problem: "401 Unauthorized"

**Lösung:**
- Username/Passwort korrekt?
- Bei Nextcloud: App-Passwort verwenden (Einstellungen → Sicherheit)
- WebDAV-Zugriff aktiviert?

### Problem: "403 Forbidden"

**Lösung:**
- Berechtigungen auf den Ordnern prüfen
- Destination-Ordner muss schreibbar sein

### Problem: Dateien werden nicht kopiert

**Lösung:**
- Prüfe Filter-Regeln (zu streng?)
- Log-Datei auf DEBUG-Level prüfen
- Source-Pfad existiert?

### Problem: "405 Method Not Allowed" bei COPY

**Lösung:**
- Server unterstützt möglicherweise keine COPY-Methode
- Alternative: Script müsste Download/Upload implementieren
- Bei Nextcloud/ownCloud sollte COPY funktionieren

## Log-Rotation

Um Log-Dateien nicht zu groß werden zu lassen:

```bash
# /etc/logrotate.d/webdav-sync
/pfad/zu/webdav_sync.log {
    daily
    rotate 7
    compress
    missingok
    notifempty
}
```

## Monitoring

### E-Mail bei Fehlern

Wrapper-Script `webdav_sync_with_mail.sh`:

```bash
#!/bin/bash
LOG_FILE="/tmp/webdav_sync_$$.log"

/usr/bin/python3 /pfad/zu/webdav_sync.py > "$LOG_FILE" 2>&1

if [ $? -ne 0 ]; then
    mail -s "WebDAV Sync Fehler" admin@example.com < "$LOG_FILE"
fi

rm -f "$LOG_FILE"
```

In Crontab verwenden:
```cron
0 * * * * /pfad/zu/webdav_sync_with_mail.sh
```

## Performance-Tipps

1. **Filter optimieren**: Unnötige Dateien ausschließen spart Zeit
2. **Sync-Intervall anpassen**: Nicht zu häufig, wenn viele Dateien
3. **Netzwerk**: Bei langsamer Verbindung längere Intervalle wählen
4. **Server-Last**: Zu Zeiten geringer Auslastung synchronisieren

## Erweiterte Konfiguration

### Mehrere Sync-Jobs

Erstelle mehrere Config-Dateien:

```bash
# sync_dokumente.json
# sync_fotos.json
# sync_backup.json
```

Separate Cron-Jobs:
```cron
0 * * * * python3 webdav_sync.py --config sync_dokumente.json
30 * * * * python3 webdav_sync.py --config sync_fotos.json
0 2 * * * python3 webdav_sync.py --config sync_backup.json
```

## Lizenz

Dieses Script steht unter MIT-Lizenz zur freien Verwendung.

## Support

Bei Fragen oder Problemen:
- Log-Datei prüfen (DEBUG-Level)
- WebDAV-Server Dokumentation konsultieren
- Manuelle WebDAV-Tests mit curl durchführen

## Changelog

**Version 1.0** (2025-11-05)
- Initiale Version
- Mirror-Sync mit serverseitiger COPY
- Config-basierte Filter
- Detailliertes Logging
