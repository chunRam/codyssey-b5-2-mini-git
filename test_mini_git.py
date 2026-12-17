"""python -m unittest -v 로 실행하는 CLI, 저장소, 알고리즘 회귀 테스트."""

import subprocess
import sys
import unittest
from datetime import datetime, timezone
from itertools import product
from pathlib import Path
from unittest.mock import patch

from algorithms import ancestors, diff_lines, insertion_sort, merge_sort, shortest_path, topological_order
from main import Session
from repository import Repository

HERE = Path(__file__).resolve().parent


class SessionTests(unittest.TestCase):
    """실제 명령 문자열을 통해 입력 처리와 상태 전이를 확인한다."""

    def setUp(self):
        self.session = Session(HERE)
        self.run_line = self.session.execute

    def test_init_and_reset(self):
        self.assertEqual(self.run_line("log"), "Not initialized")
        self.run_line('InIt "연구 팀"')
        repo = self.session.repo
        self.assertEqual((repo.head, repo.author, repo.branches), ("main", "연구 팀", {"main": None}))
        self.assertEqual(self.run_line("LOG"), "No commits")
        self.assertEqual(self.run_line("COMMIT '첫 기록'"), "[main 000001] 첫 기록")
        self.run_line("init Bob")
        self.assertEqual(self.run_line("search 첫"), "Found 0 commit(s)")
        self.assertEqual(self.run_line("commit 새로"), "[main 000002] 새로")

    def test_branch_and_merge(self):
        for line in ("init A", "commit root", "branch fix", "switch fix", "commit child"):
            self.run_line(line)
        repo = self.session.repo
        self.assertEqual(repo.head, "fix")
        self.assertEqual(repo.branches, {"main": "000001", "fix": "000002"})
        self.run_line("switch main")
        self.run_line("commit sibling")
        self.assertEqual(self.run_line("path 000002 000003"), "Path: 000002->000001->000003")
        self.run_line("merge fix")
        self.assertEqual(repo.branches, {"main": "000004", "fix": "000002"})
        self.assertEqual(repo.commits[repo.tip].parents, ("000003", "000002"))
        self.assertEqual(self.run_line("path 000004 000001"), "Path: 000004->000002->000001")
        self.assertEqual(self.run_line("path 000001 000004"), "Path: 000001->000002->000004")
        self.assertEqual(self.run_line("path 000004 000004"), "Path: 000004")
        self.assertCountEqual(self.run_line("ancestors 000004").split(), ["000001", "000002", "000003"])
        self.assertEqual(self.run_line("ancestors 000001"), "No ancestors")
        self.assertIn("000004", self.run_line("search merge"))
        self.assertEqual(self.run_line("search --author=A").splitlines()[0], "Found 4 commit(s)")
        log = self.run_line("log").splitlines()
        self.assertEqual(len(log), 4)
        positions = {line.split()[1]: i for i, line in enumerate(log)}
        for h, parents in repo.parents.items():
            for p in parents:
                self.assertLess(positions[p], positions[h])

    def test_disconnected_and_empty_merge(self):
        self.run_line("init A")
        self.run_line("branch empty")
        self.run_line("commit root")
        self.assertEqual(self.run_line("merge empty"), "Cannot merge empty branch")
        self.run_line("branch twin")
        self.assertEqual(self.run_line("merge twin"), "Cannot merge identical tips")
        self.run_line("switch empty")
        self.run_line("commit other")
        self.assertEqual(self.run_line("path 000001 000002"), "No path")
        self.assertEqual(len(self.run_line("log").splitlines()), 2)

    def test_invalid_commands_do_not_mutate(self):
        self.run_line("init A")
        self.run_line("commit root")
        for line in ('commit "oops', 'commit "  "', "commit two words", "log --sort-by=id",
                     "search --author=", "search --name=A", "path 000001", "exit now",
                     "log --sort-by date", "unknown", 'init ""', "merge", "switch"):
            with self.subTest(line=line):
                self.assertEqual(self.run_line(line), "Invalid args")
        self.assertEqual(self.run_line("branch main"), "Branch already exists: main")
        self.assertEqual(self.run_line("switch Ghost"), "Unknown branch: Ghost")
        self.assertEqual(self.run_line("merge Ghost"), "Unknown branch: Ghost")
        self.assertEqual(self.run_line("ancestors dead"), "Unknown commit: dead")
        self.assertEqual(self.run_line("path 000001 dead"), "Unknown commit: dead")
        self.assertEqual(self.run_line("commit ok"), "[main 000002] ok")
        self.assertEqual(self.run_line("  "), "")
        self.assertIsNone(self.run_line("eXiT"))
        self.assertIsNone(self.run_line("QUIT"))

    def test_search_and_sort_options(self):
        self.run_line('init "Zoe Kim"')
        self.run_line('commit "Add   LOGIN login"')
        self.run_line('user "Amy Lee"')
        self.run_line('commit "login, ADD prelogin"')
        self.assertIn("Found 1 commit(s)", self.run_line("search login"))
        self.assertIn("000001", self.run_line('search "add login"'))
        self.assertIn("000002", self.run_line('search --author="Amy Lee"'))
        self.assertEqual(self.run_line('search --author="amy lee"'), "Found 0 commit(s)")
        self.assertEqual(self.run_line('search "login add"'), "Found 0 commit(s)")
        self.assertTrue(self.run_line("LOG --sort-by=author").startswith("commit 000002"))
        self.assertTrue(self.run_line("LOG --sort-by=date").startswith("commit 000001"))

    def test_diff(self):
        self.assertEqual(self.run_line("diff examples/before.txt examples/after.txt"),
                         "  로그인\n- 카드 결제\n+ 간편 결제\n+ 영수증 발급\n  로그아웃")
        self.assertEqual(self.run_line("diff examples/nonexistent.txt examples/after.txt"),
                         f"Cannot read file: {HERE / 'examples/nonexistent.txt'}")

    def test_demo_mode(self):
        proc = subprocess.run([sys.executable, "-B", str(HERE / "main.py"), "--demo"],
                              cwd=HERE / "examples", text=True, capture_output=True,
                              check=True, timeout=5)
        self.assertIn("mini-git> path 000001 000005\nNo path", proc.stdout)
        self.assertIn("+ 간편 결제", proc.stdout)
        self.assertTrue(proc.stdout.endswith("mini-git> quit\n"))

    def test_repl_demo_and_eof(self):
        demo = (HERE / "examples/demo.txt").read_text(encoding="utf-8")
        for lines in (demo + "commit ignored\n", "init A\ncommit hello\n"):
            proc = subprocess.run([sys.executable, "-B", "main.py"], input=lines, text=True,
                                  cwd=HERE, capture_output=True, check=True, timeout=5)
            self.assertIn("mini-git> ", proc.stdout)
            self.assertEqual(proc.stderr, "")
            self.assertNotIn("ignored", proc.stdout)
            if lines.startswith(demo):
                for expected in ("Path: 000004->000002->000001", "No path", "+ 영수증 발급"):
                    self.assertIn(expected, proc.stdout)
            else:
                self.assertIn("[main 000001] hello", proc.stdout)


