# Git-practice

name : ksm
date : 20260911

GitHub Actions 실습 저장소입니다.

- `.github/workflows/` 의 개별 yaml: Actions 문법 실습 (context, env, 조건문, job output, issue 자동화 등)
- `orderlab/`: Python CI/CD 실습 프로젝트 **OrderLab** (Ruff · pytest · GitHub Actions · Pages)

---

## OrderLab

주문 금액 계산 → 할인/배송 규칙 → CSV 매출 집계 → 주문 API → 정적 보고서 배포까지
하나의 프로젝트를 5단계로 확장했습니다.

- 배포 보고서: https://gaepodongmin.github.io/Git-practice/
- CI/CD 실행 기록: [Actions → OrderLab CI-CD](../../actions/workflows/ci-cd.yml)

### 프로젝트 구조

```
.github/workflows/ci-cd.yml   # lint → test(matrix) → build → deploy
orderlab/
├── __init__.py
├── pricing.py                # Level 1-2: subtotal, final_total
├── csv_report.py             # Level 3: revenue_from_csv
└── api.py                    # Level 4: create_app (FastAPI)
tests/
├── conftest.py               # sample_csv fixture
├── test_pricing.py
├── test_csv_report.py
├── test_api.py
└── test_report.py
data/sample_orders.csv
generate_report.py            # Level 5: site/index.html 생성
requirements-dev.txt
pyproject.toml
```

### 실행 방법

```powershell
# 1. 가상환경 (Windows PowerShell)
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt

# 2. 코드 품질 검사
ruff check .
ruff format --check .

# 3. 테스트 + 커버리지
python -m pytest -v
python -m pytest --cov=orderlab --cov-report=term-missing

# 4. 정적 보고서 생성 → site/index.html
python generate_report.py

# (선택) API 서버 실행 후 http://127.0.0.1:8000/docs
pip install uvicorn
uvicorn orderlab.api:create_app --factory
```

macOS / Linux 는 `source .venv/bin/activate` 로 활성화합니다.
CI 는 Python 3.14 를 사용합니다.

### 단계별 내용

| Level | 기능 | 테스트 | 자동화 |
|---|---|---|---|
| 1 | `subtotal()` 가격 × 수량, 음수 거부 | 정상 / 0 / 음수 예외 | push 시 Ruff + pytest |
| 2 | `final_total()` 할인 0–100%, 5만원 미만 배송비 3,000원 | 경계값 49,999 / 50,000 / 50,001, `parametrize`, `raises(match=)` | 실패 시 CI 차단 |
| 3 | `revenue_from_csv()` CSV 매출 집계 | `tmp_path`, `sample_csv` fixture, 빈 파일 / 없는 파일 / 숫자 오류 / 열 누락 | coverage.xml artifact 업로드 |
| 4 | 주문 API `POST /orders`, `GET /orders/{id}` | `TestClient` 로 201 / 200 / 404 / 422, 테스트마다 새 앱(상태 격리) | lint / test job 분리, Ubuntu·Windows matrix |
| 5 | `generate_report.py` 정적 HTML 보고서 | 보고서 생성·매출 표시·샘플 데이터 회귀 테스트 | main push + CI 통과 시에만 Pages 배포 |

현재 테스트 30개, 커버리지 100%.

### CI/CD 파이프라인

```
push / PR ─▶ lint ─┐
             test (ubuntu, windows) ─┴─▶ build ─▶ deploy (GitHub Pages)
                                         └ main 브랜치 push 일 때만 실행
```

- **PR, 다른 브랜치**: lint + test 만 실행, 배포하지 않음
- **main push**: lint + test 가 모두 통과해야 build → deploy 실행
- 하나라도 실패하면 build / deploy 는 `skipped`

### 실패 재현과 해결 기록

| 상황 | 커밋 | 결과 |
|---|---|---|
| API 응답 코드를 201 → 200 으로 깨뜨림 | `92d9bba` | test(ubuntu) ❌ `assert 200 == 201`, test(windows) cancelled (matrix fail-fast) |
| 201 로 복구 | `954a328` | lint / test 3개 ✅ → PR #9 병합 |
| 배송비 경계 `<` → `<=` 버그 삽입 (main) | `18220cb` | `test_final_total[50000-1-0-50000]` ❌, **deploy skipped** — 테스트 실패 시 배포 차단 확인 |
| 경계 조건 복구 | `b533793` | 테스트 ✅, 하지만 deploy ❌ (`No artifacts named "github-pages"`) |
| Pages 액션 버전 변경 (v5 → v3/v4) | `fad763f` | 같은 오류 ❌ — 버전 문제가 아님을 확인 |
| 업로드와 배포를 build / deploy job 으로 분리 | `c5aa291` | 배포 ✅, Pages 접속 확인 |
| 사용하지 않는 `import os` 추가 | `74fadcb` | `ruff check` 에서 F401(unused import), I001(import 정렬) 검출 → lint ❌, build / deploy skipped |
| `ruff check . --fix` 후 `ruff format .` 으로 수정 | `7903210` | 로컬에서 `--fix` 만 적용하니 파일 첫 줄 공백이 남아 `ruff format --check` 가 실패 → format 까지 적용해 lint ✅ |

### 배운 점

- Ruff 는 코드 형태(정적 품질), pytest 는 실행 결과(정합성)를 검사한다.
- `ruff check --fix` 와 `ruff format` 은 하는 일이 달라서 CI 에서도 두 검사를 따로 돌린다.
- 경계값 테스트가 없으면 `<` 와 `<=` 의 차이 같은 버그를 놓친다.
- 커버리지 100% 는 모든 줄을 실행했다는 뜻이지, 결과가 맞다는 증명은 아니다.
- matrix 는 기본이 fail-fast 라서 한 OS 가 실패하면 나머지가 취소된다.
- Pages 배포는 artifact 업로드 job 과 deploy job 을 분리해야 안정적으로 동작했다.
