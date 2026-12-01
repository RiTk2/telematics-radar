#!/usr/bin/env python3
"""وكيل تحديث بيانات رادار التليماتكس.

الاستخدام:
  python agent/update.py                      # يبحث بالويب عبر Claude ثم يطبّق التعديلات
  python agent/update.py --patch patch.json   # يطبّق ملف تعديلات جاهز بدون أي API (للاختبار)
  python agent/update.py --dry-run            # يعرض ما كان سيتغير دون كتابة ملفات

القواعد: لا حذف أبدًا. كل تعديل يحفظ نسخة كاملة قديمة في site/history/ ويُسجَّل في changelog.
"""
import argparse, copy, datetime as dt, json, os, re, sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "site" / "data.json"
HIST = ROOT / "site" / "history"
SUMMARY = ROOT / "agent" / "last_run.md"

WEB_SEARCH_TYPE = "web_search_20250305"   # الإصدار الأساسي، يعمل بدون تنفيذ كود
MODEL = os.environ.get("RADAR_MODEL", "claude-sonnet-5-5")
MAX_SEARCHES = int(os.environ.get("RADAR_MAX_SEARCHES", "20"))
MAX_TURNS = int(os.environ.get("RADAR_MAX_TURNS", "10"))
MAX_TOKENS = int(os.environ.get("RADAR_MAX_TOKENS", "12000"))

ENUM = {
    "kind": {"direct", "partial", "supplier"},
    "threat": {"high", "med", "low"},
    "tga": {"listed", "listed2", "claim", "unknown", "operator"},
    "est": {"small", "medium", "large"},
    "impact": {"high", "med", "low"},
}
EN_FIELDS = {"name", "strengths", "why", "tgaNote", "gov", "price", "scale", "newNote", "sector", "note", "title", "summary", "n", "d"}
KEY = {"competitors": "id", "clients": "id", "news": "id", "unverified": "n"}
# الحقول المسموحة: (النوع، مطلوب عند الإضافة)
SCHEMA = {
    "competitors": {
        "id": ("slug", True), "name": ("str", True), "kind": ("kind", True), "threat": ("threat", True),
        "tga": ("tga", True), "tgaNote": ("str", True), "gov": ("str", True), "price": ("str", True),
        "scale": ("str", True), "strengths": ("strs", True), "why": ("str", True), "links": ("links", True),
        "isNew": ("bool", False), "newNote": ("str", False), "en": ("enobj", False),
    },
    "clients": {
        "id": ("slug", True), "name": ("str", True), "vendor": ("str", True), "fleet": ("int", False),
        "est": ("est", False), "sector": ("str", True), "gov": ("str", False), "note": ("str", True),
        "link": ("link", False), "isNew": ("bool", False), "newNote": ("str", False), "en": ("enobj", False),
    },
    "news": {
        "id": ("slug", True), "date": ("date", True), "title": ("str", True), "summary": ("str", True),
        "impact": ("impact", True), "url": ("url", False), "en": ("enobj", False),
    },
    "unverified": {"n": ("str", True), "d": ("str", True), "en": ("enobj", False)},
}
MAX_OPS = 40
MAX_STR = 1200


class PatchError(Exception):
    pass


def host_ok(url, *domains):
    host = (urlparse(url).hostname or "").lower()
    return any(host == d or host.endswith("." + d) for d in domains)


def norm(n):
    return re.sub(r"\s+", " ", str(n)).strip().lower()


def is_url(u):
    try:
        p = urlparse(u)
        return p.scheme in ("http", "https") and bool(p.netloc)
    except Exception:
        return False


