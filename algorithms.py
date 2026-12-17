"""Mini Git의 정렬, 그래프 탐색, 줄 비교 알고리즘."""

from collections.abc import Callable, Sequence
from typing import TypeVar

T = TypeVar("T")
Edges = dict[str, Sequence[str]]


def merge_sort(items: list[T], key: Callable) -> list[T]:
    """키가 같으면 왼쪽 원소를 먼저 선택하는 안정 병합 정렬."""
    if len(items) < 2:
        return items.copy()
    mid = len(items) // 2
    left = merge_sort(items[:mid], key)
    right = merge_sort(items[mid:], key)
    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        if key(right[j]) < key(left[i]):
            result.append(right[j])
            j += 1
        else:
            result.append(left[i])
            i += 1
    result.extend(left[i:])
    result.extend(right[j:])
    return result


def insertion_sort(items: list[T], key: Callable) -> list[T]:
    """앞쪽의 정렬된 구간에서 더 큰 원소만 오른쪽으로 민다."""
    result = items.copy()
    for i in range(1, len(result)):
        item = result[i]
        value = key(item)
        while i > 0 and value < key(result[i - 1]):
            result[i] = result[i - 1]
            i -= 1
        result[i] = item
    return result


def topological_order(parents: Edges, children: Edges) -> list[str]:
    """Kahn 알고리즘으로 모든 부모가 출력된 커밋만 큐에 넣는다."""
    remaining = {node: len(edges) for node, edges in parents.items()}
    queue = [node for node in remaining if remaining[node] == 0]
    front = 0
    while front < len(queue):
        node = queue[front]
        front += 1
        for child in children[node]:
            remaining[child] -= 1
            if remaining[child] == 0:
                queue.append(child)
    if len(queue) != len(parents):
        raise ValueError("Cycle detected")
    return queue


def ancestors(start: str, parents: Edges) -> list[str]:
    """반복 DFS로 부모만 따라가며 공통 조상을 한 번만 반환한다."""
    stack = [start]
    seen = {start}
    result = []
    while stack:
        node = stack.pop()
        if node != start:
            result.append(node)
        for parent in reversed(parents[node]):
            if parent not in seen:
                seen.add(parent)
                stack.append(parent)
    return result


def shortest_path(start: str, goal: str, parents: Edges, children: Edges) -> list[str]:
    """목적지부터 무방향 BFS 후 거리가 줄어드는 사전순 첫 경로를 복원한다."""
    def neighbors(node):
        yield from parents[node]
        yield from children[node]

    distance = {goal: 0}
    queue = [goal]
    front = 0
    while front < len(queue) and start not in distance:
        node = queue[front]
        front += 1
        for other in neighbors(node):
            if other not in distance:
                distance[other] = distance[node] + 1
                queue.append(other)
    if start not in distance:
        return []

    path = [start]
    while path[-1] != goal:
        node = path[-1]
        best = None
        for other in neighbors(node):
            if distance.get(other) == distance[node] - 1:
                # 접두사가 같은 가변 길이 해시도 경로 구분자까지 비교한다.
                if best is None or other + "->" < best + "->":
                    best = other
        assert best is not None  # 도달 가능한 노드는 거리가 1 작은 이웃이 있다.
        path.append(best)
    return path


def diff_lines(old: list[str], new: list[str]) -> list[str]:
    """최장 공통 부분 수열(LCS) 길이 표를 따라 공통·삭제·추가 줄을 복원한다."""
    m, n = len(old), len(new)
    lengths = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(m - 1, -1, -1):
        for j in range(n - 1, -1, -1):
            if old[i] == new[j]:
                lengths[i][j] = 1 + lengths[i + 1][j + 1]
            else:
                lengths[i][j] = max(lengths[i + 1][j], lengths[i][j + 1])

    result = []
    i = j = 0
    while i < m and j < n:
        if old[i] == new[j]:
            result.append("  " + old[i])
            i += 1
            j += 1
        elif lengths[i + 1][j] >= lengths[i][j + 1]:
            result.append("- " + old[i])
            i += 1
        else:
            result.append("+ " + new[j])
            j += 1
    result.extend("- " + line for line in old[i:])
    result.extend("+ " + line for line in new[j:])
    return result
