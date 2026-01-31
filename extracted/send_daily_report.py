#!/usr/bin/env python3
"""
WebDAV Sync - Tagesbericht versenden
Sendet eine Zusammenfassung aller Sync-Aktivitäten des Tages
"""

import sys
import json
import logging
from email_notifier import EmailNotifier, SyncReportCollector


def send_daily_report(config_file: str = 'sync_config.json'):
    """Sende täglichen Zusammenfassungsbericht"""
    
    # Lade Konfiguration
    try:
        with open(config_file, 'r', encoding='utf-8') as f:
            config = json.load(f)
    except FileNotFoundError:
        print(f"❌ Config-Datei nicht gefunden: {config_file}")
        return False
    except json.JSONDecodeError as e:
        print(f"❌ Ungültige JSON-Config: {e}")
        return False
    
    # Initialisiere E-Mail-Notifier
    email_notifier = EmailNotifier(config)
    
    if not email_notifier.enabled:
        print("ℹ️  E-Mail-Benachrichtigungen sind deaktiviert")
        return True
    
    # Prüfe ob täglicher Bericht aktiviert ist
    email_config = config.get('email', {})
    if not email_config.get('send_daily_report', True):
        print("ℹ️  Täglicher Bericht ist deaktiviert")
        return True
    
    # Sammle Tagesberichte
    collector = SyncReportCollector()
    summary = collector.get_daily_summary()
    
    # Prüfe ob es Aktivität gab
    if summary['total_jobs'] == 0:
        print("ℹ️  Keine Sync-Aktivitäten heute - kein Bericht gesendet")
        return True
    
    # Prüfe ob Bericht nur bei Aktivität gesendet werden soll
    only_if_changes = email_config.get('daily_report_only_if_changes', True)
    if only_if_changes:
        if summary['total_files_copied'] == 0 and summary['total_files_deleted'] == 0 and summary['failed_jobs'] == 0:
            print("ℹ️  Keine Änderungen heute - kein Bericht gesendet")
            return True
    
    # Sende Bericht
    print(f"📧 Sende Tagesbericht...")
    print(f"   Jobs: {summary['total_jobs']}")
    print(f"   Erfolgreich: {summary['successful_jobs']}")
    print(f"   Fehlgeschlagen: {summary['failed_jobs']}")
    print(f"   Dateien kopiert: {summary['total_files_copied']}")
    print(f"   Dateien gelöscht: {summary['total_files_deleted']}")
    
    success = email_notifier.send_daily_summary(summary)
    
    if success:
        print("✅ Tagesbericht erfolgreich gesendet")
        # Lösche Berichte nach erfolgreichem Versand
        collector.clear_reports()
    else:
        print("❌ Fehler beim Senden des Tagesberichts")
    
    return success


def main():
    """Haupteinstieg"""
    config_file = sys.argv[1] if len(sys.argv) > 1 else 'sync_config.json'
    
    success = send_daily_report(config_file)
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
