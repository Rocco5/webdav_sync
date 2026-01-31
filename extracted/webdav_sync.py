#!/usr/bin/env python3
"""
WebDAV Mirror Sync Script
Synchronisiert Ordner A nach Ordner B als exakte Spiegelung mit serverseitigen COPY-Befehlen.
"""

import os
import sys
import json
import logging
from logging.handlers import RotatingFileHandler
import argparse
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Set, Optional
from urllib.parse import urljoin, quote
import requests
from requests.auth import HTTPBasicAuth
import fnmatch

# Import Email-Notifier
try:
    from email_notifier import EmailNotifier, SyncReportCollector
except ImportError:
    EmailNotifier = None
    SyncReportCollector = None
    logging.warning("Email-Notifier nicht verfügbar")


class WebDAVSyncError(Exception):
    """Basisklasse für Sync-Fehler"""
    pass


class WebDAVClient:
    """WebDAV Client für serverseitige Operationen"""
    
    def __init__(self, base_url: str, username: str, password: str):
        self.base_url = base_url.rstrip('/')
        self.auth = HTTPBasicAuth(username, password)
        self.session = requests.Session()
        self.session.auth = self.auth
        
    def propfind(self, path: str, depth: int = 1) -> List[Dict]:
        """Liste Dateien und Ordner via PROPFIND"""
        url = urljoin(self.base_url, quote(path.lstrip('/'), safe='/'))
        headers = {'Depth': str(depth)}
        
        response = self.session.request('PROPFIND', url, headers=headers)
        
        if response.status_code not in [200, 207]:
            raise WebDAVSyncError(f"PROPFIND fehlgeschlagen für {path}: {response.status_code}")
        
        return self._parse_propfind(response.text, path)
    
    def _parse_propfind(self, xml_response: str, base_path: str) -> List[Dict]:
        """Parse PROPFIND XML Response (vereinfachte Version)"""
        import xml.etree.ElementTree as ET
        
        root = ET.fromstring(xml_response)
        items = []
        
        # Namespace handling
        namespaces = {
            'd': 'DAV:',
        }
        
        for response in root.findall('.//d:response', namespaces):
            href_elem = response.find('d:href', namespaces)
            if href_elem is None:
                continue
                
            href = href_elem.text
            
            # Dekodiere URL
            from urllib.parse import unquote
            href = unquote(href)
            
            # Relative zum base_path
            if self.base_url in href:
                href = href.replace(self.base_url, '')
            
            propstat = response.find('.//d:propstat', namespaces)
            if propstat is None:
                continue
                
            prop = propstat.find('d:prop', namespaces)
            if prop is None:
                continue
            
            # Ist es ein Verzeichnis?
            resourcetype = prop.find('d:resourcetype', namespaces)
            is_collection = resourcetype.find('d:collection', namespaces) is not None if resourcetype is not None else False
            
            # Dateigröße
            contentlength = prop.find('d:getcontentlength', namespaces)
            size = int(contentlength.text) if contentlength is not None and contentlength.text else 0
            
            # Änderungsdatum
            lastmodified = prop.find('d:getlastmodified', namespaces)
            modified = lastmodified.text if lastmodified is not None else None
            
            items.append({
                'path': href,
                'is_collection': is_collection,
                'size': size,
                'modified': modified
            })
        
        return items
    
    def copy(self, source_path: str, dest_path: str, overwrite: bool = True) -> bool:
        """Serverseitige COPY Operation"""
        source_url = urljoin(self.base_url, quote(source_path.lstrip('/'), safe='/'))
        dest_url = urljoin(self.base_url, quote(dest_path.lstrip('/'), safe='/'))
        
        headers = {
            'Destination': dest_url,
            'Overwrite': 'T' if overwrite else 'F'
        }
        
        response = self.session.request('COPY', source_url, headers=headers)
        
        if response.status_code not in [201, 204]:
            logging.warning(f"COPY fehlgeschlagen {source_path} -> {dest_path}: {response.status_code}")
            return False
        
        return True
    
    def delete(self, path: str) -> bool:
        """Lösche Datei oder Ordner"""
        url = urljoin(self.base_url, quote(path.lstrip('/'), safe='/'))
        response = self.session.delete(url)
        
        if response.status_code not in [200, 204]:
            logging.warning(f"DELETE fehlgeschlagen für {path}: {response.status_code}")
            return False
        
        return True
    
    def mkcol(self, path: str) -> bool:
        """Erstelle Verzeichnis"""
        url = urljoin(self.base_url, quote(path.lstrip('/'), safe='/'))
        response = self.session.request('MKCOL', url)
        
        if response.status_code not in [201, 405]:  # 405 = existiert bereits
            logging.warning(f"MKCOL fehlgeschlagen für {path}: {response.status_code}")
            return False
        
        return True


