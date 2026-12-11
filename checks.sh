#!/usr/bin/env bash
set -euo pipefail
report=static-analysis.md
printf '# Статический анализ и тесты\n\nКоммит `%s` • %s\n' \
  "${GITHUB_SHA:-local}" "$(python --version)" > "$report"

check() {
    local title=$1 rc=0
    shift
    printf '\n## %s\n\n~~~text\n$ %s\n' "$title" "$*" >> "$report"
    "$@" >> "$report" 2>&1 || rc=$?
    printf '\n~~~\n\nКод возврата **%d**\n' "$rc" >> "$report"
    echo "$title — $rc"
    if (( rc != 0 )); then
        cat "$report"
        return "$rc"
    fi
}

check '1. Black' black --check --diff src tests vulture_whitelist.py
check '2. Flake8' flake8 src --extend-ignore=CCR001
check '3. Когнитивная сложность' flake8 src --max-cognitive-complexity=7 --select=CCR001
check '4. Pyrefly' pyrefly check
check '5. Vulture' vulture src tests/test_protocol.py
check '6. Bandit' bandit -r src
check '7. Pytest' pytest -q
check '8. Vulture для тестов' vulture tests vulture_whitelist.py
