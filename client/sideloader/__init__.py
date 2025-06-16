import requests
import uuid
import subprocess
import shutil
from .config import settings
from pathlib import Path
from .generate_dll_template import get_loaded_dlls, get_dll_exports, generate_dll_template, compile_dll_template
from .template import template
import logging
from urllib.parse import urlencode
from typing import List
from dataclasses import dataclass, field
from collections import OrderedDict

class SideloaderServer:
    url = settings("server_url")

    def upload_files(self, files_to_upload: List[Path], binary=None, uuid=None):
        logging.info(f"Uploading {[str(x) for x in files_to_upload]}")
        params = {}
        if binary:
            params['binary'] = binary
        if uuid:
            params['uuid'] = str(uuid)
        url = self.url + "/upload"
        if params:
             url += "?" + urlencode(params)

        files = {}
        try:
            for file in files_to_upload:
                f = open(file, 'rb')
                files[file.name] = f
            resp = requests.post(url, files=files, allow_redirects=False)
        finally:
            for f in files.values():
                f.close()
        resp.raise_for_status()
        return resp.json()

    def get_file(self, path):
        resp = requests.get(f"{self.url}/{path}")
        resp.raise_for_status()
        return resp.content

def download_csv_file(server: SideloaderServer, csv_file, files):
        for file in files:
            if file.endswith('.csv'):
                csv_content = server.get_file(file)
                break

        # Writing CSV file
        with open(csv_file, 'wb') as f:
            f.write(csv_content)

        logging.info(f"Wrote CSV file to {csv_file}")

@dataclass
class DLL:
    name:str
    exports:List[str]
    executed_functions: List[str] = field(default_factory=list)


def analyze_output_file(output_file, dll_to_entrypoint):
    loaded_libraries = OrderedDict()
    for line in output_file.decode('utf-8').splitlines():
        lib_name, _, func = line.partition('.')
        lib = loaded_libraries.get(lib_name, DLL(name=lib_name, exports=dll_to_entrypoint[lib_name + '.dll']))
        lib.executed_functions.append(func)
        loaded_libraries[lib_name] = lib
    return loaded_libraries


def find_sideload_opportunities(binary, output_dir, skip=False, id=None, blacklist_dlls=[]):
    output_dir = Path(output_dir)
    binary = Path(binary)
    server = SideloaderServer()
    csv_file = output_dir / (binary.name + '.csv')
    id_file = output_dir / "uuid.txt"

    if not id:
        if id_file.exists():
            with open(id_file, "r") as f:
                id = f.read().strip()
                id = uuid.UUID(id)
        else:
            id = uuid.uuid4()
            with open(id_file, "w") as f:
                f.write(str(id))

    logging.info(f"Using UUID: {id}")
    upload_dir = Path("uploads") / str(id)

    if not skip or not csv_file.exists():
        files = server.upload_files([binary], uuid=id)
        download_csv_file(server, csv_file, files)
        
    # Get all DLLs with their entry points
    dll_to_entrypoint = get_dll_exports(binary)

    log_file = output_dir / "output.txt"
    if not skip or not log_file.exists():
        old_loaded_dlls = set()
        while True:
            loaded_dlls = get_loaded_dlls(csv_file)
            logging.info(f"Loaded DLLs: {loaded_dlls}")
            if loaded_dlls == old_loaded_dlls:
                logging.info("No new DLLs found, exiting")
                break
            old_loaded_dlls = loaded_dlls


            files = []
            for dll_name in loaded_dlls:
                if dll_name in blacklist_dlls:
                    logging.info(f"Skipping {dll_name} as it is blacklisted")
                    continue
                if dll_name not in dll_to_entrypoint:
                    logging.info(f"Skipping {dll_name} as it is not in the import table of the binary")
                    continue
                entrypoints = dll_to_entrypoint.get(dll_name, [])
                s = [f"""\
        Found sideloadable DLL: {dll_name}

        This DLL contains the following entrypoints:
        """] + ['\t'+entrypoint for entrypoint in entrypoints]
                logging.info('\n'.join(s))
                generate_dll_template("find_hijack", dll_name, entrypoints, output_dir=output_dir, uuid=str(id))
                logging.info(f"Wrote DLL template to {output_dir / dll_name}")
                compile_dll_template(output_dir / dll_name)
                files.append(output_dir / dll_name / dll_name)
                
        files = server.upload_files(files, binary=Path(binary).name, uuid=id)
        download_csv_file(server, csv_file, files)
        output_file = server.get_file(upload_dir / "output.txt")
        with open(log_file, "wb") as f:
            f.write(output_file)
    else:
        with open(log_file, "rb") as f:
            output_file = f.read()
    loaded_libraries = analyze_output_file(output_file, dll_to_entrypoint)
    if not loaded_libraries:
        logging.info("No sideload opportunities found, exiting")
        return
    for dll, funcs in loaded_libraries.items():
        if funcs:
            return loaded_libraries
    return None

def generate_attack_project(output_dir, binary: Path, loaded_libraries):
    project_dir = output_dir / "attack_project"
    template_dir = Path(__file__).parent.parent / "attack_project_template"
    if project_dir.exists():
        shutil.rmtree(project_dir)
    project_dir.mkdir(exist_ok=True, parents=True)
    # Copy the binary
    shutil.copy(binary, project_dir / binary.name)
    used_libraries = []
    for name, dll in loaded_libraries.items():
        name = name + ".dll"
        used_libraries.append(name)
        if dll.executed_functions == ['DllMain']:
            generate_dll_template("nop", name, dll.exports, output_dir=project_dir)
            logging.info(f"Wrote nop DLL template to {project_dir / name}")
        else:
            generate_dll_template("exploit", name, dll.exports, output_dir=project_dir)
            logging.info(f"Wrote exploit DLL template to {project_dir / name}")
    template(template_dir, project_dir, {
        "used_libraries": used_libraries,
        "binary": binary.name
    }, recreate=False)
    subprocess.run(["make", "-C", str(project_dir)], check=True)    
    

