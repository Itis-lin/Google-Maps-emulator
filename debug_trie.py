import inspect
import trie
from trie import Trie, normalize

print("file     :", trie.__file__)
print("signature:", inspect.signature(Trie.insert))

t = Trie()
t.insert("خیابان ولیعصر", 1)
t.insert("خیابان ولیعصر", 1, key="ولیعصر")

print("ولی     ->", t.autocomplete("ولی"))
print("خیابان  ->", t.autocomplete("خیابان"))
print("normalize ->", repr(normalize("ولی")))
print("codepoints->", [hex(ord(c)) for c in "ولی"])