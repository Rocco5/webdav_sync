# 🎉 NEU: E-Mail-Benachrichtigungen & Log-Rotation

## Übersicht der neuen Features

Dein WebDAV Sync System hat jetzt professionelle Benachrichtigungen und automatische Log-Verwaltung!

---

## ✨ Was ist neu?

### 📧 1. E-Mail-Benachrichtigungen

#### Sofort-Alarm bei Fehlern ⚠️
- **Wann:** Sofort wenn etwas schief geht
- **Was:** Fehlermeldung + Log-Auszug + Lösungsvorschläge
- **Beispiel:** "WebDAV Sync Fehler: Dokumente - Connection refused"

#### Täglicher Zusammenfassungsbericht 📊
- **Wann:** Abends (z.B. 20:00 Uhr)
- **Was:** Komplette Tagesstatistik
- **Inhalt:**
  - Anzahl ausgeführter Jobs
  - Erfolgreich vs. fehlgeschlagen
  - Dateien kopiert/gelöscht
  - Detaillierte Job-Tabelle
- **Smart:** Nur wenn Aktivität vorhanden (konfigurierbar)

### 🔄 2. Automatische Log-Rotation

- **Keine vollen Festplatten mehr!**
- Logs rotieren automatisch bei 10 MB
- 5 Backup-Dateien werden behalten
- Älteste Logs werden automatisch gelöscht
- **Gesamt-Platzbedarf:** ~60 MB (konfigurierbar)

### 🎨 3. HTML-E-Mails

- Schöne Formatierung mit Farben
- Übersichtliche Tabellen
- Status-Icons (✅ ❌ ⚠️)
- Mobile-optimiert

---

## 🚀 Schnellstart

### E-Mails einrichten (3 Minuten)

```bash
# 1. Setup-Tool starten
python3 setup_sync.py

# 2. Im Menü
[7] E-Mail-Benachrichtigungen
[1] Aktivieren
[2] SMTP-Server konfigurieren

# Eingaben für Gmail:
Server: smtp.gmail.com
Port: 587
User: ihre-email@gmail.com
Password: [Gmail App-Passwort]
TLS: Ja

# 3. Empfänger hinzufügen
[3] admin@example.com hinzufügen

# 4. Testen
[t] Test-E-Mail senden

# 5. Speichern
[s] Konfiguration speichern
```

### Tagesbericht automatisieren

```bash
crontab -e

# Bericht um 20:00 Uhr
0 20 * * * /usr/bin/python3 /pfad/zu/send_daily_report.py
```

**Fertig!** 🎉

---

## 📋 Neue Dateien im Paket

| Datei | Beschreibung |
|-------|--------------|
| `email_notifier.py` | E-Mail-Benachrichtigungsmodul |
| `send_daily_report.py` | Tagesbericht-Script |
| `EMAIL_NOTIFICATIONS.md` | Vollständige E-Mail-Dokumentation |

---

## ⚙️ Konfiguration

### Minimale E-Mail-Config

```json
{
  "email": {
    "enabled": true,
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "smtp_user": "ihre-email@gmail.com",
    "smtp_password": "ihr-app-passwort",
    "to_addresses": ["empfaenger@example.com"]
  }
}
```

### Log-Rotation Config

```json
{
  "logging": {
    "log_file": "webdav_sync.log",
    "max_bytes": 10485760,   // 10 MB
    "backup_count": 5        // 5 Backup-Dateien
  }
}
```

---

## 🎯 Typische Anwendungsfälle

### Fall 1: "Ich will sofort wissen wenn was schief geht"

**Lösung:** Fehler-Benachrichtigung aktivieren

```json
{
  "email": {
    "enabled": true,
    "send_error_immediately": true,
    "send_daily_report": false
  }
}
```

→ Du bekommst NUR bei Fehlern eine E-Mail

### Fall 2: "Ich will abends einen Überblick über den Tag"

**Lösung:** Tagesbericht aktivieren

```json
{
  "email": {
    "enabled": true,
    "send_error_immediately": false,
    "send_daily_report": true,
    "daily_report_only_if_changes": true
  }
}
```

→ Du bekommst abends einen Bericht (nur wenn es Aktivität gab)

### Fall 3: "Ich will beides!"

**Lösung:** Alles aktivieren (Standard)

```json
{
  "email": {
    "enabled": true,
    "send_error_immediately": true,
    "send_daily_report": true,
    "daily_report_only_if_changes": true
  }
}
```

→ Fehler sofort + Tagesbericht abends

---

## 📧 SMTP-Provider Schnell-Setup

### Gmail (Empfohlen)

```
Server: smtp.gmail.com
Port: 587
App-Passwort erstellen:
→ Google-Konto → Sicherheit
→ 2FA aktivieren
→ App-Passwörter → Mail auswählen
```

### Outlook

```
Server: smtp-mail.outlook.com
Port: 587
User: vollständige@email.com
```

### GMX/Web.de

```
GMX: mail.gmx.net:587
Web.de: smtp.web.de:587
POP3/IMAP in Settings aktivieren
```

---

## 🔍 Beispiel E-Mails

### Fehler-Benachrichtigung

```
Von: WebDAV Sync <ihre-email@gmail.com>
An: admin@example.com
Betreff: ⚠️ WebDAV Sync Fehler: Dokumente

Zeitpunkt: 05.11.2025 14:30:15
Job: Dokumente

Fehlermeldung:
Connection refused - Server nicht erreichbar

Log-Auszug:
2025-11-05 14:30:10 - INFO - Starte Sync-Job: Dokumente
2025-11-05 14:30:15 - ERROR - Connection refused
2025-11-05 14:30:15 - ERROR - Fehler bei Job 'Dokumente'

Maßnahmen:
✓ Prüfen Sie die WebDAV-Verbindung
✓ Testen Sie: python3 test_webdav.py
✓ Überprüfen Sie die Nextcloud-Erreichbarkeit
```

