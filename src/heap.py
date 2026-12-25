"""Min-Heap دودویی که از صفر پیاده‌سازی شده است."""


class MinHeap:
    def __init__(self):
        self._data = []          # عناصر: (priority, item)

    def __len__(self):
        return len(self._data)

    def push(self, priority, item):
        self._data.append((priority, item))
        self._sift_up(len(self._data) - 1)

    def pop(self):
        """کوچک‌ترین (priority, item) را حذف و برمی‌گرداند."""
        if not self._data:
            raise IndexError("pop from empty heap")
        top = self._data[0]
        last = self._data.pop()
        if self._data:
            self._data[0] = last
            self._sift_down(0)
        return top

    def _sift_up(self, i):
        data = self._data
        entry = data[i]
        while i > 0:
            parent = (i - 1) // 2
            if data[parent][0] <= entry[0]:
                break
            data[i] = data[parent]
            i = parent
        data[i] = entry

    def _sift_down(self, i):
        data = self._data
        n = len(data)
        entry = data[i]
        while True:
            child = 2 * i + 1
            if child >= n:
                break
            if child + 1 < n and data[child + 1][0] < data[child][0]:
                child += 1
            if entry[0] <= data[child][0]:
                break
            data[i] = data[child]
            i = child
        data[i] = entry
