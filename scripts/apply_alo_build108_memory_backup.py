from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path('.')

def write_checked(path: str, expected: str, replacement: str) -> None:
    p = ROOT / path
    if not p.is_file():
        raise SystemExit(f'Missing required file: {path}')
    current = p.read_text(encoding='utf-8')
    if current == replacement:
        return
    if current != expected:
        raise SystemExit(f'Unexpected contents in {path}; refusing an unsafe overwrite')
    p.write_text(replacement, encoding='utf-8')

legacy_old = '''<?xml version="1.0" encoding="utf-8"?>
<full-backup-content>
    <exclude domain="sharedpref" path="alo_secrets.xml" />
    <exclude domain="sharedpref" path="alo_auth.xml" />
    <exclude domain="sharedpref" path="alo_auth_secure.xml" />
</full-backup-content>
'''
legacy_new = '''<?xml version="1.0" encoding="utf-8"?>
<full-backup-content>
    <exclude domain="sharedpref" path="alo_secrets.xml" />
    <exclude domain="sharedpref" path="alo_auth.xml" />
    <exclude domain="sharedpref" path="alo_auth_secure.xml" />
    <exclude domain="sharedpref" path="alo_memory_secure_v1.xml" />
    <exclude domain="file" path="alo-development-projects/" />
</full-backup-content>
'''
write_checked('app/src/main/res/xml/alo_backup_rules.xml', legacy_old, legacy_new)

extract_old = '''<?xml version="1.0" encoding="utf-8"?>
<data-extraction-rules>
    <cloud-backup>
        <exclude domain="sharedpref" path="alo_secrets.xml" />
            <exclude domain="sharedpref" path="alo_auth.xml" />
        <exclude domain="sharedpref" path="alo_auth_secure.xml" />
    </cloud-backup>
    <device-transfer>
        <exclude domain="sharedpref" path="alo_secrets.xml" />
            <exclude domain="sharedpref" path="alo_auth.xml" />
        <exclude domain="sharedpref" path="alo_auth_secure.xml" />
    </device-transfer>
</data-extraction-rules>
'''
extract_new = '''<?xml version="1.0" encoding="utf-8"?>
<data-extraction-rules>
    <cloud-backup>
        <exclude domain="sharedpref" path="alo_secrets.xml" />
        <exclude domain="sharedpref" path="alo_auth.xml" />
        <exclude domain="sharedpref" path="alo_auth_secure.xml" />
        <exclude domain="sharedpref" path="alo_memory_secure_v1.xml" />
        <exclude domain="file" path="alo-development-projects/" />
    </cloud-backup>
    <device-transfer>
        <exclude domain="sharedpref" path="alo_secrets.xml" />
        <exclude domain="sharedpref" path="alo_auth.xml" />
        <exclude domain="sharedpref" path="alo_auth_secure.xml" />
        <exclude domain="sharedpref" path="alo_memory_secure_v1.xml" />
        <exclude domain="file" path="alo-development-projects/" />
    </device-transfer>
</data-extraction-rules>
'''
write_checked('app/src/main/res/xml/alo_data_extraction_rules.xml', extract_old, extract_new)

gradle = ROOT / 'app/build.gradle.kts'
s = gradle.read_text(encoding='utf-8')
old = 'versionCode = 118\n    versionName = "107.0-Premium-Experience-Final"'
new = 'versionCode = 119\n    versionName = "108.0-Memory-Backup-Policy"'
if new not in s:
    if s.count(old) != 1:
        raise SystemExit('Unexpected app version metadata; refusing to overwrite')
    gradle.write_text(s.replace(old, new, 1), encoding='utf-8')

print('Build108 memory backup exclusions applied; package and signing configuration preserved.')
