from trie import Trie

def test_basic():
    t = Trie()
    t.insert("پارک ملت", 1)
    t.insert("پارکینگ", 2)
    t.insert("دانشگاه", 3)
    names = [n for n, _ in t.autocomplete("پارک")]
    assert "پارک ملت" in names and "پارکینگ" in names
    assert "دانشگاه" not in names

def test_arabic_letters():
    t = Trie()
    t.insert("كتابخانه", 1)            # ک عربی
    assert t.autocomplete("کتاب") != []    # ک فارسی

def test_empty_and_unknown():
    t = Trie()
    t.insert("پارک", 1)
    assert t.autocomplete("") == []
    assert t.autocomplete("zzz") == []

def test_word_suffix_search():
    t = Trie()
    t.insert("خیابان ولیعصر", 1)
    t.insert("خیابان ولیعصر", 1, key="ولیعصر")
    assert t.autocomplete("ولی") == [("خیابان ولیعصر", 1)]
    assert t.autocomplete("خیابان") == [("خیابان ولیعصر", 1)]
    