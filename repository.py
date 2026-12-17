"""세션 내 커밋, 브랜치 포인터, 역색인을 관리한다."""

from dataclasses import dataclass
from datetime import datetime, timezone

from algorithms import ancestors, merge_sort, shortest_path, topological_order


@dataclass(frozen=True)
class Commit:
    """생성 후 부모와 메타데이터를 변경하지 않는 커밋 노드."""

    hash: str
    message: str
    author: str
    timestamp: datetime
    parents: tuple[str, ...]


class Index:
    """토큰과 작성자별로 커밋 해시를 생성 순서로 모은다."""

    def __init__(self):
        self.keywords: dict[str, list[str]] = {}
        self.authors: dict[str, list[str]] = {}

    def add(self, commit: Commit):
        """메시지에서 반복된 단어는 한 번만 등록한다."""
        self.authors.setdefault(commit.author, []).append(commit.hash)
        for token in set(commit.message.lower().split()):
            self.keywords.setdefault(token, []).append(commit.hash)

    def search(self, commits: dict[str, Commit], query: str, by_author: bool) -> list[Commit]:
        """구문 검색은 첫 토큰 후보에 한해 연속된 단어가 맞는지 확인한다."""
        if by_author:
            return [commits[h] for h in self.authors.get(query, [])]
        words = query.lower().split()
        candidates = self.keywords.get(words[0], [])
        if len(words) == 1:
            return [commits[h] for h in candidates]
        phrase = " " + " ".join(words) + " "
        return [
            commits[h] for h in candidates
            if phrase in " " + " ".join(commits[h].message.lower().split()) + " "
        ]


class Repository:
    """HEAD는 브랜치 이름이며 각 브랜치는 끝 커밋 또는 None을 가리킨다."""

    def __init__(self, author: str, first_id: int = 1):
        self.author = author
        self.head = "main"
        self.branches: dict[str, str | None] = {"main": None}
        self.commits: dict[str, Commit] = {}
        self.parents: dict[str, tuple[str, ...]] = {}
        self.children: dict[str, list[str]] = {}
        self.index = Index()
        self.next_id = first_id

    @property
    def tip(self) -> str | None:
        return self.branches[self.head]

    def branch(self, name: str):
        """커밋을 복제하지 않고 현재 끝점만 복사한다."""
        if name in self.branches:
            raise ValueError(f"Branch already exists: {name}")
        self.branches[name] = self.tip

    def _check_branch(self, name: str):
        if name not in self.branches:
            raise ValueError(f"Unknown branch: {name}")

    def switch(self, name: str):
        """존재하는 브랜치로 HEAD를 옮긴다."""
        self._check_branch(name)
        self.head = name

    def commit(self, message: str) -> Commit:
        """첫 커밋은 부모가 없고 이후에는 현재 끝점이 부모가 된다."""
        return self._record(message, (self.tip,) if self.tip else ())

    def merge(self, name: str) -> Commit:
        """현재와 대상의 서로 다른 끝점을 부모로 기록한다."""
        self._check_branch(name)
        other = self.branches[name]
        if self.tip is None or other is None:
            raise ValueError("Cannot merge empty branch")
        if self.tip == other:
            raise ValueError("Cannot merge identical tips")
        return self._record(f"Merge {name} into {self.head}", (self.tip, other))

    def _record(self, message: str, parents: tuple[str, ...]) -> Commit:
        """기존 노드만 부모로 연결하고 자식 목록, 색인, 현재 브랜치를 갱신한다."""
        h = f"{self.next_id:06x}"
        self.next_id += 1
        node = Commit(h, message, self.author, datetime.now(timezone.utc), parents)
        self.commits[h] = node
        self.parents[h] = node.parents
        self.children[h] = []
        for parent in parents:
            self.children[parent].append(h)
        self.index.add(node)
        self.branches[self.head] = h
        return node

    def log(self, order: str | None = None) -> list[Commit]:
        """전체 저장소를 위상 순서 또는 지정된 키의 오름차순으로 반환한다."""
        if order == "date":
            return merge_sort(list(self.commits.values()), key=lambda c: c.timestamp)
        if order == "author":
            return merge_sort(list(self.commits.values()), key=lambda c: c.author)
        if order is not None:
            raise ValueError("Invalid args")
        return [self.commits[h] for h in topological_order(self.parents, self.children)]

    def _check_commits(self, *hashes: str):
        for h in hashes:
            if h not in self.commits:
                raise ValueError(f"Unknown commit: {h}")

    def path(self, start: str, goal: str) -> list[str]:
        """부모와 자식 양쪽으로 이동할 수 있는 최단 경로를 구한다."""
        self._check_commits(start, goal)
        return shortest_path(start, goal, self.parents, self.children)

    def ancestors(self, h: str) -> list[str]:
        """자기 자신을 제외한 모든 조상 해시를 구한다."""
        self._check_commits(h)
        return ancestors(h, self.parents)

    def search(self, query: str, by_author: bool = False) -> list[Commit]:
        """인덱스를 사용해 해당 작성자 또는 단어·구문의 커밋을 찾는다."""
        return self.index.search(self.commits, query, by_author)
