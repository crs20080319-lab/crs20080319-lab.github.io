import os
import json
from datetime import datetime
from pathlib import Path

# 配置：子文件夹名称 -> 对应网页里的 folder ID
FOLDERS = ["daily-life", "output", "textbooks"]
FILES_DIR = Path("files")
OUTPUT_JS = Path("data.js")

# 读取旧的 data.js（如果存在），保留你手动精修过的标题、摘要和标签
existing_map = {}
if OUTPUT_JS.exists():
    raw = OUTPUT_JS.read_text(encoding="utf-8").strip()
    prefix = "const RESOURCES = "
    if raw.startswith(prefix) and raw.endswith(";"):
        try:
            old_list = json.loads(raw[len(prefix):-1])
            for item in old_list:
                existing_map[item["filePath"]] = item
        except Exception:
            pass

resources = []

for folder_id in FOLDERS:
    folder_path = FILES_DIR / folder_id
    if not folder_path.exists():
        folder_path.mkdir(parents=True, exist_ok=True)
        continue

    for file in sorted(folder_path.iterdir()):
        # 跳过子目录、隐藏文件和 Office 临时锁文件 (~$)
        if not file.is_file() or file.name.startswith((".", "~$")):
            continue

        rel_path = f"./files/{folder_id}/{file.name}"

        # 如果这个文件之前已经登记过，直接沿用旧信息（不会覆盖你的英文摘要）
        if rel_path in existing_map:
            item = existing_map[rel_path]
            item["folder"] = folder_id
            resources.append(item)
            continue

        # 新拖进来的文件：自动提取文件名、后缀、修改日期
        ext = file.suffix.lstrip(".").upper() or "FILE"
        clean_title = file.stem.replace("_", " ").replace("-", " ")
        mod_date = datetime.fromtimestamp(file.stat().st_mtime).strftime("%Y-%m-%d")

        resources.append({
            "id": f"{folder_id}-{file.stem}".lower().replace(" ", "-"),
            "folder": folder_id,
            "title": clean_title,
            "subtitle": file.name,
            "type": ext,
            "course": "General",
            "date": mod_date,
            "tags": [ext, folder_id],
            "role": "Author / Collector",
            "summary": f"Archived {ext} resource in {folder_id}.",
            "filePath": rel_path,
            "highlights": [f"File name: {file.name}", f"Last updated: {mod_date}"]
        })

# 写入 data.js
js_content = "const RESOURCES = " + json.dumps(resources, ensure_ascii=False, indent=2) + ";\n"
OUTPUT_JS.write_text(js_content, encoding="utf-8")

print(f"✅ 扫描完成！共索引 {len(resources)} 个文件，已更新 data.js。")
input("按回车键退出...")