class WebDAVSync:
    """Hauptklasse für Mirror-Synchronisation"""
    
    def __init__(self, config_path: str, job_name: Optional[str] = None):
        self.config = self._load_config(config_path)
        self.job_name = job_name
        self.client = WebDAVClient(
            self.config['webdav']['base_url'],
            self.config['webdav']['username'],
            self.config['webdav']['password']
        )
        self.total_stats = {
            'files_copied': 0,
            'files_deleted': 0,
            'dirs_created': 0,
            'dirs_deleted': 0,
            'errors': 0,
            'jobs_completed': 0,
            'jobs_failed': 0
        }
        
        # Setup Logging
        self._setup_logging()
    
    def _load_config(self, config_path: str) -> Dict:
        """Lade Konfiguration"""
        if not os.path.exists(config_path):
            raise WebDAVSyncError(f"Config-Datei nicht gefunden: {config_path}")
        
        with open(config_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def _setup_logging(self):
        """Richte Logging mit Rotation ein"""
        log_config = self.config.get('logging', {})
        log_file = log_config.get('log_file', 'webdav_sync.log')
        max_bytes = log_config.get('max_bytes', 10 * 1024 * 1024)  # 10 MB default
        backup_count = log_config.get('backup_count', 5)  # 5 Backup-Dateien
        
        # File Handler mit Rotation (detailliert)
        file_handler = RotatingFileHandler(
            log_file,
            maxBytes=max_bytes,
            backupCount=backup_count,
            encoding='utf-8'
        )
        file_handler.setLevel(logging.DEBUG)
        file_formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(file_formatter)
        
        # Console Handler (nur wichtige Meldungen)
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_formatter = logging.Formatter('%(levelname)s: %(message)s')
        console_handler.setFormatter(console_formatter)
        
        # Root Logger konfigurieren
        logger = logging.getLogger()
        logger.setLevel(logging.DEBUG)
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)
        
        # Initialisiere E-Mail-Notifier
        if EmailNotifier:
            self.email_notifier = EmailNotifier(self.config)
            self.report_collector = SyncReportCollector()
        else:
            self.email_notifier = None
            self.report_collector = None
    
    def _should_exclude(self, path: str, job_filters: List[str] = None) -> bool:
        """Prüfe, ob Pfad ausgeschlossen werden soll
        
        Args:
            path: Zu prüfender Pfad
            job_filters: Job-spezifische Exclude-Patterns (optional)
        
        Returns:
            True wenn Pfad ausgeschlossen werden soll
        """
        # Kombiniere job-spezifische und globale Filter
        global_patterns = self.config.get('filters', {}).get('exclude', [])
        
        # Job-spezifische Filter haben Vorrang
        if job_filters:
            exclude_patterns = job_filters + global_patterns
        else:
            exclude_patterns = global_patterns
        
        # Teste gegen alle Exclude-Patterns
        for pattern in exclude_patterns:
            if fnmatch.fnmatch(path, pattern) or fnmatch.fnmatch(os.path.basename(path), pattern):
                logging.debug(f"Ausgeschlossen durch Pattern '{pattern}': {path}")
                return True
        
        return False
    
    def _list_directory_recursive(self, path: str, job_filters: List[str] = None) -> Dict[str, Dict]:
        """Liste alle Dateien und Ordner rekursiv
        
        Args:
            path: Zu listender Pfad
            job_filters: Job-spezifische Exclude-Patterns (optional)
        """
        items = {}
        
        try:
            entries = self.client.propfind(path, depth=1)
            
            for entry in entries:
                entry_path = entry['path'].rstrip('/')
                
                # Überspringe den Ordner selbst
                if entry_path == path.rstrip('/'):
                    continue
                
                # Prüfe Exclude-Filter (mit job-spezifischen Filtern)
                if self._should_exclude(entry_path, job_filters):
                    logging.debug(f"Ausgeschlossen: {entry_path}")
                    continue
                
                items[entry_path] = entry
                
                # Wenn es ein Verzeichnis ist, rekursiv durchlaufen
                if entry['is_collection']:
                    sub_items = self._list_directory_recursive(entry_path, job_filters)
                    items.update(sub_items)
        
        except Exception as e:
            logging.error(f"Fehler beim Auflisten von {path}: {e}")
            self.stats['errors'] += 1
        
        return items
    
    def sync_single_job(self, job: Dict) -> Dict:
        """Synchronisiere einen einzelnen Job"""
        job_name = job['name']
        source_path = job['source_path']
        dest_path = job['destination_path']
        
        # Hole job-spezifische Filter (falls vorhanden)
        job_filters = job.get('exclude', None)
        
        if job_filters:
            logging.info(f"Verwende {len(job_filters)} job-spezifische Filter für '{job_name}'")
            for pattern in job_filters:
                logging.debug(f"  Job-Filter: {pattern}")
        
        stats = {
            'files_copied': 0,
            'files_deleted': 0,
            'dirs_created': 0,
            'dirs_deleted': 0,
            'errors': 0
        }
        
        logging.info(f"Starte Sync-Job: {job_name}")
        logging.info(f"  {source_path} -> {dest_path}")
        logging.info("-" * 60)
        
        job_start = datetime.now()
        error_occurred = False
        error_message = None
        
        try:
            # Liste alle Dateien in Source und Destination (mit job-spezifischen Filtern)
            logging.debug(f"Analysiere Source: {source_path}")
            source_items = self._list_directory_recursive(source_path, job_filters)
            
            logging.debug(f"Analysiere Destination: {dest_path}")
            dest_items = self._list_directory_recursive(dest_path, job_filters)
            
            # Konvertiere Pfade relativ zum jeweiligen Root
            source_base = source_path.rstrip('/')
            dest_base = dest_path.rstrip('/')
            
            source_relative = {}
            for abs_path, item in source_items.items():
                rel_path = abs_path.replace(source_base, '', 1).lstrip('/')
                source_relative[rel_path] = item
            
            dest_relative = {}
            for abs_path, item in dest_items.items():
                rel_path = abs_path.replace(dest_base, '', 1).lstrip('/')
                dest_relative[rel_path] = item
            
            # Finde zu kopierende und zu löschende Items
            to_copy = set(source_relative.keys()) - set(dest_relative.keys())
            to_delete = set(dest_relative.keys()) - set(source_relative.keys())
            to_check = set(source_relative.keys()) & set(dest_relative.keys())
            
            logging.debug(f"Source: {len(source_relative)} Items, Destination: {len(dest_relative)} Items")
            logging.debug(f"Neu: {len(to_copy)}, Prüfen: {len(to_check)}, Löschen: {len(to_delete)}")
            
            # Sortiere nach Pfadtiefe für korrekte Reihenfolge
            to_copy_sorted = sorted(to_copy, key=lambda x: x.count('/'))
            to_delete_sorted = sorted(to_delete, key=lambda x: -x.count('/'))
            
            # Kopiere neue Items
            for rel_path in to_copy_sorted:
                source_item = source_relative[rel_path]
                source_full = os.path.join(source_base, rel_path).replace('\\', '/')
                dest_full = os.path.join(dest_base, rel_path).replace('\\', '/')
                
                if source_item['is_collection']:
                    if self.client.mkcol(dest_full):
                        logging.debug(f"Verzeichnis erstellt: {dest_full}")
                        stats['dirs_created'] += 1
                    else:
                        stats['errors'] += 1
                        error_occurred = True
                else:
                    if self.client.copy(source_full, dest_full):
                        logging.debug(f"Datei kopiert: {rel_path}")
                        stats['files_copied'] += 1
                    else:
                        stats['errors'] += 1
                        error_occurred = True
            
            # Prüfe bestehende Items
            for rel_path in to_check:
                source_item = source_relative[rel_path]
                dest_item = dest_relative[rel_path]
                
                if source_item['is_collection']:
                    continue
                
                if source_item['size'] != dest_item['size']:
                    source_full = os.path.join(source_base, rel_path).replace('\\', '/')
                    dest_full = os.path.join(dest_base, rel_path).replace('\\', '/')
                    
                    if self.client.copy(source_full, dest_full, overwrite=True):
                        logging.debug(f"Datei aktualisiert: {rel_path}")
                        stats['files_copied'] += 1
                    else:
                        stats['errors'] += 1
                        error_occurred = True
            
            # Lösche nicht mehr benötigte Items
            for rel_path in to_delete_sorted:
                dest_full = os.path.join(dest_base, rel_path).replace('\\', '/')
                dest_item = dest_relative[rel_path]
                
                if self.client.delete(dest_full):
                    if dest_item['is_collection']:
                        logging.debug(f"Verzeichnis gelöscht: {dest_full}")
                        stats['dirs_deleted'] += 1
                    else:
                        logging.debug(f"Datei gelöscht: {rel_path}")
                        stats['files_deleted'] += 1
                else:
                    stats['errors'] += 1
                    error_occurred = True
            
            job_duration = (datetime.now() - job_start).total_seconds()
            
            logging.info(f"Job '{job_name}' abgeschlossen in {job_duration:.2f}s")
            logging.info(f"  Kopiert: {stats['files_copied']} Dateien, {stats['dirs_created']} Ordner")
            logging.info(f"  Gelöscht: {stats['files_deleted']} Dateien, {stats['dirs_deleted']} Ordner")
            if stats['errors'] > 0:
                logging.warning(f"  Fehler: {stats['errors']}")
            
        except Exception as e:
            error_message = str(e)
            logging.error(f"Fehler bei Job '{job_name}': {e}", exc_info=True)
            stats['errors'] += 1
            error_occurred = True
            
            # Sofortige Fehler-Benachrichtigung
            if self.email_notifier and self.email_notifier.enabled:
                log_excerpt = self._get_recent_log_lines(50)
                self.email_notifier.send_error_alert(job_name, error_message, log_excerpt)
        
        # Sammle Bericht für Tageszusammenfassung
        if self.report_collector:
            self.report_collector.add_sync_result(
                job_name=job_name,
                success=not error_occurred,
                files_copied=stats['files_copied'],
                files_deleted=stats['files_deleted'],
                errors=stats['errors']
            )
        
        return stats
    
    def _get_recent_log_lines(self, num_lines: int = 50) -> str:
        """Hole die letzten N Zeilen aus der Log-Datei"""
        log_file = self.config.get('logging', {}).get('log_file', 'webdav_sync.log')
        
        try:
            if not os.path.exists(log_file):
                return "Log-Datei nicht gefunden"
            
            with open(log_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                return ''.join(lines[-num_lines:])
        except Exception as e:
            return f"Fehler beim Lesen der Log-Datei: {e}"
    
    def sync(self):
        """Führe alle aktiven Sync-Jobs durch"""
        logging.info("=" * 60)
        logging.info("WebDAV Mirror Sync - Gestartet")
        logging.info("=" * 60)
        
        start_time = datetime.now()
        
        # Prüfe auf alte Config-Struktur (Abwärtskompatibilität)
        if 'sync' in self.config and 'sync_jobs' not in self.config:
            # Alte Struktur: Konvertiere zu neuem Format
            old_config = self.config['sync']
            jobs_to_run = [{
                'name': 'default',
                'source_path': old_config['source_path'],
                'destination_path': old_config['destination_path'],
                'active': True
            }]
            logging.warning("Alte Config-Struktur erkannt. Migration empfohlen!")
        else:
            # Neue Struktur: Verwende sync_jobs
            if 'sync_jobs' not in self.config or not self.config['sync_jobs']:
                logging.error("Keine Sync-Jobs konfiguriert!")
                return False
            
            # Filtere aktive Jobs
            if self.job_name:
                # Nur spezifischen Job ausführen
                jobs_to_run = [j for j in self.config['sync_jobs'] if j['name'] == self.job_name]
                if not jobs_to_run:
                    logging.error(f"Job '{self.job_name}' nicht gefunden!")
                    return False
            else:
                # Alle aktiven Jobs
                jobs_to_run = [j for j in self.config['sync_jobs'] if j.get('active', True)]
        
        if not jobs_to_run:
            logging.warning("Keine aktiven Sync-Jobs gefunden!")
            return True
        
        logging.info(f"Führe {len(jobs_to_run)} Sync-Job(s) aus\n")
        
        # Führe alle Jobs aus
        for job in jobs_to_run:
            stats = self.sync_single_job(job)
            
            # Aktualisiere Gesamtstatistik
            self.total_stats['files_copied'] += stats['files_copied']
            self.total_stats['files_deleted'] += stats['files_deleted']
            self.total_stats['dirs_created'] += stats['dirs_created']
            self.total_stats['dirs_deleted'] += stats['dirs_deleted']
            self.total_stats['errors'] += stats['errors']
            
            if stats['errors'] == 0:
                self.total_stats['jobs_completed'] += 1
            else:
                self.total_stats['jobs_failed'] += 1
            
            logging.info("")  # Leerzeile zwischen Jobs
        
        # Gesamtzusammenfassung
        duration = (datetime.now() - start_time).total_seconds()
        
        logging.info("=" * 60)
        logging.info("Alle Synchronisationen abgeschlossen!")
        logging.info("=" * 60)
        logging.info(f"Gesamtdauer: {duration:.2f} Sekunden")
        logging.info(f"Jobs: {self.total_stats['jobs_completed']} erfolgreich, {self.total_stats['jobs_failed']} fehlgeschlagen")
        logging.info(f"Dateien: {self.total_stats['files_copied']} kopiert, {self.total_stats['files_deleted']} gelöscht")
        logging.info(f"Ordner: {self.total_stats['dirs_created']} erstellt, {self.total_stats['dirs_deleted']} gelöscht")
        
        if self.total_stats['errors'] > 0:
            logging.warning(f"Gesamtfehler: {self.total_stats['errors']}")
        
        return self.total_stats['errors'] == 0


def main():
    parser = argparse.ArgumentParser(description='WebDAV Mirror Sync')
    parser.add_argument(
        '--config',
        default='sync_config.json',
        help='Pfad zur Config-Datei (default: sync_config.json)'
    )
    parser.add_argument(
        '--job',
        default=None,
        help='Name eines spezifischen Jobs (default: alle aktiven Jobs)'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Nur anzeigen, was gemacht würde (noch nicht implementiert)'
    )
    
    args = parser.parse_args()
    
    try:
        sync = WebDAVSync(args.config, args.job)
        success = sync.sync()
        sys.exit(0 if success else 1)
    
    except WebDAVSyncError as e:
        logging.error(f"Sync-Fehler: {e}")
        sys.exit(1)
    except Exception as e:
        logging.error(f"Unerwarteter Fehler: {e}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
