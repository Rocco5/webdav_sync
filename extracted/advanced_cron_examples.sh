#!/bin/bash
#
# WebDAV Sync - Erweiterte Cron-Wrapper
# Beispiele für fortgeschrittene Automatisierung
#

# =============================================================================
# BEISPIEL 1: Sync mit E-Mail-Benachrichtigung bei Fehlern
# =============================================================================

sync_with_email_notification() {
    SCRIPT_DIR="/pfad/zu/webdav_sync"
    LOG_FILE="/tmp/webdav_sync_$$.log"
    EMAIL="admin@example.com"
    
    cd "$SCRIPT_DIR"
    
    # Führe Sync aus und speichere Output
    /usr/bin/python3 webdav_sync.py --config sync_config.json > "$LOG_FILE" 2>&1
    EXIT_CODE=$?
    
    # Bei Fehler: E-Mail senden
    if [ $EXIT_CODE -ne 0 ]; then
        mail -s "⚠️ WebDAV Sync Fehler" "$EMAIL" < "$LOG_FILE"
    fi
    
    # Bei Erfolg aber Warnungen: Informations-Mail
    if grep -q "WARNING" "$LOG_FILE"; then
        mail -s "⚠️ WebDAV Sync Warnungen" "$EMAIL" < "$LOG_FILE"
    fi
    
    rm -f "$LOG_FILE"
}

# =============================================================================
# BEISPIEL 2: Sync nur wenn Netzwerk verfügbar
# =============================================================================

sync_if_online() {
    SCRIPT_DIR="/pfad/zu/webdav_sync"
    NEXTCLOUD_HOST="cloud.example.com"
    
    # Prüfe ob Nextcloud erreichbar ist
    if ping -c 1 -W 5 "$NEXTCLOUD_HOST" &> /dev/null; then
        cd "$SCRIPT_DIR"
        /usr/bin/python3 webdav_sync.py --config sync_config.json
    else
        echo "$(date): Nextcloud nicht erreichbar, überspringe Sync" >> /var/log/webdav_sync_skipped.log
    fi
}

# =============================================================================
# BEISPIEL 3: Sync mit Retry bei Fehler
# =============================================================================

sync_with_retry() {
    SCRIPT_DIR="/pfad/zu/webdav_sync"
    MAX_RETRIES=3
    RETRY_DELAY=300  # 5 Minuten
    
    cd "$SCRIPT_DIR"
    
    for i in $(seq 1 $MAX_RETRIES); do
        /usr/bin/python3 webdav_sync.py --config sync_config.json
        EXIT_CODE=$?
        
        if [ $EXIT_CODE -eq 0 ]; then
            echo "$(date): Sync erfolgreich"
            exit 0
        else
            echo "$(date): Sync fehlgeschlagen (Versuch $i/$MAX_RETRIES)"
            if [ $i -lt $MAX_RETRIES ]; then
                echo "Warte $RETRY_DELAY Sekunden bis zum nächsten Versuch..."
                sleep $RETRY_DELAY
            fi
        fi
    done
    
    echo "$(date): Sync nach $MAX_RETRIES Versuchen fehlgeschlagen"
    exit 1
}

# =============================================================================
# BEISPIEL 4: Verschiedene Jobs zu verschiedenen Zeiten
# =============================================================================

sync_by_schedule() {
    SCRIPT_DIR="/pfad/zu/webdav_sync"
    HOUR=$(date +%H)
    DAY=$(date +%u)  # 1=Montag, 7=Sonntag
    
    cd "$SCRIPT_DIR"
    
    # Wichtige Dokumente: Alle 4 Stunden
    if [ $((HOUR % 4)) -eq 0 ]; then
        /usr/bin/python3 webdav_sync.py --job "Dokumente"
    fi
    
    # Fotos: Täglich um 3 Uhr
    if [ "$HOUR" -eq 3 ]; then
        /usr/bin/python3 webdav_sync.py --job "Fotos"
    fi
    
    # Archiv: Sonntags um 2 Uhr
    if [ "$DAY" -eq 7 ] && [ "$HOUR" -eq 2 ]; then
        /usr/bin/python3 webdav_sync.py --job "Archiv"
    fi
}

