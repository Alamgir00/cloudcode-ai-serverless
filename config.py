import os
from pathlib import Path
for line in Path(__file__).with_name('.env').read_text().splitlines() if Path(__file__).with_name('.env').exists() else []:
    if '=' in line and not line.lstrip().startswith('#'):
        k,v=line.split('=',1); os.environ.setdefault(k.strip(),v.strip().strip('\"\''))
