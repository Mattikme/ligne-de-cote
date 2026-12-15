"""Synchroniser la page autonome avec les données contrôlées."""
import json
from pathlib import Path
data=json.loads(Path('etude.json').read_text())
assert len(data['sport'])==306 and len(data['turf'])+len(data['skipped'])==90
assert len(set(x[0] for x in data['turf']))==len(data['turf'])
page=Path('journal.html')
html=page.read_text()
prefix,rest=html.split('/*DATA*/')
_,suffix=rest.split('/*END*/')
page.write_text(prefix+'/*DATA*/'+json.dumps(data,ensure_ascii=False).replace('<',r'\u003c')+'/*END*/'+suffix)
