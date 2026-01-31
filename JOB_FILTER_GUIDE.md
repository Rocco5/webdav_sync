# 🎯 Job-spezifische Filter

## Übersicht

Mit job-spezifischen Filtern kannst du für jeden Sync-Job individuelle Ausschluss-Regeln definieren, zusätzlich zu den globalen Filtern.

---

## ✨ Vorteile

**Vor job-spezifischen Filtern:**
```
Globale Filter gelten für ALLE Jobs
→ Dokumente: *.tmp ausgeschlossen
→ Fotos: *.tmp ausgeschlossen (sinnlos bei Fotos)
→ Projekte: *.tmp ausgeschlossen
```

**Mit job-spezifischen Filtern:**
```
Dokumente: nur *.tmp, ~$*, *.lnk
Fotos: nur *.CR2, *.NEF (RAW-Dateien)
Projekte: node_modules, .git, build/*
```

**Ergebnis:** 🎯 Präzise Kontrolle pro Job!

---

## 🚀 Schnellstart

### Option 1: Setup-Tool (Empfohlen)

```bash
python3 setup_sync.py

# Neuen Job erstellen
[2] Neuen Sync-Job hinzufügen

# Bei "Filter hinzufügen?" → Ja
Filter #1: *.tmp
Filter #2: ~$*
Filter #3: [Enter für fertig]

# Oder existierenden Job bearbeiten
[4] Sync-Job bearbeiten
→ Job auswählen
→ "Job-spezifische Filter verwalten? [j/N]:" → j
```

### Option 2: Manuelle Config

```json
{
  "sync_jobs": [
    {
      "name": "Dokumente",
      "source_path": "/Dokumente",
      "destination_path": "/Backup/Dokumente",
      "exclude": [
        "*.tmp",
        "~$*",
        "*.lnk"
      ],
      "active": true
    }
  ]
}
```

---

## 📋 Filter-Logik

### Wie Filter kombiniert werden

```
Job-spezifische Filter + Globale Filter = Gesamte Filter
```

**Beispiel:**

**Globale Filter:**
```json
{
  "filters": {
    "exclude": [
      "*.tmp",
      ".DS_Store",
      "Thumbs.db"
    ]
  }
}
```

**Job-spezifische Filter:**
```json
{
  "name": "Fotos",
  "exclude": [
    "*.CR2",
    "*.NEF"
  ]
}
```

**Tatsächlich angewendete Filter für "Fotos":**
- *.CR2 (job-spezifisch)
- *.NEF (job-spezifisch)
- *.tmp (global)
- .DS_Store (global)
- Thumbs.db (global)

**→ Insgesamt: 5 Filter-Patterns**

---

## 🎯 Praktische Beispiele

### Beispiel 1: Dokumente-Job

**Ziel:** Office-Dateien ohne temporäre Dateien

```json
{
  "name": "Dokumente",
  "source_path": "/Dokumente",
  "destination_path": "/Backup/Dokumente",
  "exclude": [
    "*.tmp",
    "~$*",        // Excel/Word Temp-Dateien
    "*.lnk",      // Windows Shortcuts
    "*.swp",      // Editor Swap-Dateien
    "*~"          // Backup-Dateien
  ],
  "active": true
}
```

### Beispiel 2: Fotos-Job

**Ziel:** Nur fertige JPGs, keine RAW-Dateien

```json
{
  "name": "Fotos",
  "source_path": "/Fotos",
  "destination_path": "/Backup/Fotos",
  "exclude": [
    "*.CR2",       // Canon RAW
    "*.NEF",       // Nikon RAW
    "*.ARW",       // Sony RAW
    "*.DNG",       // Adobe RAW
    "*.RAF",       // Fuji RAW
    ".thumbnails", // Thumbnail-Cache
    "*.xmp"        // Metadaten
  ],
  "active": true
}
```

### Beispiel 3: Software-Projekt

**Ziel:** Quellcode ohne Build-Artefakte

```json
{
  "name": "Projekt-XYZ",
  "source_path": "/Projekte/XYZ",
  "destination_path": "/Backup/XYZ",
  "exclude": [
    "node_modules",
    "node_modules/*",
    ".git",
    ".git/*",
    "build/*",
    "dist/*",
    "*.pyc",
    "__pycache__",
    ".idea",
    ".vscode",
    "*.log",
    ".env"          // Secrets nicht sichern
  ],
  "active": true
}
```

