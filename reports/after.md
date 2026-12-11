# Статический анализ и тесты

Коммит `local` • Python 3.12.16

## 1. Black

~~~text
$ black --check --diff src tests vulture_whitelist.py
All done! ✨ 🍰 ✨
18 files would be left unchanged.

~~~

Код возврата **0**

## 2. Flake8

~~~text
$ flake8 src --extend-ignore=CCR001

~~~

Код возврата **0**

## 3. Когнитивная сложность

~~~text
$ flake8 src --max-cognitive-complexity=7 --select=CCR001

~~~

Код возврата **0**

## 4. Pyrefly

~~~text
$ pyrefly check
 INFO Checking project configured at `pyrefly.toml`
 INFO 0 errors

~~~

Код возврата **0**

## 5. Vulture

~~~text
$ vulture src tests/test_protocol.py

~~~

Код возврата **0**

## 6. Bandit

~~~text
$ bandit -r src
[main]	INFO	profile include tests: None
[main]	INFO	profile exclude tests: None
[main]	INFO	cli include tests: None
[main]	INFO	cli exclude tests: None
[main]	INFO	running on Python 3.12.16
Run started:2026-12-11 16:35:20.414352+00:00

Test results:
	No issues identified.

Code scanned:
	Total lines of code: 584
	Total lines skipped (#nosec): 0
	Total potential issues skipped due to specifically being disabled (e.g., #nosec BXXX): 0

Run metrics:
	Total issues (by severity):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 0
	Total issues (by confidence):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 0
Files skipped (0):

~~~

Код возврата **0**

## 7. Pytest

~~~text
$ pytest -q
........................................................................ [ 79%]
...................                                                      [100%]
91 passed in 6.09s

~~~

Код возврата **0**

## 8. Vulture для тестов

~~~text
$ vulture tests vulture_whitelist.py

~~~

Код возврата **0**
