import re
from typing import List

TAG_KEYWORDS = {
    "badanie kliniczne": [r"randomized|randomised|trial|study|cohort|prospective|placebo"],
    "wytyczne": [r"guideline|guidelines|recommendation|wytyczne|ESC|PTK"],
    "przegląd": [r"review|systematic review|meta-analysis|meta analysis|przegląd"],
    "epidemiologia": [r"epidemiolog"],
    "interwencyjna kardiologia": [r"stent|PCI|percutaneous|angioplasty"],
    "chirurgia": [r"surgery|surgical|cardiac surgery|Cardiochirurgia"],
}

def tag_text(text: str) -> List[str]:
    if not text:
        return []
    tags = set()
    t = text.lower()
    for tag, patterns in TAG_KEYWORDS.items():
        for pat in patterns:
            if re.search(pat, t):
                tags.add(tag)
                break
    return list(tags)

def is_guideline(text: str, source: str = "") -> bool:
    t = (text or "").lower()
    if "wytycz" in t or "guideline" in t:
        return True
    if source and ("esc" in source.lower() or "ptk" in source.lower() or "guideline" in source.lower()):
        return True
    return False