class RepositoryTests(unittest.TestCase):
    """검색 후보 제한과 시각 동률 처리처럼 출력만으로 부족한 조건을 검사한다."""

    def test_index_only_looks_up_candidate_hashes(self):
        class CandidatesOnly(dict):
            def __getitem__(self, h):
                if h != "000002":
                    raise AssertionError("후보 밖의 커밋 조회")
                return super().__getitem__(h)

            def __iter__(self):
                raise AssertionError("전체 순회")

            items = keys = values = __iter__

        repo = Repository("A")
        repo.commit("other")
        repo.author = "B"
        hit = repo.commit("Find me FIND")
        repo.commits = CandidatesOnly(repo.commits)
        self.assertEqual(repo.search("FiNd"), [hit])
        self.assertEqual(repo.search("find me"), [hit])
        self.assertEqual(repo.search("B", by_author=True), [hit])
        self.assertEqual(repo.search("missing"), [])

    def test_log_sorts_by_timestamp_even_when_clock_moves_back(self):
        repo = Repository("A")
        early = datetime(2025, 1, 1, tzinfo=timezone.utc)
        late = datetime(2025, 1, 2, tzinfo=timezone.utc)
        with patch("repository.datetime") as clock:
            clock.now.side_effect = [late, early, early]
            nodes = [repo.commit(str(i)) for i in range(3)]
        self.assertEqual(repo.log(), nodes)
        self.assertEqual(repo.log("date"), [nodes[1], nodes[2], nodes[0]])
        self.assertEqual(repo.log("author"), nodes)

    def test_deep_history(self):
        repo = Repository("A")
        for _ in range(1500):
            repo.commit("same")
        self.assertEqual(len(repo.commits), 1500)
        self.assertEqual(len(repo.ancestors(repo.tip)), 1499)
        self.assertEqual(len(repo.path("000001", repo.tip)), 1500)
        self.assertEqual(len(repo.log()), 1500)


class AlgorithmTests(unittest.TestCase):
    """작은 입력을 전수 검사하거나 의도적으로 순서를 섞어 검증한다."""

    def test_topological_order_and_cycle(self):
        self.assertEqual(topological_order({"b": ["a"], "a": []}, {"a": ["b"], "b": []}), ["a", "b"])
        cycle = {"a": ["b"], "b": ["a"]}
        with self.assertRaisesRegex(ValueError, "Cycle detected"):
            topological_order(cycle, cycle)
        self.assertEqual(ancestors("a", cycle), ["b"])

    def test_shortest_path_against_all_simple_paths(self):
        # 노드 4개의 가능한 DAG 64개에서 모든 출발지·목적지 조합을 비교한다.
        nodes = ["c", "a", "d", "b"]
        edges = [(a, b) for i, a in enumerate(nodes) for b in nodes[i + 1:]]
        for mask in range(1 << len(edges)):
            parents = {h: [] for h in nodes}
            children = {h: [] for h in nodes}
            for bit, (p, child) in enumerate(edges):
                if mask & (1 << bit):
                    parents[child].append(p)
                    children[p].append(child)
            for start, goal in product(nodes, repeat=2):
                pending = [[start]]
                best = []
                while pending:
                    path = pending.pop()
                    last = path[-1]
                    if last == goal:
                        if not best or (len(path), "->".join(path)) < (len(best), "->".join(best)):
                            best = path
                    else:
                        for neighbor in parents[last] + children[last]:
                            if neighbor not in path:
                                pending.append(path + [neighbor])
                self.assertEqual(shortest_path(start, goal, parents, children), best, (mask, start, goal))

    def test_both_sorts_stable_without_changing_input(self):
        for size in range(6):
            for keys in product(range(3), repeat=size):
                data = list(enumerate(keys))
                expected = [row for key in range(3) for row in data if row[1] == key]
                for algorithm in (merge_sort, insertion_sort):
                    self.assertEqual(algorithm(data, key=lambda row: row[1]), expected)
                    self.assertEqual(data, list(enumerate(keys)))

    def test_diff_empty_and_repeated_lines(self):
        self.assertEqual(diff_lines([], []), [])
        self.assertEqual(diff_lines(["a"], []), ["- a"])
        self.assertEqual(diff_lines([], ["b"]), ["+ b"])
        self.assertEqual(diff_lines(["a", "b", "a"], ["b", "a"]), ["- a", "  b", "  a"])
