#!/usr/bin/env python3
"""
WebDAV Sync - E-Mail Benachrichtigungsmodul
Sofort-Benachrichtigung bei Fehlern + Täglicher Zusammenfassungs-Bericht
"""

import os
import json
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from typing import Dict, List, Optional
import logging


class EmailNotifier:
    """E-Mail Benachrichtigungen für Sync-Ereignisse"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.email_config = config.get('email', {})
        self.enabled = self.email_config.get('enabled', False)
        
        if self.enabled:
            self.smtp_server = self.email_config.get('smtp_server')
            self.smtp_port = self.email_config.get('smtp_port', 587)
            self.smtp_user = self.email_config.get('smtp_user')
            self.smtp_password = self.email_config.get('smtp_password')
            self.from_address = self.email_config.get('from_address', self.smtp_user)
            self.to_addresses = self.email_config.get('to_addresses', [])
            self.use_tls = self.email_config.get('use_tls', True)
    
    def send_email(self, subject: str, body_html: str, body_text: str = None) -> bool:
        """Sende E-Mail"""
        if not self.enabled:
            logging.debug("E-Mail-Benachrichtigungen deaktiviert")
            return False
        
        if not self.to_addresses:
            logging.warning("Keine Empfänger-Adressen konfiguriert")
            return False
        
        try:
            # Erstelle Nachricht
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = self.from_address
            msg['To'] = ', '.join(self.to_addresses)
            
            # Text-Version (Fallback)
            if body_text:
                part1 = MIMEText(body_text, 'plain', 'utf-8')
                msg.attach(part1)
            
            # HTML-Version
            part2 = MIMEText(body_html, 'html', 'utf-8')
            msg.attach(part2)
            
            # Sende E-Mail
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                if self.use_tls:
                    server.starttls()
                
                if self.smtp_user and self.smtp_password:
                    server.login(self.smtp_user, self.smtp_password)
                
                server.send_message(msg)
            
            logging.info(f"E-Mail gesendet: {subject}")
            return True
        
        except Exception as e:
            logging.error(f"Fehler beim Senden der E-Mail: {e}")
            return False
    
    def send_error_alert(self, job_name: str, error_message: str, log_excerpt: str = None) -> bool:
        """Sofortige Fehler-Benachrichtigung"""
        subject = f"⚠️ WebDAV Sync Fehler: {job_name}"
        
        html = f"""
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .header {{ background-color: #d32f2f; color: white; padding: 20px; text-align: center; }}
                .content {{ padding: 20px; }}
                .error-box {{ background-color: #ffebee; border-left: 4px solid #d32f2f; padding: 15px; margin: 15px 0; }}
                .log-box {{ background-color: #f5f5f5; border: 1px solid #ddd; padding: 15px; margin: 15px 0; font-family: monospace; font-size: 12px; overflow-x: auto; }}
                .footer {{ background-color: #f5f5f5; padding: 15px; text-align: center; font-size: 12px; color: #666; }}
                .timestamp {{ color: #666; font-size: 14px; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>⚠️ Synchronisationsfehler</h1>
            </div>
            <div class="content">
                <p class="timestamp"><strong>Zeitpunkt:</strong> {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}</p>
                <p><strong>Job:</strong> {job_name}</p>
                
                <div class="error-box">
                    <h3>Fehlermeldung:</h3>
                    <p>{error_message}</p>
                </div>
        """
        
        if log_excerpt:
            html += f"""
                <div class="log-box">
                    <h3>Log-Auszug:</h3>
                    <pre>{log_excerpt}</pre>
                </div>
            """
        
        html += """
                <p><strong>Maßnahmen:</strong></p>
                <ul>
                    <li>Prüfen Sie die vollständige Log-Datei auf dem Server</li>
                    <li>Testen Sie die WebDAV-Verbindung: <code>python3 test_webdav.py</code></li>
                    <li>Überprüfen Sie die Nextcloud-Erreichbarkeit</li>
                    <li>Stellen Sie sicher, dass die Quell- und Ziel-Ordner existieren</li>
                </ul>
            </div>
            <div class="footer">
                <p>WebDAV Sync Automatische Benachrichtigung</p>
            </div>
        </body>
        </html>
        """
        
        text = f"""
WebDAV Sync Fehler

Zeitpunkt: {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}
Job: {job_name}

Fehlermeldung:
{error_message}

Bitte prüfen Sie die Log-Datei auf dem Server für weitere Details.
        """
        
        return self.send_email(subject, html, text)
    
    def send_daily_summary(self, summary_data: Dict) -> bool:
        """Täglicher Zusammenfassungs-Bericht"""
        total_jobs = summary_data.get('total_jobs', 0)
        successful_jobs = summary_data.get('successful_jobs', 0)
        failed_jobs = summary_data.get('failed_jobs', 0)
        total_files_copied = summary_data.get('total_files_copied', 0)
        total_files_deleted = summary_data.get('total_files_deleted', 0)
        job_details = summary_data.get('job_details', [])
        
        subject = f"✅ WebDAV Sync Tagesbericht - {total_files_copied} Dateien synchronisiert"
        
        # Nur senden wenn es Aktivität gab
        if total_files_copied == 0 and total_files_deleted == 0 and failed_jobs == 0:
            logging.info("Keine Aktivität heute - kein Tagesbericht gesendet")
            return False
        
        html = f"""
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .header {{ background-color: #4caf50; color: white; padding: 20px; text-align: center; }}
                .header.has-errors {{ background-color: #ff9800; }}
                .content {{ padding: 20px; }}
                .summary-box {{ background-color: #f1f8e9; border-left: 4px solid #4caf50; padding: 15px; margin: 15px 0; }}
                .summary-box.has-errors {{ background-color: #fff3e0; border-left-color: #ff9800; }}
                .stats {{ display: flex; justify-content: space-around; margin: 20px 0; }}
                .stat-item {{ text-align: center; padding: 15px; background: #f5f5f5; border-radius: 5px; flex: 1; margin: 0 10px; }}
                .stat-number {{ font-size: 32px; font-weight: bold; color: #4caf50; }}
                .stat-number.warning {{ color: #ff9800; }}
                .stat-number.error {{ color: #d32f2f; }}
                .stat-label {{ font-size: 14px; color: #666; margin-top: 5px; }}
                .job-table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
                .job-table th {{ background-color: #e0e0e0; padding: 12px; text-align: left; border-bottom: 2px solid #bdbdbd; }}
                .job-table td {{ padding: 10px; border-bottom: 1px solid #e0e0e0; }}
                .job-table tr:hover {{ background-color: #f5f5f5; }}
                .status-success {{ color: #4caf50; font-weight: bold; }}
                .status-error {{ color: #d32f2f; font-weight: bold; }}
                .footer {{ background-color: #f5f5f5; padding: 15px; text-align: center; font-size: 12px; color: #666; }}
            </style>
        </head>
        <body>
            <div class="header {'has-errors' if failed_jobs > 0 else ''}">
                <h1>{'⚠️' if failed_jobs > 0 else '✅'} WebDAV Sync Tagesbericht</h1>
                <p>{datetime.now().strftime('%d.%m.%Y')}</p>
            </div>
            <div class="content">
                <div class="summary-box {'has-errors' if failed_jobs > 0 else ''}">
                    <h2>Zusammenfassung</h2>
                    <p>Heute wurden <strong>{total_jobs}</strong> Sync-Job(s) ausgeführt.</p>
                </div>
                
                <div class="stats">
                    <div class="stat-item">
                        <div class="stat-number">{successful_jobs}</div>
                        <div class="stat-label">Erfolgreich</div>
                    </div>
                    <div class="stat-item">
                        <div class="stat-number error">{failed_jobs}</div>
                        <div class="stat-label">Fehlgeschlagen</div>
                    </div>
                    <div class="stat-item">
                        <div class="stat-number">{total_files_copied}</div>
                        <div class="stat-label">Dateien kopiert</div>
                    </div>
                    <div class="stat-item">
                        <div class="stat-number warning">{total_files_deleted}</div>
                        <div class="stat-label">Dateien gelöscht</div>
                    </div>
                </div>
        """
        
        if job_details:
            html += """
                <h2>Job-Details</h2>
                <table class="job-table">
                    <thead>
                        <tr>
                            <th>Job</th>
                            <th>Status</th>
                            <th>Kopiert</th>
                            <th>Gelöscht</th>
                            <th>Letzte Ausführung</th>
                        </tr>
                    </thead>
                    <tbody>
            """
            
            for job in job_details:
                status_class = 'status-success' if job.get('success', False) else 'status-error'
                status_text = '✅ Erfolg' if job.get('success', False) else '❌ Fehler'
                
                html += f"""
                        <tr>
                            <td><strong>{job.get('name', 'Unbekannt')}</strong></td>
                            <td class="{status_class}">{status_text}</td>
                            <td>{job.get('files_copied', 0)}</td>
                            <td>{job.get('files_deleted', 0)}</td>
                            <td>{job.get('timestamp', 'N/A')}</td>
                        </tr>
                """
            
            html += """
                    </tbody>
                </table>
            """
        
        html += """
            </div>
            <div class="footer">
                <p>WebDAV Sync Automatischer Tagesbericht</p>
            </div>
        </body>
        </html>
        """
        
        text = f"""
WebDAV Sync Tagesbericht
Datum: {datetime.now().strftime('%d.%m.%Y')}

Zusammenfassung:
- Gesamt Jobs: {total_jobs}
- Erfolgreich: {successful_jobs}
- Fehlgeschlagen: {failed_jobs}
- Dateien kopiert: {total_files_copied}
- Dateien gelöscht: {total_files_deleted}

Job-Details:
"""
        
        for job in job_details:
            status = 'Erfolg' if job.get('success', False) else 'Fehler'
            text += f"\n{job.get('name', 'Unbekannt')}: {status} - {job.get('files_copied', 0)} kopiert, {job.get('files_deleted', 0)} gelöscht"
        
        return self.send_email(subject, html, text)


class SyncReportCollector:
    """Sammelt Sync-Berichte für tägliche Zusammenfassung"""
    
    def __init__(self, report_file: str = '/tmp/webdav_sync_daily_report.json'):
        self.report_file = report_file
    
    def add_sync_result(self, job_name: str, success: bool, files_copied: int, 
                       files_deleted: int, errors: int):
        """Füge Sync-Ergebnis zur Tagessammlung hinzu"""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        # Lade existierende Berichte
        reports = self._load_reports()
        
        # Füge neuen Bericht hinzu
        report = {
            'name': job_name,
            'success': success,
            'files_copied': files_copied,
            'files_deleted': files_deleted,
            'errors': errors,
            'timestamp': timestamp
        }
        
        reports.append(report)
        
        # Speichere aktualisierte Berichte
        self._save_reports(reports)
    
    def get_daily_summary(self) -> Dict:
        """Hole Tageszusammenfassung"""
        reports = self._load_reports()
        
        if not reports:
            return {
                'total_jobs': 0,
                'successful_jobs': 0,
                'failed_jobs': 0,
                'total_files_copied': 0,
                'total_files_deleted': 0,
                'job_details': []
            }
        
        summary = {
            'total_jobs': len(reports),
            'successful_jobs': sum(1 for r in reports if r.get('success', False)),
            'failed_jobs': sum(1 for r in reports if not r.get('success', False)),
            'total_files_copied': sum(r.get('files_copied', 0) for r in reports),
            'total_files_deleted': sum(r.get('files_deleted', 0) for r in reports),
            'job_details': reports
        }
        
        return summary
    
    def clear_reports(self):
        """Lösche alle Berichte (nach Versand des Tagesberichts)"""
        try:
            if os.path.exists(self.report_file):
                os.remove(self.report_file)
        except Exception as e:
            logging.error(f"Fehler beim Löschen der Berichte: {e}")
    
    def _load_reports(self) -> List[Dict]:
        """Lade Berichte aus Datei"""
        if not os.path.exists(self.report_file):
            return []
        
        try:
            with open(self.report_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logging.error(f"Fehler beim Laden der Berichte: {e}")
            return []
    
    def _save_reports(self, reports: List[Dict]):
        """Speichere Berichte in Datei"""
        try:
            with open(self.report_file, 'w', encoding='utf-8') as f:
                json.dump(reports, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logging.error(f"Fehler beim Speichern der Berichte: {e}")
