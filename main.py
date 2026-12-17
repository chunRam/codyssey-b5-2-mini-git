"""Mini Git REPL과 정렬 성능 비교의 진입점."""

import shlex
import sys
from pathlib import Path
from random import Random
from time import perf_counter

from algorithms import diff_lines, insertion_sort, merge_sort
from repository import Commit, Repository


HELP = """INIT <user_name>   USER <user_name>   BRANCH <name>   SWITCH <name>
COMMIT <message>   MERGE <branch>     LOG [--sort-by=date|author]
PATH <from> <to>   ANCESTORS <hash>   SEARCH <keyword> | SEARCH --author=<name>
DIFF <file1> <file2>   HELP   EXIT | QUIT
공백이 있는 값은 따옴표로 묶으세요. INIT은 기존 이력을 지웁니다."""


def format_commits(commits: list[Commit]) -> str:
    """UTC 시각과 부모를 포함해 한 줄에 한 커밋씩 표시한다."""
    return "\n".join(
        f"commit {c.hash} | {c.author} | {c.timestamp.isoformat()} | "
        f"parents={','.join(c.parents) or '-'} | {c.message}"
        for c in commits
    ) or "No commits"


def read_lines(filename: str) -> list[str]:
    """시연 입력 또는 DIFF용 로컬 UTF-8 텍스트를 줄 단위로 읽는다."""
    path = Path(filename)
    try:
        if not path.is_file():
            raise ValueError(f"Cannot read file: {filename}")
        return path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeError) as exc:
        raise ValueError(f"Cannot read file: {filename}") from exc


class Session:
    """명령 한 줄을 검증하고 실행한다. None은 종료 신호다."""

    def __init__(self, base_dir: Path = Path(".")):
        self.base_dir = base_dir
        self.repo: Repository | None = None

    def execute(self, line: str) -> str | None:
        """인용 부호와 공백을 해석하고 입력 오류를 출력 문자열로 바꾼다."""
        try:
            parts = shlex.split(line)
        except ValueError:
            return "Invalid args"
        if not parts:
            return ""
        command, args = parts[0].lower(), parts[1:]
        if any(not arg.strip() for arg in args):
            return "Invalid args"
        try:
            return self._dispatch(command, args)
        except ValueError as exc:
            return str(exc)

    def _dispatch(self, command: str, args: list[str]) -> str | None:
        """명령별 인수 개수와 옵션을 검사한 후 저장소에 위임한다."""
        repo = self.repo
        match [command, *args]:
            case ["exit" | "quit"]:
                return None
            case ["help"]:
                return HELP
            case ["init", user]:
                # 같은 REPL에서 재초기화해도 이전 번호를 재사용하지 않는다.
                self.repo = Repository(user, repo.next_id if repo else 1)
                return f"Initialized repository.\nCurrent branch: main\nCurrent user: {user}"
            case ["diff", old, new]:
                before = read_lines(str(self.base_dir / old))
                after = read_lines(str(self.base_dir / new))
                return "\n".join(diff_lines(before, after)) or "No lines"
            case [cmd, *_] if cmd not in {
                "user", "branch", "switch", "commit", "merge", "log",
                "search", "path", "ancestors",
            }:
                return "Invalid args"
            case _ if repo is None:
                return "Not initialized"
            case ["user", user]:
                repo.author = user
                return f"Current user: {user}"
            case ["branch", name]:
                repo.branch(name)
                return f"Created branch: {name}"
            case ["switch", name]:
                repo.switch(name)
                return f"Switched to branch: {name}"
            case ["commit" | "merge", arg]:
                node = repo.commit(arg) if command == "commit" else repo.merge(arg)
                return f"[{repo.head} {node.hash}] {node.message}"
            case ["log"]:
                return format_commits(repo.log())
            case ["log", option] if option.lower().startswith("--sort-by="):
                return format_commits(repo.log(option.split("=", 1)[1].lower()))
            case ["path", start, goal]:
                path = repo.path(start, goal)
                return "Path: " + "->".join(path) if path else "No path"
            case ["ancestors", h]:
                return " ".join(repo.ancestors(h)) or "No ancestors"
            case ["search", query]:
                by_author = query.lower().startswith("--author=")
                if by_author:
                    query = query.split("=", 1)[1]
                    if not query.strip():
                        return "Invalid args"
                elif query.startswith("--"):
                    return "Invalid args"
                hits = repo.search(query, by_author)
                count = f"Found {len(hits)} commit(s)"
                return count + "\n" + format_commits(hits) if hits else count
            case _:
                return "Invalid args"


def benchmark():
    """재현 가능한 같은 입력으로 각 정렬의 평균 실행 시간을 밀리초로 비교한다."""
    rng = Random(52)
    print("n\tmerge(ms)\tinsertion(ms)  (3회 평균)")
    for size in (100, 500, 1000, 2000):
        data = [rng.randrange(size) for _ in range(size)]
        times = []
        results = []
        for algorithm in (merge_sort, insertion_sort):
            start = perf_counter()
            for _ in range(3):
                result = algorithm(data, key=lambda x: x)
            times.append((perf_counter() - start) * 1000 / 3)
            results.append(result)
        if results[0] != results[1] or any(a > b for a, b in zip(result, result[1:])):
            raise RuntimeError("정렬 검증 실패")
        print(f"{size}\t{times[0]:.3f}\t\t{times[1]:.3f}")


def demo():
    """프로젝트 디렉터리를 기준으로 시연 명령과 결과를 나란히 출력한다."""
    script = Path(__file__).with_name("examples") / "demo.txt"
    session = Session(script.parent.parent)
    for line in read_lines(str(script)):
        print(f"mini-git> {line}")
        result = session.execute(line)
        if result is None:
            return
        if result:
            print(result)


def repl():
    """입력 오류가 발생해도 세션을 유지하며 EOF 또는 종료 명령을 기다린다."""
    session = Session()
    while True:
        try:
            line = input("mini-git> ")
        except (EOFError, KeyboardInterrupt):
            print()
            return
        result = session.execute(line)
        if result is None:
            return
        if result:
            print(result)


if __name__ == "__main__":
    if sys.argv[1:] == ["--benchmark"]:
        benchmark()
    elif sys.argv[1:] == ["--demo"]:
        demo()
    elif len(sys.argv) == 1:
        repl()
    else:
        sys.exit("Usage: python main.py [--demo | --benchmark]")
