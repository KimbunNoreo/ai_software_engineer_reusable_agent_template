from pathlib import Path
import re
import textwrap

ROOT = Path(r"c:/Users/my pc/Desktop/KimbunNoreo-Projects/templates/software_engineer_reusable_agent_template")
EXPORT = ROOT / "export_messages.txt"
TEMPLATE_ROOT = ROOT / "agent_name"

HEADING_RE = re.compile(r"^#{2,3}\s+File\s+(\d+):\s+(.+)$", re.MULTILINE)
FENCE_RE = re.compile(r"```(?:\w+)?\s*\n(.*?)\n```", re.DOTALL)


def extract_code(section_text: str) -> str:
    match = FENCE_RE.search(section_text)
    if match:
        return match.group(1).rstrip() + "\n"
    return section_text.strip() + "\n"


def main() -> None:
    text = EXPORT.read_text(encoding="utf-8")
    sections = []
    for match in HEADING_RE.finditer(text):
        start = match.end()
        next_match = HEADING_RE.search(text, start)
        end = next_match.start() if next_match else len(text)
        sections.append((match.group(1), match.group(2).strip(), text[start:end]))

    log_lines = []
    for idx, (number, rel_path, section_text) in enumerate(sections, 1):
        rel_path = rel_path.replace('\\', '/').strip()
        if not rel_path:
            continue
        dest = TEMPLATE_ROOT / rel_path
        dest.parent.mkdir(parents=True, exist_ok=True)
        content = extract_code(section_text)
        dest.write_text(content, encoding="utf-8")
        status = "Created" if not dest.exists() else "Updated"
        log_lines.append(f"{idx:03d} {rel_path} | Status: {status}")

    log_path = ROOT / "reconstruction_log.md"
    log_path.write_text("# Reconstruction Log\n\n" + "\n".join(log_lines) + "\n", encoding="utf-8")
    print(f"Reconstructed {len(sections)} files into {TEMPLATE_ROOT}")


if __name__ == "__main__":
    main()
