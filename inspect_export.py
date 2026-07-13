import zipfile, json, os
from pathlib import Path

root = Path(r'c:\Users\my pc\Desktop\KimbunNoreo-Projects\templates\software_engineer_reusable_agent_template')
archive = root / 'deepseek_data-2026-07-13.zip'
out = root / 'export_messages.txt'

with zipfile.ZipFile(archive) as z:
    data = json.load(z.open('conversations.json'))
conv = data[0]

lines = []
for mid in sorted(conv['mapping'].keys()):
    if mid == 'root':
        continue
    item = conv['mapping'][mid]
    if 'message' not in item:
        continue
    msg = item['message']
    lines.append(f'=== MESSAGE {mid} ===')
    lines.append(f"model: {msg.get('model')}")
    lines.append(f"inserted_at: {msg.get('inserted_at')}")
    for frag in msg.get('fragments', []):
        lines.append(f"-- fragment type={frag.get('type')} --")
        content = frag.get('content', '')
        if isinstance(content, str):
            lines.append(content)
        else:
            lines.append(str(content))
        lines.append('')
    lines.append('')

out.write_text('\n'.join(lines), encoding='utf-8')
print(out)
