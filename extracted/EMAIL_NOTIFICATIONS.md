# 📧 E-Mail-Benachrichtigungen & Log-Rotation

## Übersicht

Das WebDAV Sync System verfügt über ein intelligentes Benachrichtigungssystem:

✅ **Sofort-Benachrichtigung** bei Fehlern  
✅ **Täglicher Zusammenfassungsbericht** mit allen Aktivitäten  
✅ **Automatische Log-Rotation** (verhindert Festplatte vollaufen)  
✅ **HTML-E-Mails** mit schöner Formatierung  

---

## 🚀 Schnellstart E-Mail-Setup

### Im Setup-Tool

```bash
python3 setup_sync.py
```

**Im Menü:**
1. **[7]** E-Mail-Benachrichtigungen
2. **[1]** Aktivieren
3. **[2]** SMTP-Server konfigurieren
4. **[3]** Empfänger hinzufügen
5. **[t]** Test-E-Mail senden

**Fertig!** 🎉

---

## 📧 E-Mail-Benachrichtigungen

### Zwei Arten von Benachrichtigungen

#### 1. Sofort-Benachrichtigung bei Fehlern ⚠️

**Wann:** Sofort wenn ein Fehler auftritt  
**Enthält:**
- Job-Name
- Fehlermeldung
- Log-Auszug (letzte 50 Zeilen)
- Zeitpunkt
- Lösungsvorschläge

**Beispiel:**
```
Betreff: ⚠️ WebDAV Sync Fehler: Dokumente
Inhalt:
  Job: Dokumente
  Zeitpunkt: 05.11.2025 14:30:15
  
  Fehlermeldung:
  Connection refused - Server nicht erreichbar
  
  Log-Auszug:
  [Log-Details...]
  
  Maßnahmen:
  - Prüfen Sie die WebDAV-Verbindung
  - Testen Sie die Nextcloud-Erreichbarkeit
```

#### 2. Täglicher Zusammenfassungsbericht ✅

**Wann:** Abends um z.B. 20:00 Uhr (via Cron)  
**Nur wenn:** Dateien kopiert/gelöscht wurden ODER Fehler auftraten  
**Enthält:**
- Anzahl ausgeführter Jobs
- Erfolgreiche vs. fehlgeschlagene Jobs
- Gesamt-Statistik (Dateien kopiert/gelöscht)
- Detaillierte Job-Tabelle mit Zeitstempeln

**Beispiel:**
```
Betreff: ✅ WebDAV Sync Tagesbericht - 48 Dateien synchronisiert

Zusammenfassung:
  Jobs: 4 ausgeführt
  Erfolgreich: 4
  Fehlgeschlagen: 0
  Dateien: 48 kopiert, 3 gelöscht

Job-Details:
  Dokumente   ✅ Erfolg   15 kopiert   1 gelöscht   14:30:15
  Fotos       ✅ Erfolg   30 kopiert   2 gelöscht   15:00:22
  Projekte    ✅ Erfolg   3 kopiert    0 gelöscht   15:30:45
```

---

## ⚙️ Konfiguration

### Config-Datei (sync_config.json)

```json
{
  "email": {
    "enabled": true,
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "smtp_user": "ihre-email@gmail.com",
    "smtp_password": "ihr-app-passwort",
    "from_address": "WebDAV Sync <ihre-email@gmail.com>",
    "to_addresses": [
      "admin@example.com",
      "backup@example.com"
    ],
    "use_tls": true,
    "send_error_immediately": true,
    "send_daily_report": true,
    "daily_report_only_if_changes": true
  }
}
```

### Konfigurations-Optionen

| Option | Standard | Beschreibung |
|--------|----------|--------------|
| `enabled` | `false` | E-Mail-Benachrichtigungen aktiviert |
| `smtp_server` | - | SMTP-Server Adresse |
| `smtp_port` | `587` | SMTP-Port (587 für TLS, 465 für SSL) |
| `smtp_user` | - | SMTP-Benutzername |
| `smtp_password` | - | SMTP-Passwort |
| `from_address` | `smtp_user` | Absender-Adresse |
| `to_addresses` | `[]` | Liste von Empfänger-Adressen |
| `use_tls` | `true` | TLS-Verschlüsselung verwenden |
| `send_error_immediately` | `true` | Sofortige Fehler-Benachrichtigung |
| `send_daily_report` | `true` | Täglichen Bericht senden |
| `daily_report_only_if_changes` | `true` | Bericht nur bei Aktivität |

