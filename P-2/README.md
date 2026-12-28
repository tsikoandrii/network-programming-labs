# P-2 · CI з GitHub Actions

Flask API виконує ділення (`/api/divide?a=10&b=4`), обчислює статистику (`/api/stats?v=2&v=4&v=6`) і повідомляє про готовність (`/health`).

## Що показати на захисті

| Запуск GitHub Actions | Результат |
| --- | --- |
| [Успішний запуск у PR](https://github.com/tsikoandrii/network-programming-labs/actions/runs/52392350141) | Усі 11 тестів пройшли, покриття рядків і гілок — 100%. Docker зібрав образ у PR. |
| [Падіння через покриття](https://github.com/tsikoandrii/network-programming-labs/actions/runs/52392237948) | Після додавання маршруту статистики 7 попередніх тестів пройшли. Покриття впало до 63,64%. Крок `Check coverage` створив анотацію, Docker пропущено. |
| [Падіння через тест](https://github.com/tsikoandrii/network-programming-labs/actions/runs/52392599368) | У `test_divide_ok` очікування тимчасово змінили з 2,5 на 3. Упав крок `Run unit tests`, а XML-звіти зберіг артефакт `test-reports`. |

[Workflow](../.github/workflows/ci.yml) запускається для push у `main`, тегів `v*`, PR у `main` і вручну. Job `test` виконує pytest, формує `junit.xml` і `coverage.xml`, виводить таблицю в Job Summary та перевіряє поріг зі змінної `COVERAGE_MIN` (90%). Для злиття в `main` потрібна успішна перевірка `Tests & coverage`. [Демонстраційний PR](https://github.com/tsikoandrii/network-programming-labs/pull/1)

Job `docker` залежить від `test`. Buildx кешує шари та публікує образ у GHCR при push. Коміт у `main` отримує теги `main`, `latest` і `sha-<хеш>`, а git-тег `v1.0.0` — `1.0.0` і `sha-<хеш>`. [Пакет у GHCR](https://github.com/tsikoandrii/network-programming-labs/pkgs/container/network-programming-labs)

## Локальна перевірка

З кореня репозиторію, з Python 3.12 або новішим:

```bash
cd P-2
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pytest --cov --cov-report=term-missing --cov-report=xml --junitxml=junit.xml
python -m coverage report --fail-under=90
```

Запуск релізу з GHCR:

```bash
docker run --rm --platform linux/amd64 -p 127.0.0.1:8000:8000 ghcr.io/tsikoandrii/network-programming-labs:1.0.0
```

В іншому терміналі виконайте `curl http://127.0.0.1:8000/health`. Очікувана відповідь — `{"status":"ok"}`.
