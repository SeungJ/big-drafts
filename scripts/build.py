#!/usr/bin/env python3
"""Build the static blog-draft hub index files from posts/<YYYY-MM-DD>/ folders.

Usage:
    python3 scripts/build.py                 # rebuild latest.json, latest.md, posts.json, post.json
    python3 scripts/build.py import DATE DRAFT_DIR ASSETS_DIR
        copy draft.md, tables.json, *-web.png (from DRAFT_DIR) and table-*.png
        (from ASSETS_DIR, if it exists) into posts/DATE/ then rebuild.

No personal data is added here: only the blog draft files placed under posts/.
"""
import json
import re
import shutil
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
POSTS_DIR = ROOT / "posts"
BASE = "https://seungj.github.io/big-drafts"
SITE_TITLE = "블로그 원고 허브"
KST = timezone(timedelta(hours=9))

WRITING_GUIDELINES = {
    "purpose": "네이버 블로그에 원고를 임시저장만 한다. 절대 발행하지 말고 임시저장에서 멈춘다.",
    "title": "post의 title을 띄어쓰기까지 그대로 넣는다. (30~42자 내외)",
    "body": [
        "말투와 내용은 수정하지 말고 준 원고를 그대로 옮긴다.",
        "대괄호 [ ]로 된 소제목은 한 줄 띄우고 굵게(볼드) 또는 소제목 스타일로 구분한다.",
        "문단과 문단 사이는 모바일에서 읽기 편하게 빈 줄로 넉넉히 띄운다.",
        "**굵게** 표시된 핵심 문장·주의사항은 볼드체로 적용한다.",
        "특수문자(✔, ▪, →, ※)는 그대로 유지한다.",
        "Q&A 섹션, 외부 URL 링크는 넣지 말고 추가로 생성하지도 않는다.",
    ],
    "images": "AI 연출 이미지(최대 3장)는 본문의 [사진 N 위치] 또는 [이미지 NN: ...] 표시 자리에 넣고, 바로 아래에 \"AI로 생성한 연출 이미지입니다.\" 캡션을 붙인다. 파일은 images[].url 에서 받는다.",
    "tables": "2026-12-25부터는 표를 사용하지 않는다(과거 글의 tables[].url이 있는 경우에만 표 이미지를 넣는다).",
    "finish": "임시저장이 끝나면 \"임시저장 완료\"라고만 알리고, 본문을 수정하거나 발행하지 않는다.",
}


def import_post(date: str, draft_dir: str, assets_dir: str | None) -> None:
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date):
        raise SystemExit("date must be YYYY-MM-DD")
    ddir = Path(draft_dir)
    adir = Path(assets_dir) if assets_dir else None
    out = POSTS_DIR / date
    out.mkdir(parents=True, exist_ok=True)

    draft = ddir / "draft.md"
    if not draft.exists():
        raise SystemExit(f"missing {draft}")
    shutil.copy2(draft, out / "draft.md")
    if (ddir / "tables.json").exists():
        shutil.copy2(ddir / "tables.json", out / "tables.json")
    for f in sorted(ddir.glob("*-web.png")):
        shutil.copy2(f, out / f.name)
    if adir and adir.exists():
        for f in sorted(adir.glob("table-*.png")):
            shutil.copy2(f, out / f.name)
    print(f"imported {date} -> {out}")


def absolutize_draft(date: str, text: str) -> str:
    prefix = f"{BASE}/posts/{date}/"
    return re.sub(
        r"\]\(([^)/:]+-web\.png)\)",
        lambda m: f"]({prefix}{m.group(1)})",
        text,
    )


