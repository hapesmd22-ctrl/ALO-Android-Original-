#!/usr/bin/env python3
from pathlib import Path
p=Path('app/src/main/java/com/alo/app/AloV6.kt')
lines=p.read_text(encoding='utf-8').splitlines()
for first,last in [(5560,5650),(5651,5755)]:
 print(f'BUILD28_CLASS_WINDOW_{first}_{last}')
 for n in range(first,min(last,len(lines))+1): print(f'{n}: {lines[n-1]}')