def check_value(kind, v, where):
    if kind == "slug":
        if not isinstance(v, str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]{1,48}", v):
            raise PatchError(f"{where}: المعرّف يجب أن يكون إنجليزيًا صغيرًا بشرطات")
    elif kind == "str":
        if not isinstance(v, str) or not v.strip() or len(v) > MAX_STR:
            raise PatchError(f"{where}: نص غير صالح أو طويل")
    elif kind == "strs":
        if not isinstance(v, list) or not v or len(v) > 12 or not all(isinstance(s, str) and 0 < len(s) <= MAX_STR for s in v):
            raise PatchError(f"{where}: قائمة نصوص غير صالحة")
    elif kind == "links":
        if not isinstance(v, list) or len(v) > 8 or not all(isinstance(l, list) and len(l) in (2, 3) and all(isinstance(z, str) for z in l) and is_url(l[1]) for l in v):
            raise PatchError(f"{where}: روابط غير صالحة (كل رابط [عنوان, https://...])")
    elif kind == "link":
        if not (isinstance(v, list) and len(v) in (2, 3) and all(isinstance(z, str) for z in v) and is_url(v[1])):
            raise PatchError(f"{where}: رابط غير صالح")
    elif kind == "url":
        if not is_url(v):
            raise PatchError(f"{where}: رابط غير صالح")
    elif kind == "bool":
        if not isinstance(v, bool):
            raise PatchError(f"{where}: يجب true/false")
    elif kind == "int":
        if not isinstance(v, int) or isinstance(v, bool) or v <= 0 or v > 5_000_000:
            raise PatchError(f"{where}: رقم غير صالح")
    elif kind == "date":
        if not isinstance(v, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", v):
            raise PatchError(f"{where}: تاريخ يجب أن يكون YYYY-MM-DD")
    elif kind == "enobj":
        if not isinstance(v, dict) or not v or len(v) > 12:
            raise PatchError(f"{where}: en يجب كائنًا بحقول الترجمة")
        for f, x in v.items():
            if f not in EN_FIELDS:
                raise PatchError(f"{where}: حقل ترجمة غير مسموح {f!r}")
            check_value("strs" if f == "strengths" else "str", x, f"{where}.{f}")
    elif kind in ENUM:
        if v not in ENUM[kind]:
            raise PatchError(f"{where}: قيمة غير مسموحة {v!r}")


def validate_patch(patch, data):
    """يرجع قائمة عمليات سليمة ومعدّلة، ويرفع PatchError لأي مخالفة."""
    if not isinstance(patch, dict) or not isinstance(patch.get("ops"), list):
        raise PatchError("التعديلات يجب أن تحتوي ops كقائمة")
    ops = patch["ops"]
    if len(ops) > MAX_OPS:
        raise PatchError(f"عدد العمليات {len(ops)} أكثر من الحد {MAX_OPS}")
    seen_new = set()
    new_names = set()
    comp_ids = {c["id"] for c in data.get("competitors", [])}
    for o in ops:
        if isinstance(o, dict) and o.get("op") == "add" and o.get("collection") == "competitors" and isinstance(o.get("item"), dict):
            comp_ids.add(o["item"].get("id"))
    clean = []
    for i, op in enumerate(ops):
        w = f"op#{i + 1}"
        if not isinstance(op, dict):
            raise PatchError(f"{w}: ليست كائنًا")
        kind, col = op.get("op"), op.get("collection")
        if kind not in ("add", "update"):
            raise PatchError(f"{w}: العملية يجب add أو update (الحذف ممنوع)")
        if col not in SCHEMA:
            raise PatchError(f"{w}: مجموعة غير معروفة {col!r}")
        if not isinstance(op.get("reason"), str) or not op["reason"].strip():
            raise PatchError(f"{w}: السبب مطلوب")
        if not is_url(op.get("source_url")):
            raise PatchError(f"{w}: source_url مطلوب ويجب أن يكون رابطًا")
        key = KEY[col]
        existing = {x[key]: x for x in data.get(col, [])}
        if kind == "add":
            item = op.get("item")
            if not isinstance(item, dict):
                raise PatchError(f"{w}: item مطلوب")
            for f, v in item.items():
                if f not in SCHEMA[col]:
                    raise PatchError(f"{w}: حقل غير مسموح {f!r}")
                check_value(SCHEMA[col][f][0], v, f"{w}.{f}")
            for f, (_, req) in SCHEMA[col].items():
                if req and f not in item:
                    raise PatchError(f"{w}: الحقل المطلوب ناقص {f!r}")
            ident = item[key]
            if ident in existing or (col, ident) in seen_new:
                raise PatchError(f"{w}: {ident!r} موجود مسبقًا، استخدم update")
            seen_new.add((col, ident))
            if col in ("competitors", "clients"):
                nm = norm(item["name"])
                if nm in {norm(x["name"]) for x in data.get(col, [])} or (col, nm) in new_names:
                    raise PatchError(f"{w}: الاسم {item['name']!r} موجود مسبقًا، استخدم update")
                new_names.add((col, nm))
            if col == "clients" and item["vendor"] != "none" and item["vendor"] not in comp_ids:
                raise PatchError(f"{w}: vendor {item['vendor']!r} ليس منافسًا موجودًا ولا none")
            if col == "competitors" and item["tga"] in ("listed", "operator") and not host_ok(op["source_url"], "tga.gov.sa", "elm.sa"):
                raise PatchError(f"{w}: حالة الاعتماد listed/operator تتطلب مصدرًا رسميًا من الهيئة أو علم")
            clean.append({"op": "add", "collection": col, "id": ident, "item": item, "reason": op["reason"].strip(), "reason_en": str(op.get("reason_en", ""))[:MAX_STR].strip(), "source_url": op["source_url"]})
        else:
            ident, fields = op.get("id"), op.get("fields")
            if col == "unverified":
                raise PatchError(f"{w}: القائمة غير المؤكدة للإضافة فقط")
            if ident not in existing:
                raise PatchError(f"{w}: العنصر {ident!r} غير موجود")
            if not isinstance(fields, dict) or not fields:
                raise PatchError(f"{w}: fields مطلوب")
            for f, v in fields.items():
                if f == key or f not in SCHEMA[col]:
                    raise PatchError(f"{w}: حقل غير مسموح للتعديل {f!r}")
                check_value(SCHEMA[col][f][0], v, f"{w}.{f}")
            changed = {}
            for f, v in fields.items():
                if f == "en":
                    cur = existing[ident].get("en", {})
                    diff = {k: x for k, x in v.items() if cur.get(k) != x}
                    if diff:
                        changed["en"] = diff
                elif existing[ident].get(f) != v:
                    changed[f] = v
            if not changed:
                continue  # لا تغيير فعلي
            if col == "clients" and "vendor" in changed and changed["vendor"] != "none" and changed["vendor"] not in comp_ids:
                raise PatchError(f"{w}: vendor {changed['vendor']!r} ليس منافسًا موجودًا ولا none")
            if col == "competitors" and changed.get("tga") in ("listed", "operator") and not host_ok(op["source_url"], "tga.gov.sa", "elm.sa"):
                raise PatchError(f"{w}: حالة الاعتماد listed/operator تتطلب مصدرًا رسميًا من الهيئة أو علم")
            clean.append({"op": "update", "collection": col, "id": ident, "fields": changed, "reason": op["reason"].strip(), "reason_en": str(op.get("reason_en", ""))[:MAX_STR].strip(), "source_url": op["source_url"]})
    src = patch.get("sources", [])
    if not isinstance(src, list) or len(src) > 30 or not all(isinstance(s, list) and len(s) in (2, 3) and all(isinstance(z, str) for z in s) and is_url(s[1]) for s in src):
        raise PatchError("sources يجب قائمة [عنوان, رابط]")
    return clean, src


def apply_patch(data, clean, sources, summary, by, today):
    """يرجع نسخة جديدة من البيانات. لا يعدّل الأصل."""
    new = copy.deepcopy(data)
    changes = []
    for op in clean:
        col, ident = op["collection"], op["id"]
        key = KEY[col]
        if op["op"] == "add":
            item = dict(op["item"])
            if col in ("competitors", "clients"):
                item["updatedAt"] = today
            new.setdefault(col, []).append(item)
            changes.append({"op": "add", "collection": col, "id": ident, "reason": op["reason"], "reason_en": op.get("reason_en", ""), "source": op["source_url"]})
        else:
            target = next(x for x in new[col] if x[key] == ident)
            old = {f: target.get(f) for f in op["fields"]}
            for f, v in op["fields"].items():
                if f == "en":
                    target["en"] = {**target.get("en", {}), **v}
                else:
                    target[f] = v
            if col in ("competitors", "clients"):
                target["updatedAt"] = today
            changes.append({"op": "update", "collection": col, "id": ident, "fields": list(op["fields"]), "old": old, "reason": op["reason"], "reason_en": op.get("reason_en", ""), "source": op["source_url"]})
    known = {s[1] for s in new.get("sources", [])}
    for s in sources:
        if s[1] not in known:
            new.setdefault("sources", []).append(s)
            known.add(s[1])
    return new, changes


def run_patch(patch, dry_run=False, by="agent", stamp=None):
    data = json.loads(DATA.read_text(encoding="utf-8"))
    clean, sources = validate_patch(patch, data)
    if not clean and not sources:
        print("لا تغييرات فعلية.")
        SUMMARY.write_text("لا تغييرات جديدة موثّقة في هذا التشغيل.\n", encoding="utf-8")
        return None
    now = dt.datetime.now(dt.timezone.utc)
    today = now.date().isoformat()
    stamp = stamp or now.strftime("%Y-%m-%d-%H%M%S")
    summary = (patch.get("summary") or "تحديث").strip()[:600]
    new, changes = apply_patch(data, clean, sources, summary, by, today)
    snap_rel = f"history/{stamp}.json"
    entry = {"id": stamp, "date": today, "by": by, "mode": "agent" if by == "agent" else "patch", "snapshot": snap_rel, "summary": summary, "summary_en": str(patch.get("summary_en", ""))[:600].strip(), "changes": changes}
    new.setdefault("changelog", []).append(entry)
    new["meta"]["updated"] = today
    new["meta"]["version"] = int(new["meta"].get("version", 1)) + 1
    missing = []
    for op in clean:
        if op["collection"] == "unverified" and "en" not in op.get("item", {}):
            missing.append(f"{op['collection']}/{op['id']}")
        elif op["op"] == "add" and "en" not in op["item"] and op["collection"] != "unverified":
            missing.append(f"{op['collection']}/{op['id']}")
    lines = [f"# {summary}", ""] + [f"- {c['op']} · {c['collection']} · {c['id']} — {c['reason']} ({c['source']})" for c in changes]
    if missing:
        lines += ["", "ترجمة إنجليزية ناقصة (ستظهر بالعربي): " + "، ".join(missing)]
    if dry_run:
        print("\n".join(lines))
        return new
    HIST.mkdir(parents=True, exist_ok=True)
    (ROOT / "site" / snap_rel).write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    DATA.write_text(json.dumps(new, ensure_ascii=False, indent=1), encoding="utf-8")
    SUMMARY.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"\nحُفظت النسخة القديمة في site/{snap_rel}")
    return new


