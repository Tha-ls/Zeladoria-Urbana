from pathlib import Path
import re
import shutil

root = Path(__file__).resolve().parent
html = root / 'templates' / 'index.html'
assets = [root / 'static' / 'zeladoria-ux.css', root / 'static' / 'zeladoria-ux.js']
if not html.is_file() or not all(p.is_file() for p in assets):
    raise SystemExit('Execute na raiz do projeto. Confira templates/index.html e a pasta static.')
original = html.read_text(encoding='utf-8-sig')
# Compatibility guard for the tested Flask prototype. Refuse unknown variants.
required = ['id="a4"', 'id="siteMyRequestsList"', 'id="siteProfile"', 'id="appTrackingDetail"', 'function refreshData(', 'function renderSiteRequests(', 'function refreshCurrentAppTracking(', 'function ownRequests(', 'function saveAdminRequest(', 'function activateMode(', 'function renderLists(']
missing = [s for s in required if s not in original]
if missing:
    raise SystemExit('HTML diferente da versao esperada. Nenhum HTML alterado. Faltam: ' + ', '.join(missing))
if not re.search(r'</head\s*>', original, re.I) or not re.search(r'</body\s*>', original, re.I):
    raise SystemExit('HTML incompleto. Nenhum HTML alterado.')
if 'id="zeladoria-ux-css"' in original and 'id="zeladoria-ux-js"' in original:
    print('Redesign ja aplicado. Arquivos CSS e JS atualizados.')
else:
    # Keep backup outside the project and do not overwrite an earlier backup.
    backup = root.parent / (root.name + '-index-antes-redesign.bak')
    if not backup.exists():
        shutil.copy2(html, backup)
    text = original
    if 'id="zeladoria-ux-css"' not in text:
        text = re.sub(r'</head\s*>', '<link rel="stylesheet" id="zeladoria-ux-css" href="/static/zeladoria-ux.css?v=1">\n</head>', text, count=1, flags=re.I)
    if 'id="zeladoria-ux-js"' not in text:
        text = re.sub(r'</body\s*>', '<script id="zeladoria-ux-js" src="/static/zeladoria-ux.js?v=1"></script>\n</body>', text, count=1, flags=re.I)
    html.write_text(text, encoding='utf-8')
    print('Redesign aplicado com sucesso! Backend e banco preservados.')
    print('Backup:', backup)
