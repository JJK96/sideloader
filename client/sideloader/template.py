import jinja2
import shutil

def template(template_dir, output_dir, data, recreate=True):
    if recreate:
        if output_dir.exists():
            shutil.rmtree(output_dir)
        output_dir.mkdir()
    env = jinja2.Environment()
    for file in template_dir.glob('*'):
        new_file = env.from_string(file.name).render(data)
        try:
            with open(file) as f:
                new_contents = env.from_string(f.read()).render(data)
            with open(output_dir / new_file, 'w') as f:
                f.write(new_contents)
        except UnicodeDecodeError:
            shutil.copy(file, output_dir / new_file)