---

## 📮 SMTP-Provider Setup

### Gmail

**SMTP-Einstellungen:**
```
Server: smtp.gmail.com
Port: 587
TLS: Ja
```

**App-Passwort erstellen:**
1. Google-Konto → Sicherheit
2. "2-Faktor-Authentifizierung" aktivieren
3. "App-Passwörter" → "App auswählen: Mail"
4. Generiertes Passwort verwenden

**⚠️ Wichtig:** Nicht das normale Google-Passwort verwenden!

### Outlook/Hotmail

**SMTP-Einstellungen:**
```
Server: smtp-mail.outlook.com
Port: 587
TLS: Ja
User: vollständige@email.com
```

### GMX

**SMTP-Einstellungen:**
```
Server: mail.gmx.net
Port: 587
TLS: Ja
```

**Hinweis:** POP3/IMAP muss in GMX-Einstellungen aktiviert sein

### Web.de

**SMTP-Einstellungen:**
```
Server: smtp.web.de
Port: 587
TLS: Ja
```

### Eigener Mail-Server

**SMTP-Einstellungen:**
```
Server: mail.ihre-domain.de
Port: 587 oder 465
TLS/SSL: Ja
```

---

## 🔄 Log-Rotation

### Automatische Rotation

Das System verwendet Python's `RotatingFileHandler`:

**Standard-Einstellungen:**
- Maximale Dateigröße: **10 MB**
- Anzahl Backup-Dateien: **5**
- Älteste Datei wird automatisch gelöscht

**Dateien:**
```
webdav_sync.log         ← Aktuelle Log-Datei
webdav_sync.log.1       ← Backup 1 (neueste)
webdav_sync.log.2       ← Backup 2
webdav_sync.log.3       ← Backup 3
webdav_sync.log.4       ← Backup 4
webdav_sync.log.5       ← Backup 5 (älteste)
```

### Konfiguration anpassen

**In sync_config.json:**
```json
{
  "logging": {
    "log_file": "webdav_sync.log",
    "max_bytes": 10485760,     // 10 MB = 10 * 1024 * 1024
    "backup_count": 5          // 5 Backup-Dateien
  }
}
```

**Beispiele:**

20 MB, 10 Backups:
```json
"max_bytes": 20971520,
"backup_count": 10
```

50 MB, 3 Backups:
```json
"max_bytes": 52428800,
"backup_count": 3
```

### Platzbedarf berechnen

**Formel:**
```
Gesamt = max_bytes * (backup_count + 1)
```

**Beispiele:**
- 10 MB × 6 Dateien = **60 MB**
- 20 MB × 11 Dateien = **220 MB**
- 50 MB × 4 Dateien = **200 MB**

---

## ⏰ Tagesbericht-Automatisierung

### Cron-Job einrichten

**Tagesbericht um 20:00 Uhr:**
```cron
0 20 * * * /usr/bin/python3 /pfad/zu/send_daily_report.py --config /pfad/zu/sync_config.json
```

**Mehrere Tagesberichte:**
```cron
# Zwischenbericht um 12:00
0 12 * * * /usr/bin/python3 /pfad/zu/send_daily_report.py

# Haupt-Tagesbericht um 20:00
0 20 * * * /usr/bin/python3 /pfad/zu/send_daily_report.py
```

**Wöchentlicher Bericht (Sonntag 18:00):**
```cron
0 18 * * 0 /usr/bin/python3 /pfad/zu/send_daily_report.py
```

### Manuellen Bericht senden

```bash
python3 send_daily_report.py
```

Mit eigener Config:
```bash
python3 send_daily_report.py meine_config.json
```

---

## 🔍 Troubleshooting

### Problem: "SMTP Authentication failed"

**Ursachen & Lösungen:**

1. **Falsches Passwort**
   - Bei Gmail: App-Passwort verwenden
   - Passwort in Config prüfen

2. **2FA aktiviert aber kein App-Passwort**
   - App-Passwort erstellen

3. **"Less secure apps" blockiert**
   - Bei Gmail: App-Passwörter nutzen (nicht "unsichere Apps")

### Problem: "Connection refused" oder Timeout

**Lösungen:**

1. **Firewall prüfen**
   ```bash
   # Port 587 testen
   telnet smtp.gmail.com 587
   ```

2. **Server/Port prüfen**
   - SMTP-Server korrekt?
   - Port 587 (TLS) oder 465 (SSL)?

