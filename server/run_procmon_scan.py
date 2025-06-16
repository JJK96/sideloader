import os
import subprocess
import time
import glob
from pathlib import Path

def run_procmon_scan(path, output_dir=r'C:\Users\Public\Downloads'):
    # Start Procmon monitoring
    procmon = subprocess.Popen([
        r'.\procmon.exe',
        '/accepteula',
        '/loadconfig', f"{path}.pmc",
        '/quiet',
        '/minimized',
        '/runtime', '4'
    ])
    
    # Give it some seconds to get ready
    time.sleep(2)

    # Start the target executable
    app = subprocess.Popen([str(path)], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    
    # Wait until Procmon process finishes
    procmon.wait()

    # Kill target process if necessary
    if app.poll() is None:
        app.terminate()

    log_file = Path(output_dir) / 'log.pml'
    
    # Convert Procmon recording to CSV (This part assumes subprocess for Procmon)
    app = subprocess.run([
        r'.\procmon.exe',
        '/accepteula',
        '/loadconfig', f"{path}.pmc",
        '/quiet',
        '/minimized',
        '/openlog', log_file,
        '/saveapplyfilter',
        '/saveas', f"{path}.csv"
    ])
    
    # Remove raw Procmon recording
    if log_file.exists():
        log_file.unlink()

    return f"{path}.csv"
    
if __name__ == "__main__":
    run_procmon_scan('vlc.exe')
