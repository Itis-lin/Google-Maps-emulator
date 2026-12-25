from trie import Trie, normalize

t = Trie()
t.insert("پارک", 1)
t.insert("پارکینگ", 2)
t.insert("پل", 3)
print(t.autocomplete("پار"))
print(normalize("كتابخانهٔ مرکزي"))