3. **TLS-Einstellung**
   - Port 587 → `use_tls: true`
   - Port 465 → `use_tls: false` (nutzt SSL)

### Problem: "No recipients"

**Lösung:**
```bash
python3 setup_sync.py
→ [7] E-Mail-Benachrichtigungen
→ [3] Empfänger hinzufügen
```

### Problem: Test-E-Mail kommt nicht an

**Checkliste:**

1. ✅ SMTP-Einstellungen korrekt?
2. ✅ Empfänger-Adresse hinzugefügt?
3. ✅ E-Mails aktiviert? (`enabled: true`)
4. ✅ Spam-Ordner prüfen
5. ✅ Provider-Einschränkungen? (Rate Limits)

### Problem: Kein Tagesbericht erhalten

**Ursachen:**

1. **Keine Aktivität heute**
   - `daily_report_only_if_changes: true` → Bericht nur bei Änderungen
   - Lösung: Auf `false` setzen

2. **Cron-Job läuft nicht**
   ```bash
   # Cron-Logs prüfen
   grep CRON /var/log/syslog
   
   # Cron-Jobs anzeigen
   crontab -l
   
   # Manuell testen
   python3 send_daily_report.py
   ```

3. **Script-Fehler**
   ```bash
   # Direkt ausführen und Output prüfen
   python3 send_daily_report.py
   ```

---

## 📊 Beispiel-Workflows

### Workflow 1: Basis-Setup

```bash
# 1. Setup-Tool starten
python3 setup_sync.py

# 2. E-Mail aktivieren [7] → [1]
# 3. SMTP konfigurieren [2]
# 4. Empfänger hinzufügen [3]
# 5. Test-E-Mail [t]
# 6. Speichern [s]

# 7. Tagesbericht-Cron einrichten
crontab -e
# Hinzufügen:
# 0 20 * * * /usr/bin/python3 /pfad/zu/send_daily_report.py
```

### Workflow 2: Gmail mit App-Passwort

```bash
# 1. Gmail App-Passwort erstellen
# https://myaccount.google.com/security

# 2. Setup-Tool
python3 setup_sync.py → [7] → [2]

# Eingaben:
# Server: smtp.gmail.com
# Port: 587
# User: ihre-email@gmail.com
# Password: [16-stelliges App-Passwort]
# TLS: Ja

# 3. Test
→ [t] Test-E-Mail senden
```

### Workflow 3: Mehrere Empfänger

```bash
python3 setup_sync.py → [7] → [3]

# Empfänger hinzufügen:
→ [a] admin@example.com
→ [a] backup@example.com
→ [a] team@example.com
```

### Workflow 4: Nur Fehler-Benachrichtigungen

```json
{
  "email": {
    "enabled": true,
    "send_error_immediately": true,
    "send_daily_report": false  // Kein Tagesbericht
  }
}
```

---

## 📧 E-Mail-Templates anpassen

Die E-Mail-Templates sind in `email_notifier.py` definiert und können angepasst werden.

### Fehler-Benachrichtigung anpassen

**Datei:** `email_notifier.py`  
**Methode:** `send_error_alert()`

### Tagesbericht anpassen

**Datei:** `email_notifier.py`  
**Methode:** `send_daily_summary()`

---

## 🎯 Best Practices

### Sicherheit

1. **App-Passwörter** statt Haupt-Passwörter
2. **Config-Datei schützen**: `chmod 600 sync_config.json`
3. **TLS immer aktiviert** lassen
4. **Empfänger-Adressen** auf Minimum beschränken

### Performance

1. **Tagesbericht** statt Einzel-E-Mails bei jedem Sync
2. **Rate Limits** beachten (Gmail: 500/Tag)
3. **SMTP-Connection-Pooling** bei sehr häufigen Syncs

### Monitoring

1. **Test-E-Mails** regelmäßig senden
2. **Log-Rotation** aktiviert lassen
3. **Festplatte** auf Logs überwachen
4. **Provider-Limits** im Auge behalten

---

## 🔗 Weiterführende Dokumentation

- **Gmail SMTP:** https://support.google.com/a/answer/176600
- **Outlook SMTP:** https://support.microsoft.com/en-us/office/pop-imap-and-smtp-settings
- **Python logging:** https://docs.python.org/3/library/logging.handlers.html

---

**E-Mail-System ist einsatzbereit! 📧✅**
