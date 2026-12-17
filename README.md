# B5-2 · Mini Git

Mini Git은 브랜치를 만들고 커밋의 부모와 자식을 따라 이력을 탐색하는 터미널 프로그램입니다. 두 커밋을 잇는 가장 짧은 경로를 찾고, 메시지와 작성자로 이력을 검색합니다.

## 실행 방법

Python 3.10 이상이면 됩니다. 다운로드한 ZIP의 압축을 풀고 `main.py`가 있는 폴더에서 터미널을 엽니다.

```bash
python3 main.py
```

`mini-git>`가 보이면 [시연 입력](examples/demo.txt)을 한 줄씩 입력하세요. 1~6번은 실행 결과를 비교하고 7~20번은 구현을 보며 설명합니다. `exit`으로 종료하면 이력이 사라집니다.

명령과 결과를 함께 보려면 `python3 main.py --demo`, 자동 검증은 `python3 -m unittest -v`를 실행하세요. [명령어와 코드 안내](GUIDE.md) · [그래프 탐색과 정렬](algorithms.py) · [저장소와 역색인](repository.py)

## 평가 문항별 바로가기

| 평가 문항 | 하이퍼링크 |
|---|---|
| 1. 초기화 | [입력과 결과](EVALUATION.md#q1) |
| 2. 생성과 전환 | [입력과 결과](EVALUATION.md#q2) |
| 3. 부모 우선 로그 | [입력과 결과](EVALUATION.md#q3) |
| 4. 경로 | [입력과 결과](EVALUATION.md#q4) |
| 5. 조상 | [입력과 결과](EVALUATION.md#q5) |
| 6. 검색과 정렬 | [입력과 결과](EVALUATION.md#q6) |
| 7. 저장소와 HEAD는 무엇을 가리키는가? | [답변](EVALUATION.md#q7) |
| 8. 해시로 어떻게 찾고 중복을 막는가? | [답변](EVALUATION.md#q8) |
| 9. 역색인은 언제 갱신하는가? | [답변](EVALUATION.md#q9) |
| 10. 탐색을 다른 코드에서 어떻게 재사용하는가? | [답변](EVALUATION.md#q10) |
| 11. 주석과 docstring은 어떤 기준으로 썼는가? | [답변](EVALUATION.md#q11) |
| 12. 왜 DAG인가? | [답변](EVALUATION.md#q12) |
| 13. LOG에서 부모를 먼저 출력하는 방법은? | [답변](EVALUATION.md#q13) |
| 14. PATH와 ANCESTORS는 왜 다르게 탐색하는가? | [답변](EVALUATION.md#q14) |
| 15. 정렬 비용과 안정성은? | [답변](EVALUATION.md#q15) |
| 16. 역색인으로 무엇을 절약하는가? | [답변](EVALUATION.md#q16) |
| 17. 커밋 수가 10배가 되면 | [답변](EVALUATION.md#q17) |
| 18. 부모 방향만 허용하면 | [답변](EVALUATION.md#q18) |
| 19. 작성자순과 부모 우선을 동시에 요구하면 | [답변](EVALUATION.md#q19) |
| 20. 난수 해시로 바꾸면 | [답변](EVALUATION.md#q20) |