### Tagesbericht

```
Von: WebDAV Sync <ihre-email@gmail.com>
An: admin@example.com
Betreff: ✅ WebDAV Sync Tagesbericht - 48 Dateien synchronisiert

WebDAV Sync Tagesbericht
05.11.2025

Zusammenfassung:
├─ Gesamt Jobs: 4
├─ Erfolgreich: 4
├─ Fehlgeschlagen: 0
├─ Dateien kopiert: 48
└─ Dateien gelöscht: 3

Job-Details:
┌─────────────┬─────────┬──────────┬──────────┬──────────┐
│ Job         │ Status  │ Kopiert  │ Gelöscht │ Zeit     │
├─────────────┼─────────┼──────────┼──────────┼──────────┤
│ Dokumente   │ ✅ OK   │ 15       │ 1        │ 14:30:15 │
│ Fotos       │ ✅ OK   │ 30       │ 2        │ 15:00:22 │
│ Projekte    │ ✅ OK   │ 3        │ 0        │ 15:30:45 │
│ Archiv      │ ✅ OK   │ 0        │ 0        │ 16:00:10 │
└─────────────┴─────────┴──────────┴──────────┴──────────┘
```

---

## 🛠️ Erweiterte Optionen

### Mehrere Empfänger

```json
{
  "to_addresses": [
    "admin@example.com",
    "backup@example.com",
    "team@example.com"
  ]
}
```

### Log-Rotation anpassen

**20 MB Logs, 10 Backups:**
```json
{
  "logging": {
    "max_bytes": 20971520,
    "backup_count": 10
  }
}
```

**Platzbedarf:** 20 MB × 11 = 220 MB

### Verschiedene Tagesberichte

```cron
# Zwischenbericht Mittags
0 12 * * * python3 send_daily_report.py

# Hauptbericht Abends
0 20 * * * python3 send_daily_report.py
```

---

## 🔧 Troubleshooting

### E-Mail kommt nicht an

```bash
# 1. Test-E-Mail senden
python3 setup_sync.py → [7] → [t]

# 2. Logs prüfen
tail -50 webdav_sync.log | grep -i mail

# 3. SMTP testen
telnet smtp.gmail.com 587
```

### Gmail "Less secure app" Fehler

**Lösung:** App-Passwort verwenden (nicht Haupt-Passwort!)

### "No recipients" Fehler

**Lösung:** Empfänger hinzufügen
```bash
python3 setup_sync.py → [7] → [3]
```

### Tagesbericht wird nicht gesendet

**Prüfen:**
1. Cron-Job läuft? `crontab -l`
2. Aktivität vorhanden? (wenn `only_if_changes: true`)
3. Manuell testen: `python3 send_daily_report.py`

---

## 📊 Monitoring-Empfehlungen

### Tägliche Prüfung
- Tagesbericht lesen (automatisch)
- Auf Fehler-Mails achten

### Wöchentliche Prüfung
- Log-Dateien Größe checken
- Test-E-Mail senden
- Sync-Statistiken prüfen

### Monatliche Prüfung
- SMTP-Zugangsdaten noch gültig?
- E-Mail-Provider Limits erreicht?
- Log-Rotation funktioniert?

---

## 🎓 Komplettes Setup-Beispiel

```bash
# 1. Grundsetup
python3 setup_sync.py

# WebDAV einrichten
[1] URL: https://cloud.example.com/remote.php/dav/files/marco
    User: marco
    Pass: ********

# Jobs hinzufügen
[2] Dokumente: /Dokumente → /Backup/Dokumente
[2] Fotos: /Fotos → /Backup/Fotos

# E-Mail einrichten
[7] → [1] Aktivieren
[7] → [2] SMTP: smtp.gmail.com:587
[7] → [3] Empfänger: admin@example.com
[7] → [t] Test-Mail senden ✅

# Speichern
[s]

# 2. Cron einrichten
crontab -e

# Sync alle 15 Minuten
*/15 * * * * /usr/bin/python3 /home/marco/webdav_sync.py

# Tagesbericht um 20:00
0 20 * * * /usr/bin/python3 /home/marco/send_daily_report.py

# 3. Testen
python3 webdav_sync.py

# 4. Fertig! 🎉
```

---

## 📚 Dokumentation

| Thema | Datei |
|-------|-------|
| **E-Mail Details** | `EMAIL_NOTIFICATIONS.md` |
| **Setup-Tool** | `README_SETUP.md` |
| **Schnelleinstieg** | `TUTORIAL.md` |
| **Technisches** | `README.md` |
| **Übersicht** | `OVERVIEW.md` |

---

## 🎯 Zusammenfassung

**Das neue System bietet:**

✅ Sofortige Fehler-Benachrichtigungen  
✅ Tägliche Zusammenfassungsberichte  
✅ Automatische Log-Rotation  
✅ Professionelle HTML-E-Mails  
✅ Einfache Konfiguration über Setup-Tool  
✅ Gmail/Outlook/GMX Support  
✅ Mehrere Empfänger möglich  
✅ Smart-Reporting (nur bei Aktivität)  

**Alles läuft automatisch im Hintergrund!**

---

## 🚀 Nächste Schritte

1. ✅ E-Mails einrichten → `python3 setup_sync.py`
2. ✅ Test-E-Mail senden → `[t]` im E-Mail-Menü
3. ✅ Tagesbericht-Cron einrichten → `crontab -e`
4. ✅ Entspannen und Benachrichtigungen empfangen 😎

---

**Viel Erfolg mit den neuen Features! 📧✨**

Bei Fragen: `EMAIL_NOTIFICATIONS.md` enthält alle Details!
