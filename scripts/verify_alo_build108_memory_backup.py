from pathlib import Path
import xml.etree.ElementTree as ET

legacy = ET.parse('app/src/main/res/xml/alo_backup_rules.xml').getroot()
extract = ET.parse('app/src/main/res/xml/alo_data_extraction_rules.xml').getroot()
manifest = ET.parse('app/src/main/AndroidManifest.xml').getroot()
app = manifest.find('application')
ns = '{http://schemas.android.com/apk/res/android}'
assert app is not None
assert app.attrib.get(ns+'allowBackup') == 'true'
assert app.attrib.get(ns+'fullBackupContent') == '@xml/alo_backup_rules'
assert app.attrib.get(ns+'dataExtractionRules') == '@xml/alo_data_extraction_rules'
expected = {('sharedpref', 'alo_secrets.xml'), ('sharedpref', 'alo_auth.xml'),
            ('sharedpref', 'alo_auth_secure.xml'), ('sharedpref', 'alo_memory_secure_v1.xml'),
            ('file', 'alo-development-projects/')}
def entries(node):
    return {(x.attrib.get('domain'), x.attrib.get('path')) for x in node.findall('exclude')}
assert expected <= entries(legacy), f'Legacy backup exclusions missing: {expected - entries(legacy)}'
for section_name in ('cloud-backup', 'device-transfer'):
    section = extract.find(section_name)
    assert section is not None
    assert expected <= entries(section), f'{section_name} exclusions missing: {expected - entries(section)}'
gradle = Path('app/build.gradle.kts').read_text(encoding='utf-8')
assert 'applicationId = "com.alo.app"' in gradle
assert 'versionCode = 119' in gradle and 'versionName = "108.0-Memory-Backup-Policy"' in gradle
assert 'alo_memory_secure_v1' in Path('app/src/main/java/com/alo/app/AloHybridMemory.kt').read_text(encoding='utf-8')
print('PASS: manifest backup resource references')
print('PASS: legacy backup excludes encrypted memory and project files')
print('PASS: cloud backup excludes encrypted memory and project files')
print('PASS: device transfer excludes encrypted memory and project files')
print('PASS: Build108 package/version identity')
print('NOTE: signing config is not modified by this patch; certificate is checked by the workflow.')
