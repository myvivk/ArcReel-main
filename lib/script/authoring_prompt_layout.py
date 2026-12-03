"""视觉编写结果的文本布局与唯一场景引用规范化。"""

import re
from collections.abc import Sequence


def normalize_authoring_layout(text: str, scenes: Sequence[str]) -> str:
    lines = text.splitlines()
    visual_index = next((index for index, line in enumerate(lines) if line.startswith("视觉：")), None)
    if visual_index is None:
        return text
    camera_lines = [line.removeprefix("镜头：").strip() for line in lines[:visual_index] if line.startswith("镜头：")]
    if camera_lines:
        lines[visual_index] += " " + " ".join(camera_lines)
    names = list(dict.fromkeys(name for name in scenes if name.strip()))
    if len(names) == 1 and f"@[{names[0]}]" not in text:
        lines[visual_index] = f"视觉：@[{names[0]}]。" + lines[visual_index].removeprefix("视觉：")
    result: list[str] = []
    for index, line in enumerate(lines):
        if index < visual_index and line.startswith("镜头："):
            continue
        timing = re.fullmatch(r"[【\[]?\s*(\d+(?:\.\d+)?)\s*[-—–～]\s*(\d+(?:\.\d+)?)\s*秒[】\]]?[:：]?", line.strip())
        result.append(f"{timing.group(1)}-{timing.group(2)}秒：" if timing else line)
    formatted: list[str] = []
    pending_time = ""
    visual_index = None
    for line in result:
        if re.fullmatch(r"\d+(?:\.\d+)?-\d+(?:\.\d+)?秒：", line):
            if pending_time:
                formatted.append(pending_time)
            pending_time = line
            visual_index = None
        elif line.startswith("视觉："):
            formatted.append(pending_time + line)
            pending_time = ""
            visual_index = len(formatted) - 1
        elif line.startswith("动作：") and visual_index is not None:
            formatted[visual_index] += line
        else:
            if pending_time:
                formatted.append(pending_time)
                pending_time = ""
            formatted.append(line)
    if pending_time:
        formatted.append(pending_time)
    return "\n".join(formatted)