# ---------------- استدعاء Claude ----------------
SUBMIT_TOOL = {
    "name": "submit_patch",
    "description": "سلّم التعديلات النهائية على قاعدة البيانات. استدعِها مرة واحدة في النهاية فقط.",
    "input_schema": {
        "type": "object",
        "properties": {
            "summary": {"type": "string", "description": "ملخص عربي من جملة أو جملتين لما تغيّر ولماذا"},
            "summary_en": {"type": "string", "description": "English version of the summary"},
            "ops": {"type": "array", "items": {"type": "object", "properties": {
                "op": {"type": "string", "enum": ["add", "update"]},
                "collection": {"type": "string", "enum": list(SCHEMA)},
                "id": {"type": "string", "description": "لـ update: معرّف العنصر الموجود (أو n في unverified)"},
                "item": {"type": "object", "description": "لـ add: العنصر الكامل حسب مخطط المجموعة"},
                "fields": {"type": "object", "description": "لـ update: الحقول المتغيرة فقط"},
                "reason": {"type": "string"},
                "reason_en": {"type": "string", "description": "English version of the reason"},
                "source_url": {"type": "string", "description": "رابط الصفحة التي قرأتها وتثبت المعلومة"},
            }, "required": ["op", "collection", "reason", "source_url"]}},
            "sources": {"type": "array", "items": {"type": "array", "items": {"type": "string"}, "minItems": 2, "maxItems": 3}, "description": "مصادر جديدة [عنوان, رابط, English title]"},
        },
        "required": ["summary", "ops"],
    },
}

