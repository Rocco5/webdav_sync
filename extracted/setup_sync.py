#!/usr/bin/env python3
"""
WebDAV Sync - Interaktives Setup Tool
Verwaltung mehrerer Sync-Jobs über Text-Menü
"""

import os
import sys
import json
from typing import Dict, List, Optional
import getpass


class Colors:
    """ANSI Farben für Terminal"""
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'


class SyncSetup:
    """Interaktives Setup für WebDAV Sync"""
    
    def __init__(self, config_file: str = 'sync_config.json'):
        self.config_file = config_file
        self.config = self.load_config()
    
    def load_config(self) -> Dict:
        """Lade existierende Config oder erstelle neue"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except json.JSONDecodeError:
                print(f"{Colors.WARNING}⚠️  Config-Datei konnte nicht geladen werden. Erstelle neue...{Colors.ENDC}")
        
        # Standard-Config
        return {
            "webdav": {
                "base_url": "",
                "username": "",
                "password": ""
            },
            "sync_jobs": [],
            "filters": {
                "exclude": [
                    "*.tmp",
                    "*.temp",
                    "*.swp",
                    "*~",
                    ".DS_Store",
                    "Thumbs.db",
                    ".git",
                    ".git/*",
                    ".svn",
                    "node_modules",
                    "__pycache__",
                    "*.pyc"
                ]
            },
            "logging": {
                "log_file": "webdav_sync.log"
            }
        }
    
    def save_config(self) -> bool:
        """Speichere Config"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
            print(f"{Colors.OKGREEN}✅ Konfiguration gespeichert!{Colors.ENDC}")
            return True
        except Exception as e:
            print(f"{Colors.FAIL}❌ Fehler beim Speichern: {e}{Colors.ENDC}")
            return False
    
    def clear_screen(self):
        """Bildschirm löschen"""
        os.system('clear' if os.name != 'nt' else 'cls')
    
    def print_header(self, title: str):
        """Drucke Header"""
        self.clear_screen()
        print(f"{Colors.HEADER}{Colors.BOLD}")
        print("=" * 70)
        print(f"  WebDAV Sync - {title}")
        print("=" * 70)
        print(f"{Colors.ENDC}")
    
    def input_with_default(self, prompt: str, default: str = "") -> str:
        """Input mit Default-Wert"""
        if default:
            result = input(f"{prompt} [{default}]: ").strip()
            return result if result else default
        return input(f"{prompt}: ").strip()
    
    def setup_webdav_connection(self):
        """Richte WebDAV-Verbindung ein"""
        self.print_header("WebDAV Verbindung einrichten")
        
        print("Nextcloud WebDAV-Verbindung konfigurieren\n")
        
        # Base URL
        print(f"{Colors.OKCYAN}Base URL:{Colors.ENDC}")
        print("Format: https://ihre-cloud.de/remote.php/dav/files/USERNAME")
        print("(Ersetzen Sie USERNAME durch Ihren Nextcloud-Benutzernamen)\n")
        
        current_url = self.config['webdav'].get('base_url', '')
        base_url = self.input_with_default("Base URL", current_url)
        
        # Username
        print(f"\n{Colors.OKCYAN}Benutzername:{Colors.ENDC}")
        current_user = self.config['webdav'].get('username', '')
        username = self.input_with_default("Nextcloud Username", current_user)
        
        # Password
        print(f"\n{Colors.OKCYAN}Passwort:{Colors.ENDC}")
        print("Hinweis: Bei Nextcloud empfiehlt sich ein App-Passwort")
        print("(Einstellungen → Sicherheit → App-Passwörter)\n")
        
        current_pass = self.config['webdav'].get('password', '')
        if current_pass:
            change = input(f"Passwort ändern? (aktuell: {'*' * 8}) [j/N]: ").lower()
            if change in ['j', 'ja', 'y', 'yes']:
                password = getpass.getpass("Neues Passwort: ")
            else:
                password = current_pass
        else:
            password = getpass.getpass("Passwort: ")
        
        # Speichern
        self.config['webdav']['base_url'] = base_url
        self.config['webdav']['username'] = username
        self.config['webdav']['password'] = password
        
        print(f"\n{Colors.OKGREEN}✅ WebDAV-Verbindung konfiguriert!{Colors.ENDC}")
        
        # Verbindung testen?
        test = input("\nVerbindung jetzt testen? [J/n]: ").lower()
        if test not in ['n', 'no', 'nein']:
            self.save_config()
            self.test_connection()
        
        input("\nWeiter mit Enter...")
    
    def test_connection(self):
        """Teste WebDAV-Verbindung"""
        import subprocess
        
        print(f"\n{Colors.OKCYAN}Teste Verbindung...{Colors.ENDC}\n")
        
        result = subprocess.run(
            ['python3', 'test_webdav.py', self.config_file],
            capture_output=False
        )
        
        if result.returncode == 0:
            print(f"\n{Colors.OKGREEN}✅ Verbindungstest erfolgreich!{Colors.ENDC}")
        else:
            print(f"\n{Colors.FAIL}❌ Verbindungstest fehlgeschlagen!{Colors.ENDC}")
    
    def add_sync_job(self):
        """Füge neuen Sync-Job hinzu"""
        self.print_header("Neuen Sync-Job hinzufügen")
        
        print("Neues Ordnerpärchen konfigurieren\n")
        
        # Job Name
        print(f"{Colors.OKCYAN}Job Name:{Colors.ENDC}")
        print("Ein eindeutiger Name für diesen Sync-Job")
        print("Beispiel: 'Dokumente', 'Fotos', 'Projekte'\n")
        name = input("Job Name: ").strip()
        
        if not name:
            print(f"{Colors.FAIL}❌ Job Name darf nicht leer sein!{Colors.ENDC}")
            input("\nWeiter mit Enter...")
            return
        
        # Prüfe ob Name bereits existiert
        for job in self.config['sync_jobs']:
            if job['name'] == name:
                print(f"{Colors.FAIL}❌ Ein Job mit diesem Namen existiert bereits!{Colors.ENDC}")
                input("\nWeiter mit Enter...")
                return
        
        # Source Path
        print(f"\n{Colors.OKCYAN}Quell-Ordner (Source):{Colors.ENDC}")
        print("Pfad relativ zur WebDAV-Root")
        print("Beispiel: '/Dokumente' oder '/Fotos/Urlaub'\n")
        source_path = input("Source Path: ").strip()
        
        if not source_path.startswith('/'):
            source_path = '/' + source_path
        
        # Destination Path
        print(f"\n{Colors.OKCYAN}Ziel-Ordner (Destination):{Colors.ENDC}")
        print("Pfad relativ zur WebDAV-Root")
        print("Beispiel: '/Backup/Dokumente' oder '/Mirror/Fotos'\n")
        dest_path = input("Destination Path: ").strip()
        
        if not dest_path.startswith('/'):
            dest_path = '/' + dest_path
        
        # Beschreibung (optional)
        print(f"\n{Colors.OKCYAN}Beschreibung (optional):{Colors.ENDC}")
        description = input("Beschreibung: ").strip()
        
        # Aktiv?
        print(f"\n{Colors.OKCYAN}Status:{Colors.ENDC}")
        active_input = input("Job aktiv? [J/n]: ").lower()
        active = active_input not in ['n', 'no', 'nein']
        
        # Job-spezifische Filter?
        print(f"\n{Colors.OKCYAN}Filter:{Colors.ENDC}")
        print("Möchten Sie job-spezifische Filter hinzufügen?")
        print("(Zusätzlich zu den globalen Filtern)")
        add_filters = input("Filter hinzufügen? [j/N]: ").lower()
        
        job_exclude = []
        if add_filters in ['j', 'ja', 'y', 'yes']:
            print("\nBeispiele: '*.tmp', '.cache', '*.log', '~$*'")
            print("Geben Sie Filter ein (leer = fertig):")
            while True:
                pattern = input(f"  Filter #{len(job_exclude)+1}: ").strip()
                if not pattern:
                    break
                job_exclude.append(pattern)
                print(f"    ✅ Hinzugefügt: {pattern}")
        
        # Job erstellen
        job = {
            "name": name,
            "source_path": source_path,
            "destination_path": dest_path,
            "active": active
        }
        
        if description:
            job["description"] = description
        
        if job_exclude:
            job["exclude"] = job_exclude
        
        self.config['sync_jobs'].append(job)
        
        print(f"\n{Colors.OKGREEN}✅ Sync-Job '{name}' wurde hinzugefügt!{Colors.ENDC}")
        
        # Zusammenfassung
        print(f"\n{Colors.BOLD}Zusammenfassung:{Colors.ENDC}")
        print(f"  Name:        {name}")
        print(f"  Source:      {source_path}")
        print(f"  Destination: {dest_path}")
        print(f"  Status:      {'🟢 Aktiv' if active else '🔴 Inaktiv'}")
        if description:
            print(f"  Beschreibung: {description}")
        if job_exclude:
            print(f"  Job-Filter:   {len(job_exclude)} Pattern(s)")
            for pattern in job_exclude[:3]:
                print(f"                - {pattern}")
            if len(job_exclude) > 3:
                print(f"                ... und {len(job_exclude) - 3} weitere")
        
        input("\nWeiter mit Enter...")
    
    def list_sync_jobs(self):
        """Liste alle Sync-Jobs"""
        self.print_header("Sync-Jobs Übersicht")
        
        if not self.config['sync_jobs']:
            print(f"{Colors.WARNING}Keine Sync-Jobs konfiguriert.{Colors.ENDC}\n")
            input("Weiter mit Enter...")
            return
        
        print(f"Konfigurierte Sync-Jobs: {len(self.config['sync_jobs'])}\n")
        
        for idx, job in enumerate(self.config['sync_jobs'], 1):
            status = "🟢 Aktiv" if job.get('active', True) else "🔴 Inaktiv"
            filters_info = ""
            if 'exclude' in job and job['exclude']:
                filters_info = f" | {len(job['exclude'])} Filter"
            
            print(f"{Colors.BOLD}[{idx}] {job['name']}{Colors.ENDC} {status}{filters_info}")
            print(f"    Source:      {job['source_path']}")
            print(f"    Destination: {job['destination_path']}")
            if 'description' in job:
                print(f"    Beschreibung: {job['description']}")
            print()
        
        input("Weiter mit Enter...")
    
    def edit_sync_job(self):
        """Bearbeite einen Sync-Job"""
        self.print_header("Sync-Job bearbeiten")
        
        if not self.config['sync_jobs']:
            print(f"{Colors.WARNING}Keine Sync-Jobs konfiguriert.{Colors.ENDC}\n")
            input("Weiter mit Enter...")
            return
        
        # Liste Jobs
        print("Verfügbare Sync-Jobs:\n")
        for idx, job in enumerate(self.config['sync_jobs'], 1):
            status = "🟢" if job.get('active', True) else "🔴"
            print(f"  [{idx}] {status} {job['name']}")
        
        print()
        choice = input("Job-Nummer zum Bearbeiten (0=Abbrechen): ").strip()
        
        try:
            choice_num = int(choice)
            if choice_num == 0:
                return
            if choice_num < 1 or choice_num > len(self.config['sync_jobs']):
                print(f"{Colors.FAIL}❌ Ungültige Auswahl!{Colors.ENDC}")
                input("\nWeiter mit Enter...")
                return
        except ValueError:
            print(f"{Colors.FAIL}❌ Bitte eine Zahl eingeben!{Colors.ENDC}")
            input("\nWeiter mit Enter...")
            return
        
        job_idx = choice_num - 1
        job = self.config['sync_jobs'][job_idx]
        
        print(f"\n{Colors.BOLD}Bearbeite: {job['name']}{Colors.ENDC}\n")
        
        # Aktiv/Inaktiv toggle
        print(f"{Colors.OKCYAN}Status:{Colors.ENDC}")
        current_status = "Aktiv" if job.get('active', True) else "Inaktiv"
        print(f"Aktuell: {current_status}")
        toggle = input("Status ändern? [j/N]: ").lower()
        if toggle in ['j', 'ja', 'y', 'yes']:
            job['active'] = not job.get('active', True)
            print(f"{Colors.OKGREEN}✅ Status geändert!{Colors.ENDC}")
        
        # Source ändern
        print(f"\n{Colors.OKCYAN}Source Path:{Colors.ENDC}")
        new_source = self.input_with_default("Neuer Source Path", job['source_path'])
        if new_source != job['source_path']:
            job['source_path'] = new_source
            print(f"{Colors.OKGREEN}✅ Source Path aktualisiert!{Colors.ENDC}")
        
        # Destination ändern
        print(f"\n{Colors.OKCYAN}Destination Path:{Colors.ENDC}")
        new_dest = self.input_with_default("Neuer Destination Path", job['destination_path'])
        if new_dest != job['destination_path']:
            job['destination_path'] = new_dest
            print(f"{Colors.OKGREEN}✅ Destination Path aktualisiert!{Colors.ENDC}")
        
        # Beschreibung ändern
        print(f"\n{Colors.OKCYAN}Beschreibung:{Colors.ENDC}")
        current_desc = job.get('description', '')
        new_desc = self.input_with_default("Beschreibung", current_desc)
        if new_desc:
            job['description'] = new_desc
        
        # Job-spezifische Filter verwalten
        print(f"\n{Colors.OKCYAN}Job-spezifische Filter:{Colors.ENDC}")
        current_filters = job.get('exclude', [])
        if current_filters:
            print(f"Aktuell: {len(current_filters)} Filter")
            for f in current_filters[:5]:  # Zeige erste 5
                print(f"  - {f}")
            if len(current_filters) > 5:
                print(f"  ... und {len(current_filters) - 5} weitere")
        else:
            print("Keine job-spezifischen Filter (globale Filter werden verwendet)")
        
        manage_filters = input("Job-spezifische Filter verwalten? [j/N]: ").lower()
        if manage_filters in ['j', 'ja', 'y', 'yes']:
            self.manage_job_filters(job)
        
        print(f"\n{Colors.OKGREEN}✅ Job aktualisiert!{Colors.ENDC}")
        input("\nWeiter mit Enter...")
    
    def delete_sync_job(self):
        """Lösche einen Sync-Job"""
        self.print_header("Sync-Job löschen")
        
        if not self.config['sync_jobs']:
            print(f"{Colors.WARNING}Keine Sync-Jobs konfiguriert.{Colors.ENDC}\n")
            input("Weiter mit Enter...")
            return
        
        # Liste Jobs
        print("Verfügbare Sync-Jobs:\n")
        for idx, job in enumerate(self.config['sync_jobs'], 1):
            print(f"  [{idx}] {job['name']}")
        
        print()
        choice = input("Job-Nummer zum Löschen (0=Abbrechen): ").strip()
        
        try:
            choice_num = int(choice)
            if choice_num == 0:
                return
            if choice_num < 1 or choice_num > len(self.config['sync_jobs']):
                print(f"{Colors.FAIL}❌ Ungültige Auswahl!{Colors.ENDC}")
                input("\nWeiter mit Enter...")
                return
        except ValueError:
            print(f"{Colors.FAIL}❌ Bitte eine Zahl eingeben!{Colors.ENDC}")
            input("\nWeiter mit Enter...")
            return
        
        job_idx = choice_num - 1
        job = self.config['sync_jobs'][job_idx]
        
        # Bestätigung
        print(f"\n{Colors.WARNING}⚠️  Wirklich '{job['name']}' löschen?{Colors.ENDC}")
        print(f"   Source: {job['source_path']}")
        print(f"   Destination: {job['destination_path']}")
        confirm = input("\nLöschen bestätigen (ja/nein): ").lower()
        
        if confirm in ['ja', 'yes']:
            del self.config['sync_jobs'][job_idx]
            print(f"\n{Colors.OKGREEN}✅ Job gelöscht!{Colors.ENDC}")
        else:
            print(f"\n{Colors.WARNING}Abgebrochen.{Colors.ENDC}")
        
        input("\nWeiter mit Enter...")
    
    def manage_email_settings(self):
        """Verwalte E-Mail-Benachrichtigungen"""
        self.print_header("E-Mail-Benachrichtigungen")
        
        email_config = self.config.get('email', {})
        enabled = email_config.get('enabled', False)
        
        status = f"{Colors.OKGREEN}✅ Aktiviert{Colors.ENDC}" if enabled else f"{Colors.WARNING}🔴 Deaktiviert{Colors.ENDC}"
        
        print(f"Status: {status}\n")
        
        if enabled:
            print(f"{Colors.BOLD}Aktuelle Einstellungen:{Colors.ENDC}")
            print(f"  SMTP Server: {email_config.get('smtp_server', 'nicht konfiguriert')}")
            print(f"  SMTP Port: {email_config.get('smtp_port', 587)}")
            print(f"  Absender: {email_config.get('from_address', 'nicht konfiguriert')}")
            print(f"  Empfänger: {', '.join(email_config.get('to_addresses', []))}")
            print(f"  Sofort-Benachrichtigung bei Fehlern: {'✅' if email_config.get('send_error_immediately', True) else '❌'}")
            print(f"  Täglicher Bericht: {'✅' if email_config.get('send_daily_report', True) else '❌'}")
            print(f"  Bericht nur bei Änderungen: {'✅' if email_config.get('daily_report_only_if_changes', True) else '❌'}")
            print()
        
        print(f"{Colors.OKCYAN}Optionen:{Colors.ENDC}")
        print(f"  [1] E-Mail-Benachrichtigungen {'deaktivieren' if enabled else 'aktivieren'}")
        if enabled:
            print(f"  [2] SMTP-Server konfigurieren")
            print(f"  [3] Empfänger verwalten")
            print(f"  [4] Benachrichtigungsoptionen")
            print(f"  [t] Test-E-Mail senden")
        print(f"  [0] Zurück")
        
        choice = input("\nAuswahl: ").strip()
        
        if choice == '1':
            # Toggle aktivieren/deaktivieren
            email_config['enabled'] = not enabled
            if 'email' not in self.config:
                self.config['email'] = {}
            self.config['email']['enabled'] = email_config['enabled']
            
            status_text = "aktiviert" if email_config['enabled'] else "deaktiviert"
            print(f"\n{Colors.OKGREEN}✅ E-Mail-Benachrichtigungen {status_text}!{Colors.ENDC}")
            
            # Wenn aktiviert und noch nicht konfiguriert, starte Konfiguration
            if email_config['enabled'] and not email_config.get('smtp_server'):
                print("\nBitte konfigurieren Sie jetzt die SMTP-Einstellungen.")
                input("Weiter mit Enter...")
                self.configure_smtp()
            else:
                input("\nWeiter mit Enter...")
                self.manage_email_settings()
        
        elif choice == '2' and enabled:
            self.configure_smtp()
            self.manage_email_settings()
        
        elif choice == '3' and enabled:
            self.manage_recipients()
            self.manage_email_settings()
        
        elif choice == '4' and enabled:
            self.configure_notification_options()
            self.manage_email_settings()
        
        elif choice == 't' and enabled:
            self.send_test_email()
            input("\nWeiter mit Enter...")
            self.manage_email_settings()
        
        elif choice == '0':
            return
    
    def configure_smtp(self):
        """Konfiguriere SMTP-Einstellungen"""
        self.print_header("SMTP-Server konfigurieren")
        
        if 'email' not in self.config:
            self.config['email'] = {}
        
        email_config = self.config['email']
        
        print(f"{Colors.OKCYAN}Gängige SMTP-Server:{Colors.ENDC}")
        print("  Gmail:      smtp.gmail.com:587 (App-Passwort erforderlich)")
        print("  Outlook:    smtp-mail.outlook.com:587")
        print("  Yahoo:      smtp.mail.yahoo.com:587")
        print("  GMX:        mail.gmx.net:587")
        print("  Web.de:     smtp.web.de:587")
        print()
        
        # SMTP Server
        current_server = email_config.get('smtp_server', '')
        smtp_server = self.input_with_default("SMTP Server", current_server)
        
        # SMTP Port
        current_port = email_config.get('smtp_port', 587)
        port_input = self.input_with_default("SMTP Port", str(current_port))
        try:
            smtp_port = int(port_input)
        except ValueError:
            smtp_port = 587
        
        # SMTP User
        current_user = email_config.get('smtp_user', '')
        smtp_user = self.input_with_default("SMTP Username/E-Mail", current_user)
        
        # SMTP Password
        current_pass = email_config.get('smtp_password', '')
        if current_pass:
            change = input(f"Passwort ändern? (aktuell: {'*' * 8}) [j/N]: ").lower()
            if change in ['j', 'ja', 'y', 'yes']:
                smtp_password = getpass.getpass("SMTP Passwort: ")
            else:
                smtp_password = current_pass
        else:
            smtp_password = getpass.getpass("SMTP Passwort: ")
        
        # From Address
        current_from = email_config.get('from_address', smtp_user)
        from_address = self.input_with_default("Absender-Adresse", current_from)
        
        # TLS
        use_tls_input = input("TLS verwenden? [J/n]: ").lower()
        use_tls = use_tls_input not in ['n', 'no', 'nein']
        
        # Speichern
        email_config['smtp_server'] = smtp_server
        email_config['smtp_port'] = smtp_port
        email_config['smtp_user'] = smtp_user
        email_config['smtp_password'] = smtp_password
        email_config['from_address'] = from_address
        email_config['use_tls'] = use_tls
        
        print(f"\n{Colors.OKGREEN}✅ SMTP-Einstellungen gespeichert!{Colors.ENDC}")
    
    def manage_recipients(self):
        """Verwalte Empfänger-Adressen"""
        self.print_header("Empfänger verwalten")
        
        if 'email' not in self.config:
            self.config['email'] = {}
        
        email_config = self.config['email']
        recipients = email_config.get('to_addresses', [])
        
        if recipients:
            print("Aktuelle Empfänger:\n")
            for idx, addr in enumerate(recipients, 1):
                print(f"  [{idx}] {addr}")
            print()
        else:
            print("Noch keine Empfänger konfiguriert.\n")
        
        print(f"{Colors.OKCYAN}Optionen:{Colors.ENDC}")
        print("  [a] Empfänger hinzufügen")
        if recipients:
            print("  [d] Empfänger löschen")
        print("  [0] Zurück")
        
        choice = input("\nAuswahl: ").lower().strip()
        
        if choice == 'a':
            email = input("\nE-Mail-Adresse: ").strip()
            if email and '@' in email:
                if email not in recipients:
                    recipients.append(email)
                    email_config['to_addresses'] = recipients
                    print(f"{Colors.OKGREEN}✅ Empfänger hinzugefügt!{Colors.ENDC}")
                else:
                    print(f"{Colors.WARNING}⚠️  Empfänger bereits vorhanden!{Colors.ENDC}")
            else:
                print(f"{Colors.FAIL}❌ Ungültige E-Mail-Adresse!{Colors.ENDC}")
            input("\nWeiter mit Enter...")
            self.manage_recipients()
        
        elif choice == 'd' and recipients:
            num = input("Nummer des zu löschenden Empfängers: ").strip()
            try:
                idx = int(num) - 1
                if 0 <= idx < len(recipients):
                    deleted = recipients.pop(idx)
                    email_config['to_addresses'] = recipients
                    print(f"{Colors.OKGREEN}✅ '{deleted}' gelöscht!{Colors.ENDC}")
                else:
                    print(f"{Colors.FAIL}❌ Ungültige Nummer!{Colors.ENDC}")
            except ValueError:
                print(f"{Colors.FAIL}❌ Bitte eine Zahl eingeben!{Colors.ENDC}")
            input("\nWeiter mit Enter...")
            self.manage_recipients()
    
    def configure_notification_options(self):
        """Konfiguriere Benachrichtigungsoptionen"""
        self.print_header("Benachrichtigungsoptionen")
        
        if 'email' not in self.config:
            self.config['email'] = {}
        
        email_config = self.config['email']
        
        print(f"{Colors.BOLD}Aktuelle Einstellungen:{Colors.ENDC}\n")
        
        # Sofort-Benachrichtigung bei Fehlern
        send_error = email_config.get('send_error_immediately', True)
        print(f"1. Sofort-Benachrichtigung bei Fehlern: {'✅ Ja' if send_error else '❌ Nein'}")
        
        # Täglicher Bericht
        daily_report = email_config.get('send_daily_report', True)
        print(f"2. Täglicher Bericht: {'✅ Ja' if daily_report else '❌ Nein'}")
        
        # Nur bei Änderungen
        only_changes = email_config.get('daily_report_only_if_changes', True)
        print(f"3. Tagesbericht nur bei Aktivität: {'✅ Ja' if only_changes else '❌ Nein'}")
        
        print(f"\n{Colors.OKCYAN}Welche Einstellung ändern?{Colors.ENDC}")
        print("  [1] Sofort-Benachrichtigung")
        print("  [2] Täglicher Bericht")
        print("  [3] Nur bei Aktivität")
        print("  [0] Zurück")
        
        choice = input("\nAuswahl: ").strip()
        
        if choice == '1':
            email_config['send_error_immediately'] = not send_error
            print(f"{Colors.OKGREEN}✅ Einstellung geändert!{Colors.ENDC}")
        elif choice == '2':
            email_config['send_daily_report'] = not daily_report
            print(f"{Colors.OKGREEN}✅ Einstellung geändert!{Colors.ENDC}")
        elif choice == '3':
            email_config['daily_report_only_if_changes'] = not only_changes
            print(f"{Colors.OKGREEN}✅ Einstellung geändert!{Colors.ENDC}")
        
        if choice in ['1', '2', '3']:
            input("\nWeiter mit Enter...")
            self.configure_notification_options()
    
    def send_test_email(self):
        """Sende Test-E-Mail"""
        print(f"\n{Colors.OKCYAN}Sende Test-E-Mail...{Colors.ENDC}\n")
        
        self.save_config()
        
        try:
            from email_notifier import EmailNotifier
            
            notifier = EmailNotifier(self.config)
            
            if not notifier.enabled:
                print(f"{Colors.FAIL}❌ E-Mail-Benachrichtigungen sind deaktiviert!{Colors.ENDC}")
                return
            
            # Sende Test-Mail
            subject = "✅ WebDAV Sync Test-E-Mail"
            html = """
            <html>
            <body style="font-family: Arial, sans-serif;">
                <h2 style="color: #4caf50;">✅ Test erfolgreich!</h2>
                <p>Ihre E-Mail-Konfiguration funktioniert korrekt.</p>
                <p><strong>WebDAV Sync</strong> kann jetzt Benachrichtigungen senden.</p>
                <hr>
                <p style="font-size: 12px; color: #666;">WebDAV Sync Test-Benachrichtigung</p>
            </body>
            </html>
            """
            text = "Test erfolgreich! Ihre E-Mail-Konfiguration funktioniert."
            
            success = notifier.send_email(subject, html, text)
            
            if success:
                print(f"{Colors.OKGREEN}✅ Test-E-Mail erfolgreich gesendet!{Colors.ENDC}")
                print("Prüfen Sie Ihren Posteingang.")
            else:
                print(f"{Colors.FAIL}❌ Fehler beim Senden der Test-E-Mail!{Colors.ENDC}")
                print("Prüfen Sie die SMTP-Einstellungen und Firewall.")
        
        except ImportError:
            print(f"{Colors.FAIL}❌ Email-Notifier-Modul nicht gefunden!{Colors.ENDC}")
        except Exception as e:
            print(f"{Colors.FAIL}❌ Fehler: {e}{Colors.ENDC}")
    
    
    def manage_job_filters(self, job: Dict):
        """Verwalte job-spezifische Filter"""
        while True:
            self.print_header(f"Filter für Job: {job['name']}")
            
            job_filters = job.get('exclude', [])
            global_filters = self.config.get('filters', {}).get('exclude', [])
            
            print(f"{Colors.BOLD}Job-spezifische Filter:{Colors.ENDC}")
            if job_filters:
                for idx, pattern in enumerate(job_filters, 1):
                    print(f"  [{idx}] {pattern}")
            else:
                print(f"  {Colors.WARNING}Keine - globale Filter werden verwendet{Colors.ENDC}")
            
            print(f"\n{Colors.BOLD}Globale Filter:{Colors.ENDC} {len(global_filters)} Patterns")
            print(f"(Werden zusätzlich zu job-spezifischen Filtern angewendet)\n")
            
            print(f"{Colors.OKCYAN}Optionen:{Colors.ENDC}")
            print(f"  [a] Filter hinzufügen")
            if job_filters:
                print(f"  [d] Filter löschen")
                print(f"  [c] Alle Filter löschen")
            print(f"  [v] Vorschläge anzeigen")
            print(f"  [0] Zurück")
            
            choice = input("\nAuswahl: ").lower().strip()
            
            if choice == 'a':
                print(f"\n{Colors.BOLD}Filter hinzufügen{Colors.ENDC}")
                print("Beispiele: '*.tmp', '.cache', '*.log', '~$*', 'node_modules'")
                pattern = input("Filter-Pattern: ").strip()
                
                if pattern:
                    if 'exclude' not in job:
                        job['exclude'] = []
                    
                    if pattern not in job['exclude']:
                        job['exclude'].append(pattern)
                        print(f"{Colors.OKGREEN}✅ Filter '{pattern}' hinzugefügt!{Colors.ENDC}")
                    else:
                        print(f"{Colors.WARNING}⚠️  Filter bereits vorhanden!{Colors.ENDC}")
                
                input("\nWeiter mit Enter...")
            
            elif choice == 'd' and job_filters:
                num = input("Nummer des zu löschenden Filters: ").strip()
                try:
                    idx = int(num) - 1
                    if 0 <= idx < len(job_filters):
                        deleted = job_filters.pop(idx)
                        print(f"{Colors.OKGREEN}✅ Filter '{deleted}' gelöscht!{Colors.ENDC}")
                    else:
                        print(f"{Colors.FAIL}❌ Ungültige Nummer!{Colors.ENDC}")
                except ValueError:
                    print(f"{Colors.FAIL}❌ Bitte eine Zahl eingeben!{Colors.ENDC}")
                
                input("\nWeiter mit Enter...")
            
            elif choice == 'c' and job_filters:
                confirm = input(f"Wirklich alle {len(job_filters)} Filter löschen? [ja/nein]: ").lower()
                if confirm in ['ja', 'yes']:
                    job['exclude'] = []
                    print(f"{Colors.OKGREEN}✅ Alle Filter gelöscht!{Colors.ENDC}")
                else:
                    print("Abgebrochen.")
                
                input("\nWeiter mit Enter...")
            
            elif choice == 'v':
                print(f"\n{Colors.BOLD}Filter-Vorschläge:{Colors.ENDC}\n")
                
                suggestions = {
                    "Temporäre Dateien": ["*.tmp", "*.temp", "*.swp", "*~", "*.bak"],
                    "System-Dateien": [".DS_Store", "Thumbs.db", "desktop.ini", ".Spotlight-V100"],
                    "Version Control": [".git", ".git/*", ".svn", ".svn/*", ".hg"],
                    "IDE/Editor": [".idea", ".vscode", "*.iml", ".project"],
                    "Build-Artefakte": ["node_modules", "__pycache__", "*.pyc", "build/*", "dist/*"],
                    "Office": ["~$*", "*.lnk"],
                    "Medien": ["*.CR2", "*.NEF", "*.ARW", ".thumbnails"],
                    "Logs": ["*.log", "logs/*"]
                }
                
                for category, patterns in suggestions.items():
                    print(f"  {Colors.OKCYAN}{category}:{Colors.ENDC}")
                    for pattern in patterns:
                        print(f"    {pattern}")
                    print()
                
                input("Weiter mit Enter...")
            
            elif choice == '0':
                break
    
    def manage_filters(self):
        """Verwalte Filter-Regeln"""
        self.print_header("Filter-Regeln verwalten")
        
        print("Aktuelle Ausschluss-Filter:\n")
        
        filters = self.config['filters']['exclude']
        for idx, pattern in enumerate(filters, 1):
            print(f"  [{idx}] {pattern}")
        
        print(f"\n{Colors.OKCYAN}Optionen:{Colors.ENDC}")
        print("  [a] Filter hinzufügen")
        print("  [d] Filter löschen")
        print("  [r] Auf Standard zurücksetzen")
        print("  [0] Zurück")
        
        choice = input("\nAuswahl: ").lower().strip()
        
        if choice == 'a':
            print("\nFilter-Pattern hinzufügen")
            print("Beispiele: '*.log', '.cache', 'temp/*'")
            pattern = input("Pattern: ").strip()
            if pattern:
                self.config['filters']['exclude'].append(pattern)
                print(f"{Colors.OKGREEN}✅ Filter hinzugefügt!{Colors.ENDC}")
        
        elif choice == 'd':
            num = input("Nummer des zu löschenden Filters: ").strip()
            try:
                idx = int(num) - 1
                if 0 <= idx < len(filters):
                    deleted = filters.pop(idx)
                    print(f"{Colors.OKGREEN}✅ '{deleted}' gelöscht!{Colors.ENDC}")
                else:
                    print(f"{Colors.FAIL}❌ Ungültige Nummer!{Colors.ENDC}")
            except ValueError:
                print(f"{Colors.FAIL}❌ Bitte eine Zahl eingeben!{Colors.ENDC}")
        
        elif choice == 'r':
            confirm = input("Wirklich auf Standard zurücksetzen? [j/N]: ").lower()
            if confirm in ['j', 'ja', 'y', 'yes']:
                self.config['filters']['exclude'] = [
                    "*.tmp", "*.temp", "*.swp", "*~",
                    ".DS_Store", "Thumbs.db",
                    ".git", ".svn", "node_modules", "__pycache__", "*.pyc"
                ]
                print(f"{Colors.OKGREEN}✅ Filter zurückgesetzt!{Colors.ENDC}")
        
        if choice in ['a', 'd', 'r']:
            input("\nWeiter mit Enter...")
            self.manage_filters()  # Zeige Menü erneut
    
    def run_sync(self):
        """Führe Synchronisation aus"""
        self.print_header("Synchronisation ausführen")
        
        if not self.config['sync_jobs']:
            print(f"{Colors.WARNING}Keine Sync-Jobs konfiguriert.{Colors.ENDC}\n")
            input("Weiter mit Enter...")
            return
        
        # WebDAV-Verbindung prüfen
        if not self.config['webdav']['base_url']:
            print(f"{Colors.FAIL}❌ WebDAV-Verbindung nicht konfiguriert!{Colors.ENDC}")
            print("Bitte zuerst WebDAV-Verbindung einrichten.\n")
            input("Weiter mit Enter...")
            return
        
        # Zähle aktive Jobs
        active_jobs = [j for j in self.config['sync_jobs'] if j.get('active', True)]
        
        if not active_jobs:
            print(f"{Colors.WARNING}Keine aktiven Sync-Jobs vorhanden.{Colors.ENDC}\n")
            input("Weiter mit Enter...")
            return
        
        print(f"Aktive Sync-Jobs: {len(active_jobs)}\n")
        
        for idx, job in enumerate(active_jobs, 1):
            print(f"  [{idx}] {job['name']}")
        
        print(f"\n  [a] Alle Jobs ausführen")
        print(f"  [0] Abbrechen")
        
        choice = input("\nAuswahl: ").strip().lower()
        
        if choice == '0':
            return
        
        # Speichere Config vor Ausführung
        self.save_config()
        
        import subprocess
        
        if choice == 'a':
            # Alle Jobs ausführen
            print(f"\n{Colors.OKCYAN}Führe alle Jobs aus...{Colors.ENDC}\n")
            result = subprocess.run(['python3', 'webdav_sync.py', '--config', self.config_file])
            
        else:
            # Einzelnen Job ausführen
            try:
                job_num = int(choice)
                if 1 <= job_num <= len(active_jobs):
                    job_name = active_jobs[job_num - 1]['name']
                    print(f"\n{Colors.OKCYAN}Führe Job '{job_name}' aus...{Colors.ENDC}\n")
                    result = subprocess.run([
                        'python3', 'webdav_sync.py',
                        '--config', self.config_file,
                        '--job', job_name
                    ])
                else:
                    print(f"{Colors.FAIL}❌ Ungültige Auswahl!{Colors.ENDC}")
            except ValueError:
                print(f"{Colors.FAIL}❌ Bitte eine Zahl eingeben!{Colors.ENDC}")
        
        input("\n\nWeiter mit Enter...")
    
    def show_main_menu(self):
        """Zeige Hauptmenü"""
        while True:
            self.print_header("Hauptmenü")
            
            # Status-Info
            webdav_status = "✅" if self.config['webdav']['base_url'] else "❌"
            jobs_count = len(self.config['sync_jobs'])
            active_count = len([j for j in self.config['sync_jobs'] if j.get('active', True)])
            
            print(f"{Colors.BOLD}Status:{Colors.ENDC}")
            print(f"  WebDAV-Verbindung: {webdav_status}")
            print(f"  Sync-Jobs: {active_count}/{jobs_count} aktiv")
            print()
            
            print(f"{Colors.BOLD}Menü:{Colors.ENDC}")
            print(f"  {Colors.OKCYAN}[1]{Colors.ENDC} WebDAV-Verbindung einrichten")
            print(f"  {Colors.OKCYAN}[2]{Colors.ENDC} Neuen Sync-Job hinzufügen")
            print(f"  {Colors.OKCYAN}[3]{Colors.ENDC} Sync-Jobs anzeigen")
            print(f"  {Colors.OKCYAN}[4]{Colors.ENDC} Sync-Job bearbeiten")
            print(f"  {Colors.OKCYAN}[5]{Colors.ENDC} Sync-Job löschen")
            print(f"  {Colors.OKCYAN}[6]{Colors.ENDC} Filter-Regeln verwalten")
            print(f"  {Colors.OKCYAN}[7]{Colors.ENDC} E-Mail-Benachrichtigungen")
            print(f"  {Colors.OKCYAN}[8]{Colors.ENDC} Synchronisation ausführen")
            print(f"  {Colors.OKCYAN}[t]{Colors.ENDC} Verbindung testen")
            print(f"  {Colors.OKCYAN}[s]{Colors.ENDC} Konfiguration speichern")
            print(f"  {Colors.OKCYAN}[0]{Colors.ENDC} Beenden")
            
            choice = input(f"\n{Colors.BOLD}Auswahl:{Colors.ENDC} ").strip().lower()
            
            if choice == '1':
                self.setup_webdav_connection()
            elif choice == '2':
                self.add_sync_job()
            elif choice == '3':
                self.list_sync_jobs()
            elif choice == '4':
                self.edit_sync_job()
            elif choice == '5':
                self.delete_sync_job()
            elif choice == '6':
                self.manage_filters()
            elif choice == '7':
                self.manage_email_settings()
            elif choice == '8':
                self.run_sync()
            elif choice == 't':
                if self.config['webdav']['base_url']:
                    self.save_config()
                    self.test_connection()
                    input("\nWeiter mit Enter...")
                else:
                    print(f"\n{Colors.FAIL}❌ Bitte zuerst WebDAV-Verbindung einrichten!{Colors.ENDC}")
                    input("\nWeiter mit Enter...")
            elif choice == 's':
                self.save_config()
                input("\nWeiter mit Enter...")
            elif choice == '0':
                # Beim Beenden fragen ob gespeichert werden soll
                save = input("\nKonfiguration speichern? [J/n]: ").lower()
                if save not in ['n', 'no', 'nein']:
                    self.save_config()
                print(f"\n{Colors.OKGREEN}Auf Wiedersehen!{Colors.ENDC}\n")
                sys.exit(0)
            else:
                print(f"\n{Colors.FAIL}❌ Ungültige Auswahl!{Colors.ENDC}")
                input("\nWeiter mit Enter...")


def main():
    """Haupteinstieg"""
    import argparse
    
    parser = argparse.ArgumentParser(description='WebDAV Sync - Interaktives Setup')
    parser.add_argument(
        '--config',
        default='sync_config.json',
        help='Pfad zur Config-Datei'
    )
    
    args = parser.parse_args()
    
    setup = SyncSetup(args.config)
    setup.show_main_menu()


if __name__ == '__main__':
    main()
