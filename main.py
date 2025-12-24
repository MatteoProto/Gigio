import os
import sys
import json
import requests
import zipfile
import shutil
import subprocess
from pathlib import Path

GITHUB_USER = "MatteoProto"
GITHUB_REPO = "Gigio"
CURRENT_VERSION = "1.0.0"

class AutoUpdater:
    def __init__(self):
        self.api_url = f"https://api.github.com/repos/{GITHUB_USER}/{GITHUB_REPO}/releases/latest"
        self.temp_dir = Path("temp_update")
        
    def get_latest_version(self):
        """Recupera l'ultima versione disponibile su GitHub"""
        try:
            response = requests.get(self.api_url, timeout=10)
            if response.status_code == 200:
                data = response.json()
                return {
                    'version': data['tag_name'].lstrip('v'),
                    'download_url': data['assets'][0]['browser_download_url'] if data['assets'] else None,
                    'release_notes': data['body']
                }
        except Exception as e:
            print(f"Errore nel recupero versione: {e}")
        return None
    
    def compare_versions(self, latest_version):
        """Confronta la versione corrente con quella più recente"""
        current = [int(x) for x in CURRENT_VERSION.split('.')]
        latest = [int(x) for x in latest_version.split('.')]
        return latest > current
    
    def download_update(self, download_url):
        """Scarica l'aggiornamento"""
        try:
            print("Download aggiornamento in corso...")
            response = requests.get(download_url, stream=True, timeout=30)
            
            if response.status_code == 200:
                self.temp_dir.mkdir(exist_ok=True)
                zip_path = self.temp_dir / "update.zip"
                
                with open(zip_path, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        f.write(chunk)
                
                print("Download completato!")
                return zip_path
        except Exception as e:
            print(f"Errore durante il download: {e}")
        return None
    
    def install_update(self, zip_path):
        """Installa l'aggiornamento"""
        try:
            print("Estrazione aggiornamento...")
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(self.temp_dir)
            
            batch_script = self.temp_dir / "update.bat"
            current_exe = sys.executable if getattr(sys, 'frozen', False) else __file__
            
            with open(batch_script, 'w') as f:
                f.write("@echo off\n")
                f.write("echo Aggiornamento in corso...\n")
                f.write("timeout /t 2 /nobreak > nul\n")
                f.write(f"xcopy /s /y /i \"{self.temp_dir}\\*\" \"{Path.cwd()}\"\n")
                f.write(f"del /q \"{self.temp_dir}\\*\"\n")
                f.write(f"rmdir \"{self.temp_dir}\"\n")
                f.write(f"start \"\" \"{current_exe}\"\n")
                f.write("del \"%~f0\"\n")
            
            print("Riavvio per applicare l'aggiornamento...")
            subprocess.Popen([batch_script], shell=True)
            sys.exit(0)
            
        except Exception as e:
            print(f"Errore durante l'installazione: {e}")
            return False
    
    def check_and_update(self):
        """Verifica e applica aggiornamenti se disponibili"""
        print(f"Versione corrente: {CURRENT_VERSION}")
        print("Verifica aggiornamenti...")
        
        latest = self.get_latest_version()
        
        if not latest or not latest['download_url']:
            print("Nessun aggiornamento disponibile o errore nella verifica.")
            return False
        
        if self.compare_versions(latest['version']):
            print(f"\n🎉 Nuova versione disponibile: {latest['version']}")
            print(f"\nNote di rilascio:\n{latest['release_notes']}\n")
            
            choice = input("Vuoi aggiornare ora? (s/n): ").lower()
            if choice == 's':
                zip_path = self.download_update(latest['download_url'])
                if zip_path:
                    self.install_update(zip_path)
                    return True
        else:
            print("✓ Sei già all'ultima versione!")
        
        return False


def main():
    """Funzione principale dell'applicazione"""
    print("=" * 50)
    print("  APP COMPATIBILITÀ DATI")
    print(f"  Versione {CURRENT_VERSION}")
    print("=" * 50)
    print()
    
    # Verifica aggiornamenti
    updater = AutoUpdater()
    
    try:
        updater.check_and_update()
    except Exception as e:
        print(f"Errore nel sistema di aggiornamento: {e}")
    
    print("\n" + "=" * 50)
    print("Applicazione pronta all'uso!")
    print("=" * 50)
    
    print("\n[TODO]")
    
    input("\nPremi INVIO per uscire...")


if __name__ == "__main__":
    main()