### Beispiel 4: Video-Produktion

**Ziel:** Nur Final Cuts, keine Caches

```json
{
  "name": "Videos",
  "source_path": "/Videos",
  "destination_path": "/Backup/Videos",
  "exclude": [
    "*.fcpbundle",     // Final Cut Cache
    "*.fcp",           // Temp-Dateien
    "Render Files",    // Render-Cache
    "Proxies",         // Proxy-Videos
    "Optimized Media", // Optimierte Medien
    "*.bak"
  ],
  "active": true
}
```

### Beispiel 5: Mehrsprachige Dokumente

**Ziel:** Nur deutsche Dokumente

```json
{
  "name": "Dokumente-DE",
  "source_path": "/Dokumente",
  "destination_path": "/Backup/Dokumente-DE",
  "exclude": [
    "*_EN.*",    // Englische Versionen
    "*_FR.*",    // Französische Versionen
    "*_ES.*"     // Spanische Versionen
  ],
  "active": true
}
```

---

## 🔧 Setup-Tool Features

### Filter hinzufügen

```
[4] Sync-Job bearbeiten
→ Job wählen
→ "Job-spezifische Filter verwalten? [j/N]:" j

Filter für Job: Dokumente
──────────────────────────────────────────
Job-spezifische Filter:
  [1] *.tmp
  [2] ~$*

Globale Filter: 15 Patterns
(Werden zusätzlich angewendet)

Optionen:
  [a] Filter hinzufügen
  [d] Filter löschen
  [c] Alle Filter löschen
  [v] Vorschläge anzeigen
  [0] Zurück
```

### Filter-Vorschläge

```
[v] Vorschläge anzeigen

Filter-Vorschläge:

  Temporäre Dateien:
    *.tmp
    *.temp
    *.swp
    *~
    *.bak

  System-Dateien:
    .DS_Store
    Thumbs.db
    desktop.ini
    .Spotlight-V100

  Version Control:
    .git
    .git/*
    .svn
    .svn/*

  Build-Artefakte:
    node_modules
    __pycache__
    *.pyc
    build/*
    dist/*

  Medien:
    *.CR2
    *.NEF
    *.ARW
    .thumbnails
```

---

## 📊 Vergleich: Vorher/Nachher

### Vorher (nur globale Filter)

**Problem:**
```
sync_config.json:
  filters:
    exclude: [*.tmp, *.log, node_modules, *.CR2]

Job "Dokumente":
  ❌ Ignoriert *.CR2 (unnötig - keine Fotos hier)
  
Job "Fotos":
  ❌ Ignoriert node_modules (unnötig - keine Code-Ordner)
  
Job "Projekte":
  ❌ Ignoriert *.CR2 (unnötig - keine RAW-Dateien)
```

**→ Filter zu unspezifisch!**

### Nachher (job-spezifische Filter)

**Lösung:**
```
Globale Filter: [*.tmp, .DS_Store]  // Nur wirklich universelles

Job "Dokumente":
  exclude: [~$*, *.lnk]  // Office-spezifisch
  ✅ *.tmp (global) + ~$*, *.lnk (job)

Job "Fotos":
  exclude: [*.CR2, *.NEF]  // Foto-spezifisch
  ✅ *.tmp (global) + *.CR2, *.NEF (job)

Job "Projekte":
  exclude: [node_modules, .git, build/*]  // Code-spezifisch
  ✅ *.tmp (global) + node_modules, .git, build/* (job)
```

**→ Jeder Job hat passende Filter!**

---

## 🎓 Best Practices

### 1. Globale Filter für Universelles

**Gut:**
```json
{
  "filters": {
    "exclude": [
      "*.tmp",
      ".DS_Store",
      "Thumbs.db",
      "desktop.ini"
    ]
  }
}
```

Diese Dateien will NIEMAND synchronisieren.

### 2. Job-Filter für Spezifisches

**Dokumente:**
```json
"exclude": ["*.tmp", "~$*", "*.lnk"]
```

**Fotos:**
```json
"exclude": ["*.CR2", "*.NEF", ".thumbnails"]
```

**Code:**
```json
"exclude": ["node_modules", ".git", "build/*"]
```

### 3. Start mit wenigen, erweitere nach Bedarf

```
Tag 1: Nur *.tmp
Tag 2: Wow, viele ~$* Dateien → hinzufügen
Tag 3: .git Ordner sind riesig → hinzufügen
```

