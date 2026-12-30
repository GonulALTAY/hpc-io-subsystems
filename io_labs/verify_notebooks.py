"""Execute notebook code cells in separate Python namespaces, without Jupyter."""
from pathlib import Path
import json,os
ROOT=Path(__file__).resolve().parents[1]
def verify():
    os.chdir(ROOT)
    for path in sorted((ROOT/'labs').glob('*.ipynb')):
        ns={'__name__':'__main__'};count=0
        nb=json.loads(path.read_text());assert nb['nbformat']==4
        for c in nb['cells']:
            if c['cell_type']=='code':
                exec(compile(''.join(c['source']),str(path),'exec'),ns);count+=1
        print(f'PASS {path.name}: {count} code cells')
if __name__=='__main__':verify()