# =============================================================================
# BEISPIEL 5: Sync mit Lock-File (verhindert gleichzeitige Ausführung)
# =============================================================================

sync_with_lock() {
    SCRIPT_DIR="/pfad/zu/webdav_sync"
    LOCK_FILE="/tmp/webdav_sync.lock"
    
    # Prüfe ob bereits läuft
    if [ -f "$LOCK_FILE" ]; then
        PID=$(cat "$LOCK_FILE")
        if ps -p $PID > /dev/null 2>&1; then
            echo "$(date): Sync läuft bereits (PID: $PID)"
            exit 0
        else
            echo "$(date): Verwaistes Lock-File gefunden, entferne es"
            rm -f "$LOCK_FILE"
        fi
    fi
    
    # Erstelle Lock-File
    echo $$ > "$LOCK_FILE"
    
    # Führe Sync aus
    cd "$SCRIPT_DIR"
    /usr/bin/python3 webdav_sync.py --config sync_config.json
    EXIT_CODE=$?
    
    # Entferne Lock-File
    rm -f "$LOCK_FILE"
    
    exit $EXIT_CODE
}

# =============================================================================
# BEISPIEL 6: Sync mit Statistik-Sammlung
# =============================================================================

sync_with_stats() {
    SCRIPT_DIR="/pfad/zu/webdav_sync"
    STATS_FILE="/var/log/webdav_sync_stats.csv"
    
    # Erstelle CSV-Header wenn nicht vorhanden
    if [ ! -f "$STATS_FILE" ]; then
        echo "Timestamp,Duration,Files_Copied,Files_Deleted,Exit_Code" > "$STATS_FILE"
    fi
    
    cd "$SCRIPT_DIR"
    
    START_TIME=$(date +%s)
    
    # Führe Sync aus und capture Output
    OUTPUT=$(/usr/bin/python3 webdav_sync.py --config sync_config.json 2>&1)
    EXIT_CODE=$?
    
    END_TIME=$(date +%s)
    DURATION=$((END_TIME - START_TIME))
    
    # Extrahiere Statistiken aus Log
    FILES_COPIED=$(echo "$OUTPUT" | grep -oP "Dateien: \K\d+(?= kopiert)" | head -1)
    FILES_DELETED=$(echo "$OUTPUT" | grep -oP ", \K\d+(?= gelöscht)" | head -1)
    
    # Schreibe Statistik
    TIMESTAMP=$(date +"%Y-%m-%d %H:%M:%S")
    echo "$TIMESTAMP,$DURATION,${FILES_COPIED:-0},${FILES_DELETED:-0},$EXIT_CODE" >> "$STATS_FILE"
}

# =============================================================================
# BEISPIEL 7: Sync nur während bestimmter Zeiten (Arbeitszeit)
# =============================================================================

sync_during_business_hours() {
    SCRIPT_DIR="/pfad/zu/webdav_sync"
    HOUR=$(date +%H)
    DAY=$(date +%u)  # 1=Montag, 7=Sonntag
    
    # Nur Montag-Freitag (1-5)
    if [ $DAY -ge 6 ]; then
        echo "$(date): Wochenende, überspringe Sync"
        exit 0
    fi
    
    # Nur zwischen 8-18 Uhr
    if [ $HOUR -lt 8 ] || [ $HOUR -gt 18 ]; then
        echo "$(date): Außerhalb Arbeitszeit, überspringe Sync"
        exit 0
    fi
    
    cd "$SCRIPT_DIR"
    /usr/bin/python3 webdav_sync.py --config sync_config.json
}

# =============================================================================
# BEISPIEL 8: Sync mit Backup der Config vor Ausführung
# =============================================================================

