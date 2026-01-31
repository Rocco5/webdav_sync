# WebDAV Sync - Quick Start Guide

## 5-Minuten Setup

### 1. Installation

```bash
# Abhängigkeiten installieren
pip3 install -r requirements.txt

# Scripts ausführbar machen
chmod +x *.py
```

### 2. Konfiguration

#### Option A: Interaktives Setup (Empfohlen)
```bash
python3 setup_sync.py
```

Im Menü:
1. [1] WebDAV einrichten
2. [2] Jobs hinzufügen
3. [7] E-Mail-Benachrichtigungen (optional)
4. [t] Verbindung testen

#### Option B: Manuelle Config
Bearbeite `sync_config.json`:

```json
{
  "webdav": {
    "base_url": "https://deine-cloud.de/remote.php/dav/files/username",
    "username": "dein-username",
    "password": "dein-passwort"
  },
  "sync_jobs": [
    {
      "name": "Dokumente",
      "source_path": "/Quell-Ordner",
      "destination_path": "/Ziel-Ordner",
      "active": true
    }
  ]
}
```

### 3. Verbindung testen

```bash
python3 test_webdav.py
```

Sollte ausgeben:
```
✅ Alle Tests erfolgreich!
```

### 4. Erste Synchronisation

```bash
python3 webdav_sync.py
```

### 5. Automatisierung mit Cron

```bash
crontab -e
```

Füge hinzu (alle 15 Minuten):
```cron
*/15 * * * * /usr/bin/python3 /voller/pfad/zu/webdav_sync.py --config /voller/pfad/zu/sync_config.json
```

### 6. Tagesbericht (optional)

```cron
0 20 * * * /usr/bin/python3 /voller/pfad/zu/send_daily_report.py --config /voller/pfad/zu/sync_config.json
```

---

## ✨ Neue Features

### 📧 E-Mail-Benachrichtigungen

**Sofort bei Fehlern + Täglicher Zusammenfassungsbericht**

Setup im interaktiven Tool:
```bash
python3 setup_sync.py
→ [7] E-Mail-Benachrichtigungen
→ [1] Aktivieren
→ [2] SMTP konfigurieren (z.B. Gmail)
→ [3] Empfänger hinzufügen
→ [t] Test-E-Mail senden
```

Siehe: `EMAIL_NOTIFICATIONS.md` für Details

### 🔄 Automatische Log-Rotation

Logs rotieren automatisch bei 10 MB:
- Maximale Größe: 10 MB
- Backup-Dateien: 5
- Gesamt-Platzbedarf: ~60 MB

Anpassen in Config:
```json
{
  "logging": {
    "max_bytes": 10485760,
    "backup_count": 5
  }
}
```

---

## Häufige Nextcloud-URLs

| System | Base URL Format |
|--------|----------------|
| Nextcloud | `https://cloud.example.com/remote.php/dav/files/USERNAME` |
| ownCloud | `https://cloud.example.com/remote.php/webdav` |

**Wichtig:** Bei Nextcloud den USERNAME durch deinen tatsächlichen Benutzernamen ersetzen!

## Filter anpassen

In `sync_config.json` unter `filters.exclude`:

```json
"exclude": [
  "*.tmp",        // Alle .tmp Dateien
  ".git",         // Git-Ordner
  "node_modules"  // Node.js Ordner
]
```

## Troubleshooting

**Problem:** 401 Unauthorized
- Bei Nextcloud: App-Passwort erstellen (Einstellungen → Sicherheit)

**Problem:** 403 Forbidden
- Berechtigungen auf Ziel-Ordner prüfen

**Problem:** Dateien fehlen
- Filter in Config prüfen
- Log-Datei `webdav_sync.log` ansehen

**Problem:** E-Mails kommen nicht an
- Setup-Tool: [7] → [t] Test-E-Mail
- Siehe `EMAIL_NOTIFICATIONS.md` Troubleshooting

## Was passiert beim Sync?

1. ✅ Neue Dateien in A → werden nach B kopiert
2. ✅ Geänderte Dateien in A → werden nach B aktualisiert
3. ✅ Gelöschte Dateien in A → werden aus B gelöscht
4. ✅ Gefilterte Dateien → werden ignoriert
5. 📧 Bei Fehlern → Sofortige E-Mail-Benachrichtigung
6. 📊 Abends → Tagesbericht mit allen Aktivitäten

**Ergebnis:** B ist exakte Kopie von A (Mirror)

## Logs ansehen

```bash
# Letzte 20 Zeilen
tail -20 webdav_sync.log

# Live-Ansicht
tail -f webdav_sync.log

# Nach Fehlern suchen
grep ERROR webdav_sync.log
```

## Support

Bei Problemen:
1. `test_webdav.py` ausführen
2. `webdav_sync.log` prüfen
3. `EMAIL_NOTIFICATIONS.md` für E-Mail-Probleme
4. `README_SETUP.md` für Setup-Tool Details

