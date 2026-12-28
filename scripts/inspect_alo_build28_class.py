#!/usr/bin/env python3
from pathlib import Path
p=Path('app/src/main/java/com/alo/app/AloV6.kt')
lines=p.read_text(encoding='utf-8').splitlines()
for first,last in [(390,455),(2140,2335),(2920,3060),(5555,5715),(5715,5765)]:
 print(f'BUILD28_CLASS_WINDOW_{first}_{last}')
 for n in range(first,min(last,len(lines))+1): print(f'{n}: {lines[n-1]}')
