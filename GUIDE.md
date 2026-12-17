# B5-2 · Mini Git

[Codyssey](https://github.com/chunRam/codyssey) / AI·SW 기초 / B5-2

**커밋 그래프 · 경로 탐색 · 정렬**

## 미션 목표

커밋과 부모 커밋의 관계를 그래프로 표현하고 브랜치별 변경 이력을 탐색하는 CLI를 만든다.

- 저장소를 초기화하고 브랜치를 만들거나 전환한 뒤 커밋한다.
- 두 커밋 사이의 최단 경로와 특정 커밋의 조상 목록을 찾는다.
- 메시지와 작성자로 이력을 검색하고 날짜나 작성자 기준으로 정렬한다.

## 시작하기

Python 3.10 이상과 표준 라이브러리만 사용한다. 터미널에서 이 README와 `main.py`가 있는 폴더로 이동한 뒤 실행한다. `python` 명령이 없다면 아래 예시의 `python`을 `python3`로 바꾼다.

```sh
python --version
python main.py
```

`mini-git>`가 나오면 다음 명령을 한 줄씩 입력한다. 프롬프트는 입력하지 않는다.

```text
init "Kim Tae"
commit "First record"
branch feature
switch feature
commit "Add login"
switch main
commit "Add payment"
log
path 000002 000003
ancestors 000002
search login
exit
```

- 새로 실행하면 첫 커밋은 `[main 000001] First record`로 표시된다. `LOG`에는 두 브랜치의 커밋이 모두 나온다.
- 두 번째와 세 번째 커밋은 첫 커밋에서 갈라졌다. 경로는 `Path: 000002->000001->000003`이고 두 번째 커밋의 조상은 `000001`이다.
- **종료하거나 다시 INIT하면 이력이 사라진다.** 파일의 변경 내용을 저장하거나 실제 Git 저장소를 수정하지 않는다. 통신 기능도 없다.

## 시연과 테스트

아래 세 명령은 각각 터미널에서 실행한다. 추가 패키지 설치나 별도 데이터 준비가 필요 없다.

| 명령 | 확인할 내용 |
| --- | --- |
| `python main.py --demo` | [시연 입력](examples/demo.txt)의 명령과 실행 결과를 함께 출력한다. 끝부분에는 의도한 오류 3개가 있다. |
| `python -m unittest -v` | [자동 테스트](test_mini_git.py) 15개가 끝나고 `OK`가 나오는지 본다. |
| `python main.py --benchmark` | 같은 난수 입력에서 병합 정렬과 삽입 정렬의 실행 시간(ms)을 비교한다. |

[평가 시연 안내와 20개 문항 해설](EVALUATION.md)에서 예상 결과, 구현 근거, 시간복잡도와 실제 측정 예를 볼 수 있다.

## 명령어

명령어는 대소문자를 구분하지 않는다. 공백이 있는 인자는 작은따옴표나 큰따옴표로 묶는다. 브랜치 이름과 작성자 이름은 대소문자를 구분한다. 해시는 출력된 전체 문자열을 그대로 입력한다.

| 입력 예 | 동작 |
| --- | --- |
| `INIT "Zoe Kim"` | 빈 저장소를 만들고 현재 브랜치(HEAD)를 main으로 설정한다. |
| `BRANCH fix` | 현재 커밋을 가리키는 브랜치를 만든다. 전환은 별도다. |
| `SWITCH fix` | 이후 커밋을 기록할 브랜치를 바꾼다. |
| `COMMIT "Add Login"` | 현재 브랜치 끝을 부모로 커밋을 만들고 해당 브랜치만 이동한다. |
| `LOG` | 모든 브랜치의 커밋을 부모가 먼저 오도록 한 번씩 표시한다. 시각은 UTC다. |
| `LOG --sort-by=date` | 시각이 이른 순서로 출력한다. |
| `LOG --sort-by=author` | 작성자 이름의 유니코드 순서로 출력한다. 두 정렬 모두 동률이면 생성 순서다. |
| `PATH 000001 000002` | 부모와 자식 양쪽으로 최단 경로를 찾는다. 연결되지 않으면 `No path`를 출력한다. |
| `ANCESTORS 000002` | 자신을 제외한 조상 해시를 중복 없이 출력한다. 루트라면 `No ancestors`가 나온다. |
| `SEARCH login` | 공백으로 나누고 소문자로 바꾼 단어가 일치해야 한다. `Login`은 일치하고 `login,`, `prelogin`은 제외된다. |
| `SEARCH "add login"` | 첫 단어의 후보 중 해당 구문이 연속된 메시지를 찾는다. 단어 사이 공백 개수는 무시한다. |
| `SEARCH --author="Zoe Kim"` | 작성자 이름 전체가 일치하는 커밋을 찾는다. |
| `USER "Amy Lee"` | 작성자별 검색·정렬 시연용 확장이다. 이후 커밋에만 적용된다. |
| `MERGE fix` | 현재와 대상 브랜치 끝을 차례로 부모로 삼는다. 비어 있거나 같은 커밋을 가리키면 거절한다. |
| `DIFF examples/before.txt examples/after.txt` | 작은 UTF-8 텍스트 두 개의 공통 줄은 공백 두 칸, 삭제는 `- `, 추가는 `+ `로 표시한다. |
| `HELP`, `EXIT`, `QUIT` | 도움말을 보거나 종료한다. EOF로도 종료할 수 있다. |

`Invalid args`가 나오면 따옴표, 인수 개수, 옵션의 등호를 확인한다. `Not initialized`가 나오면 먼저 `INIT`을 실행한다. `Unknown branch`와 `Unknown commit`은 이름이나 해시를 찾지 못한 경우다. 오류가 나도 다음 명령을 이어서 입력할 수 있다.

## 코드 읽는 순서

1. [main.py](main.py)의 `Session.execute`가 입력 한 줄을 분리하고 명령과 인수를 확인한다.
2. [repository.py](repository.py)의 `Repository`가 브랜치와 커밋을 관리한다. `Index`가 단어와 작성자별 목록을 만든다.
3. [algorithms.py](algorithms.py)에서 위상 정렬, BFS, DFS, 병합 정렬, 삽입 정렬, 줄 비교를 직접 구현했다. 그래프 전용 라이브러리와 표준 정렬 API를 사용하지 않는다.

---

← [B5-1 Mini Redis](https://github.com/chunRam/codyssey-b5-1-mini-redis)　·　[전체 미션](https://github.com/chunRam/codyssey)　·　[B6-1 카페 주문 데이터베이스](https://github.com/chunRam/codyssey-b6-1-sql) →
