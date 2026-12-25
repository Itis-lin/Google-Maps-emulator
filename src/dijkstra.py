"""الگوریتم Dijkstra با توقف زودهنگام."""
from .heap import MinHeap


def reconstruct_path(parent, start, goal):
    path = [goal]
    while path[-1] != start:
        path.append(parent[path[-1]])
    path.reverse()
    return path


def best_first_search(graph, start, goal, heuristic):
    """هسته‌ی مشترک Dijkstra و A*.

    خروجی: (path, cost, visited_count)
    اگر مسیری نباشد: ([], inf, visited_count)
    """
    dist = {start: 0.0}
    parent = {}
    visited = set()
    heap = MinHeap()
    heap.push(heuristic(start), start)

    while len(heap):
        _, node = heap.pop()
        if node in visited:      # نسخه‌ی قدیمی در heap
            continue
        visited.add(node)

        if node == goal:
            return reconstruct_path(parent, start, goal), dist[goal], len(visited)

        for neighbor, weight in graph.neighbors(node):
            if neighbor in visited:
                continue
            new_dist = dist[node] + weight
            if new_dist < dist.get(neighbor, float("inf")):
                dist[neighbor] = new_dist
                parent[neighbor] = node
                heap.push(new_dist + heuristic(neighbor), neighbor)

    return [], float("inf"), len(visited)


def dijkstra(graph, start, goal):
    return best_first_search(graph, start, goal, lambda node: 0.0)
