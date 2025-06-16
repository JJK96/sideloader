import click
from . import find_sideload_opportunities, generate_attack_project, DLL
from dataclasses import asdict
from pathlib import Path
import logging
import json
logging.basicConfig(format="%(message)s", level=logging.INFO)

@click.command()
@click.argument("binary")
@click.option("-o", "--output-dir", default=".")
@click.option("-s", "--skip", is_flag=True, help="Skip analysis steps that are not necessary on a second run")
@click.option("--uuid", default=None, help="UUID to use for the upload")
@click.option("--loaded-libraries", type=click.File('rb'), help="Path to a JSON file containing the loaded libraries")
@click.option("--blacklist-dll", help="Blacklist the following DLs", multiple=True, default=[])
def main(binary, output_dir, skip, uuid, loaded_libraries, blacklist_dll):
    """Automatically find sideload opportunities and generate DLLs"""
    output_dir = Path(output_dir)
    binary = Path(binary)
    if not output_dir.exists():
        output_dir.mkdir(parents=True, exist_ok=True)
    if loaded_libraries:
        loaded_libraries = {name:DLL(name=x['name'], exports=x['exports'], executed_functions=x['executed_functions']) for name, x in json.load(loaded_libraries).items()}
    else:
        loaded_libraries = find_sideload_opportunities(binary, output_dir, skip=skip, id=uuid, blacklist_dlls=blacklist_dll)
        with open(output_dir / "loaded_libraries.json", "w") as f:
            json.dump(loaded_libraries, f, default=asdict)
    for name,dll in loaded_libraries.items():
        print(f"{name}:")
        for func in dll.executed_functions:
            print(f"\t{func}")
    generate_attack_project(output_dir, binary, loaded_libraries)


if __name__ == "__main__":
    main()
