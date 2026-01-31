# 🚀 WebDAV Sync - Komplettpaket für Nextcloud

## 📦 Paketinhalt

Dieses Paket enthält ein vollständiges WebDAV-Synchronisationssystem mit interaktivem Setup-Tool, optimiert für Nextcloud.

### Kern-Dateien

| Datei | Beschreibung |
|-------|--------------|
| `setup_sync.py` | **⭐ Interaktives Setup-Tool** - Menügeführte Konfiguration |
| `webdav_sync.py` | Haupt-Sync-Script - Unterstützt mehrere Jobs |
| `test_webdav.py` | Verbindungstest-Tool |
| `sync_config.json` | Standard-Konfigurationsdatei |
| `sync_config_example.json` | Beispiel-Config mit mehreren Jobs |
| `requirements.txt` | Python-Dependencies |

### Dokumentation

| Datei | Zielgruppe | Inhalt |
|-------|------------|--------|
| `TUTORIAL.md` | **Anfänger** | 5-Minuten Schritt-für-Schritt Anleitung |
| `README_SETUP.md` | **Setup-Tool User** | Vollständige Setup-Tool Dokumentation |
| `QUICKSTART.md` | **Quick Start** | Schnelleinstieg ohne Setup-Tool |
| `README.md` | **Technisch** | Vollständige technische Dokumentation |

### Erweiterte Tools

| Datei | Beschreibung |
|-------|--------------|
| `advanced_cron_examples.sh` | 10 Beispiele für fortgeschrittene Cron-Integration |

---

## ✨ Haupt-Features

### 🎯 Multi-Job Synchronisation
- Beliebig viele Ordnerpaare konfigurierbar
- Individuelle Jobs aktivieren/deaktivieren
- Alle Jobs auf einmal oder einzeln ausführen
- Verschiedene Zeitpläne pro Job möglich

### 🖥️ Interaktives Setup-Tool
- Komplett menügeführt (keine JSON-Bearbeitung nötig)
- WebDAV-Verbindung einrichten
- Jobs hinzufügen, bearbeiten, löschen
- Filter verwalten
- Direkter Verbindungstest
- Sync direkt aus dem Menü starten

### 🔄 Mirror-Synchronisation
- Source → Destination (Einweg)
- Serverseitige COPY-Befehle (schnell!)
- Automatische Löschung nicht mehr vorhandener Dateien
- Größenbasierter Vergleich für Updates

