import json
from datetime import datetime, timezone

def fetch_new_tasks():
    # Сюда добавляются новые задания в формате с 5 вариантами ответа.
    # Заглушки с 1 вариантом больше не создаются.
    return []

def main():
    try:
        with open("tasks.json", "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception:
        data = {"updated_at": "", "tasks": []}

    existing = [
        t for t in data.get("tasks", [])
        if isinstance(t.get("options"), list) and len(t["options"]) == 5
    ]
    seen_texts = {
        (t.get("sentence") or t.get("question") or "").strip()
        for t in existing
    }

    added = 0
    for task in fetch_new_tasks():
        if not isinstance(task.get("options"), list) or len(task["options"]) != 5:
            continue
        key = (task.get("sentence") or task.get("question") or "").strip()
        if key and key not in seen_texts:
            existing.append(task)
            seen_texts.add(key)
            added += 1

    data["tasks"] = existing
    data["updated_at"] = datetime.now(timezone.utc).isoformat()
    with open("tasks.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"Добавлено новых: {added}. Всего валидных (по 5 вариантов): {len(existing)}")

if __name__ == "__main__":
    main()
