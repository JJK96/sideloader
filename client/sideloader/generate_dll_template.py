#!/usr/python3

import csv
import pefile
import subprocess
from pathlib import Path
from typing import Dict, List
from .template import template

def get_loaded_dlls(csv_file: str) -> Dict[str, List[str]]:
    results = set()

    with open(csv_file) as f:
        loaded_dlls = csv.reader(f)
        for loaded_dll in loaded_dlls:
            # See if our users folder is present - if so, it's a target DLL
            if any(['\\users\\' in entry.lower() for entry in loaded_dll]):
                dll_path = loaded_dll[4].split('\\')[-1].lower()
                results.add(dll_path)

    return results


def get_dll_exports(binary):
    pe = pefile.PE(binary)
    # List to hold the DLL and function names
    imports = {}

    # Loop through the imported modules
    for entry in pe.DIRECTORY_ENTRY_IMPORT:
        dll_name = entry.dll.decode('utf-8').lower()  # Get the DLL name
        functions = []
        
        # Loop through the functions imported from the DLL
        for func in entry.imports:
            if func.name is None:
                continue
            function_name = func.name.decode('utf-8')  # Get the function name
            functions.append(function_name)

        imports[dll_name] = functions

    return imports

def generate_dll_template(template_name, dll_name, entrypoints, output_dir='.', **extra_data):
    template_dir = Path(__file__).parent.parent / "dll_templates" / template_name
    output_dir = Path(output_dir) / dll_name
    data = {
        "dll_name": Path(dll_name).stem,
        "entrypoints": list(enumerate(entrypoints))
    } | extra_data
    template(template_dir, output_dir, data)

def compile_dll_template(path):
    subprocess.run(["make", "-C", str(path)], check=True)    

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("csv")
    args = parser.parse_args()
    loaded_dlls = get_loaded_dlls(args.csv)

    print(loaded_dlls)
