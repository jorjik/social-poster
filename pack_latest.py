#!/usr/bin/env python3
"""Достаёт свежий пакет постов из вывода крона и ведёт учёт уже поставленных в очередь.

  pack_latest.py latest          # печатает имя файла и текст пакета (от ## Response)
  pack_latest.py mark <file>.md  # помечает пакет как поставленный в очередь Buffer
  pack_latest.py used            # список уже использованных пакетов

Пакет = ~/.hermes/cron/output/1cb5ed4b5133/<YYYY-MM-DD_HH-MM-SS>.md
Учёт в queued_packs.txt: повторный latest по тому же файлу вернёт SKIP.
"""

from __future__ import annotations

import os
import sys

CRON_DIR = "/root/.hermes/cron/output/1cb5ed4b5133"
STATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "queued_packs.txt")


def newest_pack() -> str:
    if not os.path.isdir(CRON_DIR):
        sys.exit(f"Нет каталога крона: {CRON_DIR}")
    files = sorted(f for f in os.listdir(CRON_DIR) if f.endswith(".md"))
    if not files:
        sys.exit("Нет файлов пакета")
    return files[-1]


def used() -> set[str]:
    if not os.path.exists(STATE):
        return set()
    with open(STATE, encoding="utf-8") as fh:
        return {line.strip() for line in fh if line.strip()}


def pack_text(name: str) -> str:
    with open(os.path.join(CRON_DIR, name), encoding="utf-8") as fh:
        body = fh.read()
    marker = "## Response"
    if marker not in body:
        sys.exit(f"В {name} нет раздела {marker}")
    # Файл содержит и промпт (где маркер встречается как шаблон), и сам ответ — берём ПОСЛЕДНИЙ.
    text = body[body.rindex(marker) + len(marker):].strip()
    # Отчёт о доставке вместо текстов: генератор не должен сам ставить посты в очередь.
    reports = ("В очереди: id=", "[scheduled]", "поставлено 3 из 3", "dueAt 20")
    hits = [r for r in reports if r in text]
    if hits:
        sys.exit(
            f"PACK_LOOKS_LIKE_REPORT: {name} содержит отчёт о публикации ({hits[0]}), "
            "а не тексты постов — в очередь не ставлю. Проверь джобу-генератор 1cb5ed4b5133."
        )
    return text


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    cmd = sys.argv[1]

    if cmd == "latest":
        name = newest_pack()
        if name in used():
            print(f"SKIP: {name} уже был в очереди")
            return
        print(f"PACK_FILE: {name}")
        print(pack_text(name))
        return

    if cmd == "mark":
        if len(sys.argv) < 3:
            sys.exit("mark: нужен аргумент — имя файла пакета")
        name = os.path.basename(sys.argv[2])
        if name in used():
            print(f"Уже отмечен: {name}")
            return
        with open(STATE, "a", encoding="utf-8") as fh:
            fh.write(name + "\n")
        print(f"Отмечен: {name}")
        return

    if cmd == "used":
        items = sorted(used())
        print("\n".join(items) if items else "Пусто")
        return

    sys.exit(f"Неизвестная команда: {cmd}")


if __name__ == "__main__":
    main()