SYSTEM = """You are the data-update agent for "رادار التليماتكس", a competitor and client intelligence database about Saudi telematics / GPS fleet tracking, written in Arabic (Gulf-friendly, plain).
The owner is building a new company in this space. The database has competitors (strengths, threat level and why, TGA accreditation status, linked government bodies, price offers, size) and clients (which competitor they use or "none", fleet size).

Your job: search the web, find what is NEW or WRONG compared with the current data, and submit a patch with submit_patch. Rules:
1. Only add/update facts you actually read on a page. Put that page in source_url. Never invent numbers, clients, prices or accreditation.
2. Never delete. If something looks outdated, update the field and say why.
3. TGA accreditation: use tga="listed" or "operator" ONLY if the source is tga.gov.sa or elm.sa. Company claims -> "claim". Secondary lists -> "listed2". Otherwise "unknown".
4. Fleet size for clients: use "fleet" (integer) only when a source states a number; otherwise "est" (small<50, medium 50-499, large>=500) with the basis in the note; otherwise leave both out.
5. Mark brand-new companies/clients (appeared since the last update date) with isNew=true and a short newNote in Arabic.
6. Marketing claims (including competitors' blog posts about each other) are claims: label them as such in Arabic text.
7. Prefer few, high-quality changes over many weak ones. If nothing is verifiably new, submit ops=[] with a summary saying so.
8. The site is bilingual. Write every human-readable string in Arabic (same tone as existing entries) AND provide an English translation in an "en" object on each item (competitors: name only if the Arabic name is not already bilingual, strengths, why, tgaNote, gov, price, scale, newNote; clients: name, sector, note, newNote; news: title, summary; unverified: n, d). When you update a text field, update the same key inside "en" too. Also give summary_en on the patch and reason_en on each op. Link labels may carry a third element: [arabic label, url, english label]. ids are lowercase english slugs.
9. Focus areas: new competitors and new entrants, TGA/Wasl rule changes and enforcement news, named clients with fleet sizes (rental, school transport, logistics, government), published prices/offers, partnerships and acquisitions.
Stop searching once you have enough, then call submit_patch exactly once."""