### 4. Teste mit Dry-Run

```bash
# Zeige was passieren würde
python3 webdav_sync.py --dry-run --job "Dokumente"
```

### 5. Prüfe Logs

```bash
# Zeige was ausgeschlossen wurde
grep "Ausgeschlossen" webdav_sync.log | tail -20
```

---

## 🔍 Debugging

### Werden meine Filter angewendet?

**Log prüfen:**
```bash
grep "job-spezifische Filter" webdav_sync.log
```

**Ausgabe:**
```
2025-11-05 14:30:15 - INFO - Verwende 5 job-spezifische Filter für 'Dokumente'
2025-11-05 14:30:15 - DEBUG -   Job-Filter: *.tmp
2025-11-05 14:30:15 - DEBUG -   Job-Filter: ~$*
...
```

### Welche Dateien wurden ausgeschlossen?

```bash
grep "Ausgeschlossen durch Pattern" webdav_sync.log | head -20
```

**Ausgabe:**
```
2025-11-05 14:30:16 - DEBUG - Ausgeschlossen durch Pattern '*.tmp': /Dokumente/test.tmp
2025-11-05 14:30:16 - DEBUG - Ausgeschlossen durch Pattern '~$*': /Dokumente/~$report.docx
```

### Filter wirken nicht?

**Checkliste:**
1. ✅ Pattern korrekt geschrieben? (`*.tmp` nicht `*.TMP`)
2. ✅ Wildcards richtig? (`node_modules/*` für alles darin)
3. ✅ Config gespeichert?
4. ✅ Richtiger Job gestartet?

---

## 💡 Fortgeschrittene Patterns

### Wildcards

```
*        → Beliebige Zeichen
?        → Ein Zeichen
[abc]    → Eines von a, b, c
[!abc]   → Keines von a, b, c
```

### Beispiele

```
*.tmp           → file.tmp, test.tmp
*.TMP           → file.TMP (case-sensitive!)
test??.txt      → test01.txt, test99.txt
file[0-9].pdf   → file1.pdf, file9.pdf
[!.]*.txt       → Dateien die nicht mit . starten
```

### Ordner

```
.git            → Ordner .git
.git/*          → Alles IN .git
*/cache         → cache in jedem Unterordner
build/*         → Alles in build/
```

### Office-Dateien

```
~$*             → Excel/Word Temp (~$file.xlsx)
*.lnk           → Windows Shortcuts
*.tmp           → Temporäre Dateien
```

---

## 📈 Performance-Tipps

### 1. Spezifische Patterns bevorzugen

**Langsam:**
```json
"exclude": ["*"]  // Schließt ALLES aus - prüft jede Datei
```

**Schnell:**
```json
"exclude": ["*.tmp", "*.bak"]  // Nur 2 Patterns zu prüfen
```

### 2. Ordner-Patterns nutzen

**Ohne Ordner-Pattern:**
```
Prüft JEDE Datei in node_modules/ einzeln
→ 10.000 Dateien = 10.000 Pattern-Checks
```

**Mit Ordner-Pattern:**
```json
"exclude": ["node_modules", "node_modules/*"]
→ 1 Check für Ordner, restliche Inhalte werden übersprungen
```

### 3. Häufige Patterns zuerst

```json
"exclude": [
  "*.tmp",      // Kommt oft vor → zuerst
  "*.bak",      // Kommt oft vor
  ".obscure"    // Kommt selten vor → zuletzt
]
```

---

## 🎯 Zusammenfassung

**Job-spezifische Filter ermöglichen:**

✅ Präzise Kontrolle pro Job  
✅ Keine unnötigen Filter  
✅ Bessere Performance  
✅ Einfache Wartung  
✅ Flexible Anpassung  

**Nutze sie für:**
- Dateityp-spezifische Jobs (Fotos, Videos, Dokumente)
- Projekt-spezifische Ausschlüsse (Dev, Production)
- Sprach-spezifische Inhalte
- Team-spezifische Bereiche

**Quick Reference:**

```bash
# Setup-Tool starten
python3 setup_sync.py

# Filter verwalten
[4] Job bearbeiten → Filter verwalten

# Vorschläge ansehen
[v] im Filter-Menü

# Testen
python3 webdav_sync.py --dry-run --job "JobName"
```

---

**Viel Erfolg mit präzisen Filtern! 🎯✨**
