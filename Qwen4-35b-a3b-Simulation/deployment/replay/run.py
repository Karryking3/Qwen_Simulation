"""Rebuild all search and validation tables from the supplied numerical samples."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import sys
from common import profiles, ROOT

def run(script,*args):
    subprocess.run([sys.executable,'-B',str(ROOT/script),*map(str,args)],check=True,cwd=ROOT)

if __name__=='__main__':
    run('decode_scan.py')
    with ThreadPoolExecutor(4) as workers:
        list(workers.map(lambda pair:run('prefill.py',*pair),profiles))
    for script in ['pick.py','validate_open.py','joint.py','fit.py','fit_check.py']:
        run(script)