def build_prompt(data, focus):
    slim = {k: data[k] for k in ("competitors", "clients", "unverified", "news")}
    today = dt.date.today().isoformat()
    head = f"Today is {today}. Last data update: {data['meta']['updated']}. Search for changes since then (and fix anything you can prove wrong)."
    if focus:
        head += f"\nExtra focus requested by the owner: {focus}"
    return [{"type": "text", "text": "CURRENT DATABASE (JSON):\n" + json.dumps(slim, ensure_ascii=False, separators=(",", ":")), "cache_control": {"type": "ephemeral"}},
            {"type": "text", "text": head}]


def call_claude(data, focus):
    try:
        import anthropic
    except ImportError:
        sys.exit("ثبّت المكتبة: pip install -r agent/requirements.txt")
    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit("المتغير ANTHROPIC_API_KEY غير موجود.")
    client = anthropic.Anthropic()
    tools = [{"type": WEB_SEARCH_TYPE, "name": "web_search", "max_uses": MAX_SEARCHES,
              "user_location": {"type": "approximate", "country": "SA", "timezone": "Asia/Riyadh"}}, SUBMIT_TOOL]
    messages = [{"role": "user", "content": build_prompt(data, focus)}]
    usage = {"in": 0, "out": 0, "searches": 0}
    for turn in range(MAX_TURNS):
        resp = client.messages.create(model=MODEL, max_tokens=MAX_TOKENS, system=SYSTEM, tools=tools, messages=messages)
        usage["in"] += resp.usage.input_tokens
        usage["out"] += resp.usage.output_tokens
        st = getattr(resp.usage, "server_tool_use", None)
        if st:
            usage["searches"] += getattr(st, "web_search_requests", 0) or 0
        for b in resp.content:
            if b.type == "tool_use" and b.name == "submit_patch":
                print(f"الاستهلاك: {usage}", file=sys.stderr)
                return b.input
        if resp.stop_reason == "max_tokens":
            sys.exit("انقطع الرد بسبب حد الرموز. ارفع RADAR_MAX_TOKENS.")
        messages.append({"role": "assistant", "content": resp.content})
        if resp.stop_reason != "pause_turn":
            messages.append({"role": "user", "content": "انتهِ الآن واستدعِ submit_patch بالنتيجة (ops فارغة إن لم تجد جديدًا موثّقًا)."})
    sys.exit("لم يسلّم الـ agent التعديلات ضمن حد الجولات.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--patch", help="ملف JSON فيه التعديلات (بدون API)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--focus", default=os.environ.get("RADAR_FOCUS", ""))
    a = ap.parse_args()
    try:
        if a.patch:
            patch = json.loads(Path(a.patch).read_text(encoding="utf-8"))
            run_patch(patch, a.dry_run, by="patch")
        else:
            data = json.loads(DATA.read_text(encoding="utf-8"))
            patch = call_claude(data, a.focus)
            run_patch(patch, a.dry_run, by="agent")
    except PatchError as e:
        sys.exit(f"رُفضت التعديلات: {e}")


if __name__ == "__main__":
    main()