### 🔍 Intelligente Filter
- Konfigurierbarer Ausschluss von Dateien/Ordnern
- Wildcard-Unterstützung (*.tmp, .git/*)
- Standard-Filter vorkonfiguriert

### 📊 Detailliertes Logging
- Separate Log-Datei (DEBUG-Level)
- Konsolen-Zusammenfassung (INFO-Level)
- Job-spezifische Statistiken
- Gesamt-Übersicht

### ⚙️ Flexibel & Erweiterbar
- Kommandozeilen-Interface
- Cron-optimiert
- Mehrere Config-Dateien möglich
- Lock-File Support (via Wrapper-Scripts)
- E-Mail-Benachrichtigungen (via Wrapper-Scripts)

---

## 🚀 Schnellstart in 3 Schritten

### 1. Entpacken & Dependencies
```bash
unzip webdav_sync_complete.zip
cd webdav_sync/
pip3 install -r requirements.txt
chmod +x *.py *.sh
```

### 2. Setup-Tool starten
```bash
python3 setup_sync.py
```

### 3. Im Menü:
1. **[1]** WebDAV einrichten (Nextcloud URL + Credentials)
2. **[2]** Sync-Jobs hinzufügen
3. **[t]** Verbindung testen
4. **[7]** Synchronisation starten

**Fertig!** 🎉

---

## 📚 Dokumentations-Empfehlung

### Für Einsteiger
1. Start: **TUTORIAL.md** (5-Minuten Einstieg)
2. Dann: **README_SETUP.md** (Setup-Tool Details)
3. Bei Bedarf: **QUICKSTART.md** (manuelle Config)

### Für Fortgeschrittene
1. **README.md** (Technische Details)
2. **advanced_cron_examples.sh** (Automatisierung)
3. Setup-Tool als Backup-Methode

---

## 🎯 Typische Anwendungsfälle

### Szenario 1: Persönliches Backup
**Jobs:**
- Dokumente → Backup/Dokumente
- Fotos → Backup/Fotos
- Desktop → Backup/Desktop

**Zeitplan:** Alle 15 Minuten

### Szenario 2: Team-Synchronisation
**Jobs:**
- Projekt-A → Mirror/Projekt-A (häufig)
- Projekt-B → Mirror/Projekt-B (häufig)
- Archiv → Backup/Archiv (selten, inaktiv)

**Zeitplan:** 
- Projekte: alle 15 Min
- Archiv: manuell bei Bedarf

### Szenario 3: Mehrere Nextcloud-Accounts
**Configs:**
- sync_config_personal.json
- sync_config_work.json
- sync_config_team.json

**Setup:** Separate Setup-Tool Instanzen pro Account

---

## 🔧 Setup-Tool Features im Detail

### WebDAV-Verbindung
- ✅ Nextcloud Base URL Hilfe
- ✅ App-Passwort Hinweis
- ✅ Passwort-Eingabe maskiert
- ✅ Bestehende Config aktualisieren
- ✅ Direkter Verbindungstest

### Job-Management
- ✅ Jobs mit Namen, Beschreibung, Status
- ✅ Jobs aktivieren/deaktivieren
- ✅ Pfade mit Validierung
- ✅ Übersichtliche Liste
- ✅ Bearbeiten ohne Neuanlage
- ✅ Sichere Löschung mit Bestätigung

### Filter-Verwaltung
- ✅ Standard-Filter vorkonfiguriert
- ✅ Eigene Filter hinzufügen
- ✅ Filter löschen
- ✅ Auf Standard zurücksetzen
- ✅ Wildcards unterstützt

### Synchronisation
- ✅ Alle Jobs auf einmal
- ✅ Einzelne Jobs auswählbar
- ✅ Direkter Start aus Menü
- ✅ Echtzeit-Ausgabe
- ✅ Fehlerbehandlung

### Benutzerfreundlichkeit
- ✅ Farbige Ausgabe (Status-Icons)
- ✅ Klare Menüstruktur
- ✅ Eingabe-Validierung
- ✅ Hilfreiche Prompts
- ✅ Bestätigungen bei kritischen Aktionen
- ✅ Auto-Save beim Beenden

---

## 📊 Kommandozeilen-Optionen

### setup_sync.py
```bash
python3 setup_sync.py [--config CONFIG_FILE]
```

### webdav_sync.py
```bash
python3 webdav_sync.py [--config CONFIG_FILE] [--job JOB_NAME]
```

**Beispiele:**
```bash
# Alle Jobs mit Standard-Config
python3 webdav_sync.py

# Alle Jobs mit eigener Config
python3 webdav_sync.py --config meine_config.json

# Nur Job "Dokumente"
python3 webdav_sync.py --job "Dokumente"

# Spezifischer Job mit eigener Config
python3 webdav_sync.py --config work.json --job "Projekt-A"
```

### test_webdav.py
```bash
python3 test_webdav.py [CONFIG_FILE]
```

---

## 🔐 Sicherheits-Best-Practices

### 1. App-Passwörter verwenden
In Nextcloud: Einstellungen → Sicherheit → App-Passwörter

### 2. Config-Datei schützen
```bash
chmod 600 sync_config.json
```

### 3. Passwort aus Umgebungsvariable (optional)
```bash
export WEBDAV_PASSWORD="geheimes-passwort"
# Script anpassen um aus ENV zu lesen
```

### 4. Log-Rotation einrichten
```bash
# /etc/logrotate.d/webdav-sync
/pfad/zu/webdav_sync.log {
    daily
    rotate 7
    compress
    missingok
}
```

---

## 🆘 Support & Troubleshooting

### Verbindungsprobleme
```bash
# 1. Verbindung testen
python3 test_webdav.py

# 2. Setup-Tool nutzen
python3 setup_sync.py
→ [t] Verbindung testen

# 3. Credentials prüfen
# Im Setup-Tool: [1] WebDAV-Verbindung
```

### Sync-Probleme
```bash
# 1. Log prüfen
tail -100 webdav_sync.log
grep ERROR webdav_sync.log

# 2. Einzelnen Job testen
python3 webdav_sync.py --job "Dokument"

# 3. Filter prüfen
python3 setup_sync.py
→ [6] Filter-Regeln
```

### Config-Probleme
```bash
# 1. JSON validieren
python3 -m json.tool sync_config.json

# 2. Mit Setup-Tool neu erstellen
python3 setup_sync.py

# 3. Example-Config verwenden
cp sync_config_example.json sync_config.json
```

---

## 📈 Erweiterte Automatisierung

Siehe `advanced_cron_examples.sh` für:

1. **E-Mail-Benachrichtigungen** bei Fehlern
2. **Network-Check** vor Sync
3. **Retry-Logik** bei Fehlschlägen
4. **Zeitbasierte** Job-Ausführung
5. **Lock-Files** gegen Doppelausführung
6. **Statistik-Sammlung** über Zeit
7. **Lastabhängige** Ausführung
8. **Config-Backups** vor jedem Sync
9. **Multi-Account** Support
10. **Business-Hours** Filter

---

## 🎓 Weiterführende Themen

### Monitoring
- Prometheus-Integration möglich (Output parsen)
- Grafana-Dashboards für Statistiken
- Health-Checks mit systemd

### Integration
- Nextcloud-Webhooks triggern Sync
- Backup vor Sync via Wrapper-Script
- Slack/Discord Notifications

### Skalierung
- Mehrere Server synchronisieren
- Load-Balancing über mehrere Configs
- Zentrale Log-Aggregation

---

## 📝 Changelog & Roadmap

### Version 2.0 (Aktuell)
- ✅ Interaktives Setup-Tool
- ✅ Multi-Job Support
- ✅ Verbessertes Logging
- ✅ Erweiterte Dokumentation

### Geplant (Future)
- [ ] Dry-Run Modus
- [ ] Progress-Bars bei langen Syncs
- [ ] Job-spezifische Filter
- [ ] Bidirektionale Sync (optional)
- [ ] Web-Interface (optional)

---

## 📜 Lizenz

MIT License - Freie Verwendung für private und kommerzielle Zwecke

---

## 🙏 Credits

Entwickelt für einfache und zuverlässige Nextcloud-Synchronisation mit Fokus auf Benutzerfreundlichkeit.

**Feedback & Contributions willkommen!**

---

## 🎯 Quick Links

| Ich möchte... | Lesen Sie... |
|---------------|--------------|
| Sofort loslegen | **TUTORIAL.md** |
| Setup-Tool verstehen | **README_SETUP.md** |
| Manuell konfigurieren | **QUICKSTART.md** |
| Technische Details | **README.md** |
| Erweiterte Automatisierung | **advanced_cron_examples.sh** |
| Probleme lösen | Troubleshooting-Sektion in diesem Dokument |

---

**Viel Erfolg mit WebDAV Sync!** 🚀

Bei Fragen:
1. Dokumentation konsultieren
2. Setup-Tool für interaktive Hilfe nutzen
3. Log-Dateien prüfen
4. Verbindungstest ausführen
