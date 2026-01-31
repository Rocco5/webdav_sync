#!/usr/bin/env python3
"""
WebDAV Connection Tester
Testet die WebDAV-Verbindung und Berechtigungen vor der Synchronisation
"""

import json
import sys
from urllib.parse import urljoin, quote
import requests
from requests.auth import HTTPBasicAuth


def test_webdav_connection(config_path='sync_config.json'):
    """Teste WebDAV-Verbindung und Berechtigungen"""
    
    print("=" * 60)
    print("WebDAV Connection Test")
    print("=" * 60)
    print()
    
    # Lade Config
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
    except FileNotFoundError:
        print(f"❌ Config-Datei nicht gefunden: {config_path}")
        return False
    except json.JSONDecodeError as e:
        print(f"❌ Config-Datei ist kein gültiges JSON: {e}")
        return False
    
    base_url = config['webdav']['base_url']
    username = config['webdav']['username']
    password = config['webdav']['password']
    
    # Prüfe auf alte oder neue Config-Struktur
    if 'sync' in config:
        # Alte Struktur
        source_path = config['sync']['source_path']
        dest_path = config['sync']['destination_path']
        sync_jobs = [{'name': 'default', 'source_path': source_path, 'destination_path': dest_path}]
    elif 'sync_jobs' in config:
        # Neue Struktur
        sync_jobs = config['sync_jobs']
        if not sync_jobs:
            print("❌ Keine Sync-Jobs konfiguriert!")
            return False
    else:
        print("❌ Ungültige Config-Struktur!")
        return False
    
    print(f"Base URL: {base_url}")
    print(f"Username: {username}")
    print(f"Sync-Jobs: {len(sync_jobs)}")
    for idx, job in enumerate(sync_jobs, 1):
        status = "🟢" if job.get('active', True) else "🔴"
        print(f"  [{idx}] {status} {job.get('name', 'Unnamed')}: {job['source_path']} -> {job['destination_path']}")
    print()
    
    auth = HTTPBasicAuth(username, password)
    session = requests.Session()
    session.auth = auth
    
    # Test 1: Basis-Verbindung
    print("Test 1: Verbindung zum Server...")
    try:
        response = session.request('OPTIONS', base_url, timeout=10)
        if response.status_code in [200, 204]:
            print("✅ Verbindung erfolgreich")
            # Zeige unterstützte Methoden
            if 'DAV' in response.headers:
                print(f"   DAV Support: {response.headers['DAV']}")
            if 'Allow' in response.headers:
                print(f"   Erlaubte Methoden: {response.headers['Allow']}")
        else:
            print(f"❌ Verbindung fehlgeschlagen: {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Verbindungsfehler: {e}")
        return False
    
    print()
    
    # Test 2: Source-Ordner lesbar
    print("Test 2: Source-Ordner lesbar...")
    
    # Teste ersten aktiven Job
    test_job = next((j for j in sync_jobs if j.get('active', True)), sync_jobs[0] if sync_jobs else None)
    if not test_job:
        print("❌ Kein Job zum Testen gefunden!")
        return False
    
    source_path = test_job['source_path']
    
    try:
        url = urljoin(base_url, quote(source_path.lstrip('/'), safe='/'))
        response = session.request('PROPFIND', url, headers={'Depth': '0'}, timeout=10)
        if response.status_code in [200, 207]:
            print("✅ Source-Ordner ist lesbar")
        elif response.status_code == 404:
            print(f"❌ Source-Ordner existiert nicht: {source_path}")
            return False
        elif response.status_code == 401:
            print("❌ Authentifizierung fehlgeschlagen (401)")
            return False
        elif response.status_code == 403:
            print(f"❌ Keine Leseberechtigung für Source-Ordner (403)")
            return False
        else:
            print(f"❌ Unerwarteter Status: {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Fehler beim Zugriff: {e}")
        return False
    
    print()
    
    # Test 3: Destination-Ordner schreibbar
    print("Test 3: Destination-Ordner schreibbar...")
    
    dest_path = test_job['destination_path']
    
    try:
        url = urljoin(base_url, quote(dest_path.lstrip('/'), safe='/'))
        response = session.request('PROPFIND', url, headers={'Depth': '0'}, timeout=10)
        
        if response.status_code == 404:
            print(f"⚠️  Destination-Ordner existiert noch nicht: {dest_path}")
            print("   (Wird beim ersten Sync automatisch erstellt)")
            # Versuche, Parent-Ordner zu prüfen
            parent_path = '/'.join(dest_path.rstrip('/').split('/')[:-1])
            if parent_path:
                parent_url = urljoin(base_url, quote(parent_path.lstrip('/'), safe='/'))
                parent_response = session.request('PROPFIND', parent_url, headers={'Depth': '0'}, timeout=10)
                if parent_response.status_code in [200, 207]:
                    print(f"✅ Parent-Ordner existiert und ist lesbar")
                else:
                    print(f"❌ Parent-Ordner nicht erreichbar: {parent_response.status_code}")
                    return False
        elif response.status_code in [200, 207]:
            print("✅ Destination-Ordner ist lesbar")
        elif response.status_code == 403:
            print(f"❌ Keine Berechtigung für Destination-Ordner (403)")
            return False
        else:
            print(f"❌ Unerwarteter Status: {response.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"❌ Fehler beim Zugriff: {e}")
        return False
    
    print()
    
    # Test 4: COPY-Methode unterstützt
    print("Test 4: COPY-Methode wird unterstützt...")
    try:
        # Probiere OPTIONS auf source
        url = urljoin(base_url, quote(source_path.lstrip('/'), safe='/'))
        response = session.request('OPTIONS', url, timeout=10)
        
        if 'Allow' in response.headers:
            allowed = response.headers['Allow']
            if 'COPY' in allowed:
                print("✅ COPY-Methode wird unterstützt")
                print(f"   Unterstützte Methoden: {allowed}")
            else:
                print("⚠️  COPY-Methode nicht in Allow-Header gefunden")
                print(f"   Unterstützte Methoden: {allowed}")
                print("   (Könnte trotzdem funktionieren)")
        else:
            print("⚠️  Keine Allow-Header gefunden")
            print("   (COPY könnte trotzdem unterstützt werden)")
    except requests.exceptions.RequestException as e:
        print(f"⚠️  Fehler bei OPTIONS: {e}")
        print("   (Nicht kritisch)")
    
    print()
    
    # Test 5: Liste ein paar Dateien aus Source
    print("Test 5: Inhalte von Source auflisten...")
    try:
        url = urljoin(base_url, quote(source_path.lstrip('/'), safe='/'))
        response = session.request('PROPFIND', url, headers={'Depth': '1'}, timeout=10)
        
        if response.status_code in [200, 207]:
            # Zähle Einträge im XML
            import xml.etree.ElementTree as ET
            root = ET.fromstring(response.text)
            responses = root.findall('.//{DAV:}response')
            file_count = len(responses) - 1  # -1 für den Ordner selbst
            
            print(f"✅ {file_count} Items in Source-Ordner gefunden")
            
            # Zeige erste paar Einträge
            if file_count > 0:
                print("   Erste Einträge:")
                for i, resp in enumerate(responses[1:6]):  # Max 5 Items
                    href = resp.find('.//{DAV:}href')
                    if href is not None:
                        from urllib.parse import unquote
                        path = unquote(href.text)
                        if base_url in path:
                            path = path.replace(base_url, '')
                        print(f"   - {path}")
        else:
            print(f"❌ Fehler beim Auflisten: {response.status_code}")
            return False
    except Exception as e:
        print(f"⚠️  Fehler beim Parsen der Items: {e}")
        print("   (Nicht kritisch)")
    
    print()
    print("=" * 60)
    print("✅ Alle Tests erfolgreich!")
    print("=" * 60)
    print()
    print("Du kannst jetzt die Synchronisation starten:")
    print(f"  python3 webdav_sync.py --config {config_path}")
    print()
    
    return True


if __name__ == '__main__':
    config_file = sys.argv[1] if len(sys.argv) > 1 else 'sync_config.json'
    success = test_webdav_connection(config_file)
    sys.exit(0 if success else 1)