sync_with_config_backup() {
    SCRIPT_DIR="/pfad/zu/webdav_sync"
    CONFIG_FILE="sync_config.json"
    BACKUP_DIR="$SCRIPT_DIR/config_backups"
    
    mkdir -p "$BACKUP_DIR"
    
    cd "$SCRIPT_DIR"
    
    # Backup der Config mit Timestamp
    TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
    cp "$CONFIG_FILE" "$BACKUP_DIR/${CONFIG_FILE}.${TIMESTAMP}"
    
    # Behalte nur letzte 10 Backups
    ls -t "$BACKUP_DIR" | tail -n +11 | xargs -I {} rm "$BACKUP_DIR/{}"
    
    # Führe Sync aus
    /usr/bin/python3 webdav_sync.py --config "$CONFIG_FILE"
}

# =============================================================================
# BEISPIEL 9: Intelligenter Sync basierend auf Systemlast
# =============================================================================

sync_when_idle() {
    SCRIPT_DIR="/pfad/zu/webdav_sync"
    MAX_LOAD=2.0
    
    # Hole System Load Average (1 Minute)
    LOAD=$(uptime | awk -F'load average:' '{ print $2 }' | cut -d, -f1 | xargs)
    
    # Vergleiche Load (bash kann keine Floats, nutze bc)
    if (( $(echo "$LOAD < $MAX_LOAD" | bc -l) )); then
        cd "$SCRIPT_DIR"
        /usr/bin/python3 webdav_sync.py --config sync_config.json
    else
        echo "$(date): System zu ausgelastet (Load: $LOAD), verschiebe Sync"
    fi
}

# =============================================================================
# BEISPIEL 10: Multi-Config Sync (mehrere Nextcloud-Accounts)
# =============================================================================

sync_multiple_accounts() {
    SCRIPT_DIR="/pfad/zu/webdav_sync"
    
    cd "$SCRIPT_DIR"
    
    # Account 1: Persönlich
    echo "=== Synchronisiere persönlichen Account ==="
    /usr/bin/python3 webdav_sync.py --config sync_config_personal.json
    
    # Account 2: Arbeit
    echo "=== Synchronisiere Arbeits-Account ==="
    /usr/bin/python3 webdav_sync.py --config sync_config_work.json
    
    # Account 3: Team
    echo "=== Synchronisiere Team-Account ==="
    /usr/bin/python3 webdav_sync.py --config sync_config_team.json
}

# =============================================================================
# CRONTAB BEISPIELE
# =============================================================================

# Alle 15 Minuten mit Lock-File
# */15 * * * * /pfad/zu/diesem/script.sh sync_with_lock

# Stündlich mit E-Mail bei Fehler
# 0 * * * * /pfad/zu/diesem/script.sh sync_with_email_notification

# Nur Online mit Retry
# */30 * * * * /pfad/zu/diesem/script.sh sync_if_online

# Mit Statistik-Sammlung
# 0 */4 * * * /pfad/zu/diesem/script.sh sync_with_stats

# Nur während Arbeitszeit
# */15 8-18 * * 1-5 /pfad/zu/diesem/script.sh sync_during_business_hours

# Mehrere Accounts täglich
# 0 2 * * * /pfad/zu/diesem/script.sh sync_multiple_accounts

# =============================================================================
# HAUPTEINSTIEG
# =============================================================================

if [ $# -eq 0 ]; then
    echo "Usage: $0 <function_name>"
    echo ""
    echo "Verfügbare Funktionen:"
    echo "  sync_with_email_notification    - Mit E-Mail bei Fehler"
    echo "  sync_if_online                   - Nur wenn Netzwerk verfügbar"
    echo "  sync_with_retry                  - Mit automatischem Retry"
    echo "  sync_by_schedule                 - Jobs nach Zeitplan"
    echo "  sync_with_lock                   - Mit Lock-File"
    echo "  sync_with_stats                  - Mit Statistik"
    echo "  sync_during_business_hours       - Nur Arbeitszeit"
    echo "  sync_with_config_backup          - Mit Config-Backup"
    echo "  sync_when_idle                   - Nur bei niedriger Last"
    echo "  sync_multiple_accounts           - Mehrere Accounts"
    exit 1
fi

# Führe gewünschte Funktion aus
"$@"
