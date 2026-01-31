#!/usr/bin/env python3
"""
Test-Script für job-spezifische Filter
Zeigt wie verschiedene Jobs verschiedene Filter anwenden
"""

import json

# Beispiel-Config
config = {
    "filters": {
        "exclude": [
            "*.tmp",
            ".DS_Store",
            "Thumbs.db"
        ]
    },
    "sync_jobs": [
        {
            "name": "Dokumente",
            "exclude": [
                "~$*",
                "*.lnk"
            ]
        },
        {
            "name": "Fotos",
            "exclude": [
                "*.CR2",
                "*.NEF",
                "*.ARW"
            ]
        },
        {
            "name": "Projekte",
            "exclude": [
                "node_modules",
                ".git",
                "build/*",
                "*.pyc"
            ]
        }
    ]
}

# Simuliere Filter-Anwendung
def get_combined_filters(job, global_filters):
    """Kombiniere job-spezifische und globale Filter"""
    job_filters = job.get('exclude', [])
    return job_filters + global_filters

# Teste verschiedene Dateien gegen verschiedene Jobs
test_files = [
    "/Dokumente/report.pdf",      # OK überall
    "/Dokumente/test.tmp",         # Ausgeschlossen (global)
    "/Dokumente/~$report.docx",    # Ausgeschlossen nur bei Dokumente (job)
    "/Fotos/IMG_1234.jpg",         # OK überall
    "/Fotos/IMG_1234.CR2",         # Ausgeschlossen nur bei Fotos (job)
    "/Fotos/.DS_Store",            # Ausgeschlossen (global)
    "/Projekte/main.py",           # OK überall
    "/Projekte/test.pyc",          # Ausgeschlossen nur bei Projekte (job)
    "/Projekte/node_modules/lib",  # Ausgeschlossen nur bei Projekte (job)
]

print("=" * 80)
print("Job-spezifische Filter - Demo")
print("=" * 80)
print()

global_filters = config['filters']['exclude']
print(f"Globale Filter: {', '.join(global_filters)}")
print()

for job in config['sync_jobs']:
    job_name = job['name']
    combined_filters = get_combined_filters(job, global_filters)
    
    print(f"\n{'─' * 80}")
    print(f"Job: {job_name}")
    print(f"{'─' * 80}")
    print(f"Job-Filter:   {', '.join(job.get('exclude', ['keine']))}")
    print(f"Gesamt:       {len(combined_filters)} Filter-Patterns")
    print()
    
    # Zeige relevante Test-Dateien für diesen Job
    print("Dateien-Test:")
    for file_path in test_files:
        # Einfacher Pattern-Check (vereinfacht)
        excluded = False
        matched_pattern = None
        
        for pattern in combined_filters:
            # Sehr vereinfachter Wildcard-Match
            if pattern.endswith('*'):
                prefix = pattern[:-1]
                if prefix in file_path:
                    excluded = True
                    matched_pattern = pattern
                    break
            elif pattern in file_path or file_path.endswith(pattern):
                excluded = True
                matched_pattern = pattern
                break
        
        status = "❌ Ausgeschlossen" if excluded else "✅ Synchronisiert"
        reason = f" ({matched_pattern})" if excluded else ""
        
        # Nur relevante Dateien für Job anzeigen
        if job_name == "Dokumente" and "/Dokumente/" in file_path:
            print(f"  {status:20} {file_path:40} {reason}")
        elif job_name == "Fotos" and "/Fotos/" in file_path:
            print(f"  {status:20} {file_path:40} {reason}")
        elif job_name == "Projekte" and "/Projekte/" in file_path:
            print(f"  {status:20} {file_path:40} {reason}")

print()
print("=" * 80)
print("Vorteile:")
print("  ✅ Dokumente-Job ignoriert keine Fotos (*.CR2 nur bei Fotos)")
print("  ✅ Fotos-Job ignoriert keine Office-Temp (~$* nur bei Dokumente)")
print("  ✅ Projekte-Job ignoriert node_modules (andere Jobs nicht)")
print("  ✅ Alle Jobs ignorieren *.tmp und .DS_Store (global)")
print("=" * 80)
