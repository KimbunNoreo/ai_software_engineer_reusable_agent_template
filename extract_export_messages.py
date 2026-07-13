import zipfile, json
from pathlib import Path

root = Path(r'c:/Users/my pc/Desktop/KimbunNoreo-Projects/templates/software_engineer_reusable_agent_template')
archive = root / 'deepseek_data-2026-07-13.zip'
out = root / 'export_messages.txt'

with zipfile.ZipFile(archive) as z:
    data = json.load(z.open('conversations.json'))

conv = data[0]
parts = []
for mid in sorted(conv['mapping'].keys()):
    if mid == 'root':
        continue
    item = conv['mapping'][mid]
    if 'message' not in item:
        continue
    msg = item['message']
    parts.append(f'=== MESSAGE {mid} ===\n')
    parts.append(f"model: {msg.get('model')}\n")
    parts.append(f"inserted_at: {msg.get('inserted_at')}\n")
    for frag in msg.get('fragments', []):
        parts.append(f"-- fragment type={frag.get('type')} --\n")
        content = frag.get('content', '')
        if isinstance(content, str):
            parts.append(content)
        else:
            parts.append(str(content))
        parts.append('\n\n')
    parts.append('\n')

out.write_text(''.join(parts), encoding='utf-8')
print(out)