def read_post(date: str, with_guidelines: bool = False) -> dict:
    folder = POSTS_DIR / date
    draft_path = folder / "draft.md"
    text = draft_path.read_text(encoding="utf-8")
    text_abs = absolutize_draft(date, text)
    if text_abs != text:
        draft_path.write_text(text_abs, encoding="utf-8")

    lines = text_abs.splitlines()
    title = next((l[2:].strip() for l in lines if l.startswith("# ")), date)

    # image descriptions come from "[이미지 NN: 설명]" or "[사진 N 위치]" + "캡션: ... (설명)"
    marker_desc = {}
    for idx, l in enumerate(lines):
        m = re.match(r"^\[이미지\s*(\d+)\s*:\s*(.+?)\]\s*$", l.strip())
        if m:
            marker_desc[int(m.group(1))] = m.group(2)
            continue
        m2 = re.match(r"^\[사진\s*(\d+)\s*위치\]\s*$", l.strip())
        if m2:
            num = int(m2.group(1))
            desc = ""
            for j in range(idx + 1, min(idx + 4, len(lines))):
                cap = lines[j].strip()
                if cap.startswith("캡션:"):
                    pm = re.search(r"\((.+?)\)\s*$", cap)
                    desc = pm.group(1).strip() if pm else cap.replace("캡션:", "", 1).strip()
                    break
            marker_desc[num] = desc

    images = []
    for i, f in enumerate(sorted(folder.glob("*-web.png")), start=1):
        desc = marker_desc.get(i, "")
        images.append({
            "num": i,
            "file": f.name,
            "url": f"{BASE}/posts/{date}/{f.name}",
            "description": desc,
            "marker": f"[이미지 {i:02d}: {desc}]" if desc else f"[이미지 {i:02d}]",
            "caption": "AI로 생성한 연출 이미지입니다.",
        })

    tables_meta = []
    tjson = folder / "tables.json"
    if tjson.exists():
        tables_meta = json.loads(tjson.read_text(encoding="utf-8"))
    tables = []
    for i, t in enumerate(tables_meta, start=1):
        fname = f"table-{i:02d}.png"
        tables.append({
            "num": i,
            "file": fname,
            "url": f"{BASE}/posts/{date}/{fname}",
            "file_exists": (folder / fname).exists(),
            "title": t.get("title", ""),
            "headers": t.get("headers", []),
            "rows": t.get("rows", []),
        })

    # small landing page so /posts/<date>/ opens the viewer on that date
    (folder / "index.html").write_text(
        "<!DOCTYPE html>\n<html lang=\"ko\"><head><meta charset=\"utf-8\">"
        f"<meta http-equiv=\"refresh\" content=\"0; url=../../#{date}\">"
        f"<title>{date}</title></head><body>"
        f"<p><a href=\"../../#{date}\">글 보기</a> · "
        f"<a href=\"draft.md\">draft.md</a> · <a href=\"post.json\">post.json</a></p>"
        "</body></html>\n",
        encoding="utf-8",
    )

    post = {
        "date": date,
        "title": title,
        "page_url": f"{BASE}/posts/{date}/",
        "draft_md_url": f"{BASE}/posts/{date}/draft.md",
        "post_json_url": f"{BASE}/posts/{date}/post.json",
        "images": images,
        "tables": tables,
        "body_markdown": text_abs,
    }
    if with_guidelines:
        post["latest_md_url"] = f"{BASE}/latest.md"
        post["latest_json_url"] = f"{BASE}/latest.json"
        post["posts_url"] = f"{BASE}/posts.json"
        post["writing_guidelines"] = WRITING_GUIDELINES
        post["bud_note"] = (
            "버드에게는 latest.md(마크다운) 또는 이 latest.json을 주면 된다. "
            "이미지·표는 images[].url, tables[].url 절대 주소에서 받는다."
        )
    return post


def build() -> None:
    dates = sorted([p.name for p in POSTS_DIR.iterdir() if p.is_dir() and re.fullmatch(r"\d{4}-\d{2}-\d{2}", p.name)])
    if not dates:
        raise SystemExit("no posts")
    now = datetime.now(KST).isoformat(timespec="seconds")
    posts = []
    for d in dates:
        p = read_post(d)
        folder = POSTS_DIR / d
        (folder / "post.json").write_text(
            json.dumps(p, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        posts.append({
            "date": d,
            "title": p["title"],
            "page_url": p["page_url"],
            "post_json_url": p["post_json_url"],
            "draft_md_url": p["draft_md_url"],
            "images": len(p["images"]),
            "tables": len(p["tables"]),
        })

    latest_date = dates[-1]
    latest = read_post(latest_date, with_guidelines=True)
    latest_doc = {
        "site": "big-drafts",
        "site_title": SITE_TITLE,
        "site_url": f"{BASE}/",
        "updated_at": now,
        "latest_date": latest_date,
        **latest,
    }
    (ROOT / "latest.json").write_text(
        json.dumps(latest_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (ROOT / "latest.md").write_text(latest["body_markdown"], encoding="utf-8")

    posts_doc = {
        "site_title": SITE_TITLE,
        "site_url": f"{BASE}/",
        "updated_at": now,
        "latest": latest_date,
        "posts": list(reversed(posts)),
    }
    (ROOT / "posts.json").write_text(
        json.dumps(posts_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"built: latest={latest_date}, posts={len(posts)}")


def main() -> None:
    if len(sys.argv) >= 2 and sys.argv[1] == "import":
        if len(sys.argv) < 4:
            raise SystemExit("usage: build.py import DATE DRAFT_DIR [ASSETS_DIR]")
        import_post(sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else None)
        build()
    else:
        build()


if __name__ == "__main__":
    main()
