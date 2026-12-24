import json
import re
import urllib.request
from datetime import datetime, timezone

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}

def fetch_text(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return resp.read().decode("utf-8", errors="ignore")

def try_fetch_reshuege():
    tasks = []
    # Пример ссылки на список заданий с Решу ЕГЭ (№4 - ударения, можно менять id)
    url = "https://rus-ege.sdamgia.ru/test?theme=222"
    try:
        html = fetch_text(url)
        blocks = re.findall(r'class="pbody"[^>]*>(.*?)</div>', html, flags=re.S)
        for i, raw in enumerate(blocks[:10]):
            clean = re.sub(r"<[^>]+>", " ", raw)
            clean = re.sub(r"\s+", " ", clean).strip()
            if len(clean) < 25:
                continue
            tasks.append({
                "id": f"re_{i}_{int(datetime.now().timestamp())}",
                "category": "norms",
                "task": "Решу ЕГЭ",
                "source": "rus-ege.sdamgia.ru",
                "question": "Проверь себя по заданию с Решу ЕГЭ (сверься с ответом на сайте):",
                "sentence": clean[:500],
                "options": [
                    {
                        "label": "Я решил(а) это задание",
                        "isCorrect": True,
                        "explain": f"Открыть и проверить точный ответ можно по ссылке: {url}"
                    }
                ]
            })
    except Exception as e:
        print("Не удалось загрузить Решу ЕГЭ:", e)
    return tasks

def main():
    try:
        with open("tasks.json", "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception:
        data = {"updated_at": "", "tasks": []}

    existing = data.get("tasks", [])
    seen_texts = {t.get("sentence", "").strip() for t in existing if t.get("sentence")}

    new_tasks = try_fetch_reshuege()
    added = 0

    for task in new_tasks:
        key = task.get("sentence", "").strip()
        if key and key not in seen_texts:
            existing.append(task)
            seen_texts.add(key)
            added += 1

    if added > 0:
        data["tasks"] = existing
        data["updated_at"] = datetime.now(timezone.utc).isoformat()
        with open("tasks.json", "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"Добавлено новых: {added}. Всего в базе: {len(existing)}")
    else:
        print(f"Новых уникальных заданий нет. В базе осталось: {len(existing)}")

if __name__ == "__main__":
    main()
