import re
from collections import deque

_DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "0123456789" * 2)


def normalize(s: str) -> str:
    s = s.translate(_DIGITS)
    s = s.replace("ي", "ی").replace("ك", "ک").replace("ة", "ه").replace("ـ", "")
    s = s.replace("\u200c", " ")                       # نیم‌فاصله
    s = re.sub(r"[\u064B-\u065F]", "", s)              # اعراب
    return " ".join(s.lower().split())


class _TNode:
    __slots__ = ("children", "entries")

    def __init__(self):
        self.children = {}
        self.entries = []        # [(نام اصلی, node_id)]



class Trie:
    def __init__(self):
        self.root = _TNode()
        self.count = 0

    def insert(self, name: str, node_id, key: str = None) -> None:
        """name: نامی که به کاربر نشان داده می‌شود.
        key: متنی که در درخت ذخیره می‌شود (پیش‌فرض خود name).
        با key می‌توان یک نام را از وسطش هم پیدا کرد؛ مثلاً «ولیعصر» برای «خیابان ولیعصر».
        """
        k = normalize(name if key is None else key)
        if not k:
            return
        cur = self.root
        for ch in k:
            cur = cur.children.setdefault(ch, _TNode())
        cur.entries.append((name, node_id))
        self.count += 1

    def autocomplete(self, prefix: str, k: int = 10):
        key = normalize(prefix)
        if not key or k <= 0:
            return []
        cur = self.root
        for ch in key:
            cur = cur.children.get(ch)
            if cur is None:
                return []
        out, seen, queue = [], set(), deque([cur])     # BFS: نام‌های کوتاه‌تر اول
        while queue and len(out) < k:
            node = queue.popleft()
            for entry in node.entries:
                if len(out) >= k:
                    break
                if entry not in seen:                  # یک نام با چند کلید، یک بار می‌آید
                    seen.add(entry)
                    out.append(entry)
            queue.extend(node.children[c] for c in sorted(node.children))
        return out