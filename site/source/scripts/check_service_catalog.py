#!/usr/bin/env python3
"""Audit published service data against the supplied workbook and built HTML.

The workbook argument is the read-only, cell-addressed JSON extraction. It is
optional so the structural and site checks remain usable after scratch expires.
No build, source rewrite, network access or form submission is performed.
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys
from urllib.parse import parse_qs, unquote, urljoin, urlparse


ROOT = Path(__file__).resolve().parents[1]
CATALOG_FILES = (
    "catalog-consulting.json", "catalog-creative.json", "catalog-ai-dx.json",
)
EXPECTED_ROWS = {
    "コンサルサマリ": set(range(3, 26)),
    "クリエイティブ サマリ": set(range(3, 21)),
    "AI導入 サマリ": set(range(3, 14)),
    "DX・システム サマリ": set(range(3, 16)),
}
EXPECTED_AREAS = {"consulting", "marketing", "creative", "ai-transformation"}
EXPECTED_SOURCE_AREAS = {
    "コンサルサマリ": "consulting",
    "クリエイティブ サマリ": "creative",
    "AI導入 サマリ": "ai-transformation",
    "DX・システム サマリ": "ai-transformation",
}
# These are source-only pricing assumptions, never visitor-facing copy.
INTERNAL_PHRASES = (
    "コンサルタントの人月単価", "自社の原価", "国内相場の範囲内",
    "大手戦略ファームは", "個人コンサルタントは", "割引の例",
    "中規模コンサルティング会社(独立系ブティックファーム)",
)
PUNCTUATION = str.maketrans({
    "＋": "+", "／": "/", "（": "(", "）": ")", "：": ":",
    "％": "%", "，": ",", "．": ".", "－": "-", "～": "〜",
})


def normalized(value: str) -> str:
    """Only normalize punctuation width; never discard units or price clauses."""
    return value.translate(PUNCTUATION)


def require(condition: bool, message: str, errors: list[str]) -> None:
    if not condition:
        errors.append(message)


def load_catalogs(errors: list[str]) -> list[dict]:
    records = []
    for filename in CATALOG_FILES:
        path = ROOT / "content" / filename
        try:
            catalog = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            errors.append(f"Cannot read {path}: {exc}")
            continue
        groups = catalog.get("groups", [])
        require(bool(groups), f"{filename}: no service groups", errors)
        for group in groups:
            for item in group.get("products", []):
                records.append({"area": catalog.get("area"), "product": item, "file": filename})

    ids = [r["product"].get("id") for r in records]
    for key, count in Counter(ids).items():
        require(count == 1, f"Product ID appears {count} times: {key!r}", errors)
    source_rows = Counter()
    for record in records:
        p = record["product"]
        key = p.get("id", "(missing ID)")
        require(isinstance(key, str) and bool(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", key)), f"Invalid product ID: {key!r}", errors)
        for field in ("name", "promise", "description", "audience", "duration"):
            require(isinstance(p.get(field), str) and bool(p[field].strip()), f"{key}: missing {field}", errors)
        source = p.get("source", {})
        sheet, row = source.get("sheet"), source.get("row")
        source_rows[(sheet, row)] += 1
        require(sheet in EXPECTED_ROWS and row in EXPECTED_ROWS.get(sheet, set()), f"{key}: unexpected source row {sheet!r}!{row}", errors)
        require(source.get("range") == f"B{row}:H{row}", f"{key}: source range does not identify its summary row", errors)
        require(record["area"] == EXPECTED_SOURCE_AREAS.get(sheet), f"{key}: wrong business area for source sheet", errors)
        price = p.get("price", {})
        require(price.get("tax") == "税別", f"{key}: price must be explicitly tax-exclusive", errors)
        require(price.get("kind") == "reference", f"{key}: workbook prices must remain reference prices", errors)
        require(bool(price.get("display")) and bool(price.get("unit")), f"{key}: incomplete price/unit", errors)
        public_copy = json.dumps({k: v for k, v in p.items() if k != "source"}, ensure_ascii=False)
        for phrase in INTERNAL_PHRASES:
            require(normalized(phrase) not in normalized(public_copy), f"{key}: internal workbook note leaked into public data ({phrase})", errors)
    expected = {(sheet, row) for sheet, rows in EXPECTED_ROWS.items() for row in rows}
    actual = set(source_rows)
    for sheet, row in sorted(expected - actual):
        errors.append(f"Missing summary product: {sheet}!B{row}:H{row}")
    for source, count in source_rows.items():
        require(count == 1, f"Source row appears {count} times: {source}", errors)
    require(len(records) == len(expected), f"Expected {len(expected)} paid summary products, found {len(records)}", errors)
    return records


def audit_source(path: Path, records: list[dict], errors: list[str]) -> None:
    try:
        workbook = json.loads(path.read_text(encoding="utf-8"))
        sheets = {s["name"]: s for s in workbook["sheets"]}
    except (OSError, ValueError, KeyError) as exc:
        errors.append(f"Cannot read workbook extraction {path}: {exc}")
        return
    for record in records:
        p = record["product"]
        source = p["source"]
        sheet, row = source["sheet"], source["row"]
        if sheet not in sheets:
            errors.append(f"Workbook extraction is missing {sheet}")
            continue
        source_cells = {c["cell"]: c["value"] for r in sheets[sheet]["rows"] for c in r["cells"]}
        for field, col in (("price", "F"), ("duration", "G")):
            expected = source_cells.get(f"{col}{row}")
            actual = p["price"]["display"] if field == "price" else p["duration"]
            require(isinstance(expected, str), f"{sheet}!{col}{row}: source value missing", errors)
            if isinstance(expected, str):
                require(normalized(actual) == normalized(expected), f"{p['id']}: {field} differs from {sheet}!{col}{row}: {actual!r} != {expected!r}", errors)
        require("税別" in source_cells.get("F1", ""), f"{sheet}!F1: source price tax basis is not tax-exclusive", errors)


def audit_site(dist: Path, records: list[dict], errors: list[str]) -> dict:
    try:
        from lxml import html
    except ImportError:
        errors.append("HTML checks require the existing lxml dependency; use the project Python runtime.")
        return {}
    documents = {}
    for path in dist.rglob("*.html"):
        if path.name.startswith("__qa"):
            continue
        documents[path.resolve()] = html.parse(str(path))
    require(bool(documents), f"No built HTML found in {dist}; build first", errors)
    contact_path = (dist / "contact" / "index.html").resolve()
    contact = documents.get(contact_path)
    require(contact is not None, "Built contact page is missing", errors)
    options = {}
    if contact is not None:
        values = contact.xpath('//input[@name="business"]/@value')
        require(set(values) - {"general"} == EXPECTED_AREAS, f"Contact business choices must preserve the four merged areas: {values}", errors)
        for option in contact.xpath('//select[@name="service"]/descendant::option[@value]'):
            value = option.get("value")
            if not value:
                continue
            require(value not in options, f"Duplicate contact service option: {value}", errors)
            options[value] = option.get("data-business")
        for record in records:
            p = record["product"]
            value = "local-search" if p["id"] == "chikara-meo" else p["id"]
            area = "marketing" if p["id"] == "chikara-meo" else record["area"]
            require(options.get(value) == area, f"{p['id']}: contact option {value!r} must select business {area!r}; got {options.get(value)!r}", errors)

    def resolve_document(path: str):
        target = dist / unquote(path).lstrip("/")
        if target.suffix == "":
            target = target / "index.html"
        return target.resolve()

    link_count = 0
    contact_values = set()
    for path, document in documents.items():
        relative = path.relative_to(dist.resolve())
        route = "/" + relative.as_posix()
        if route.endswith("index.html"):
            route = route[:-10]
        text = " ".join(document.xpath('//body//text()[not(ancestor::script) and not(ancestor::style)]'))
        for phrase in INTERNAL_PHRASES:
            require(normalized(phrase) not in normalized(text), f"{relative}: source-only pricing note is visible ({phrase})", errors)
        relevant_ids = document.xpath('//@id[starts-with(., "product-") or starts-with(., "plan-")]')
        for key, count in Counter(relevant_ids).items():
            require(count == 1, f"{relative}: duplicate price/product anchor {key}", errors)
        for link in document.xpath('//a[@href]'):
            href = link.get("href")
            parsed = urlparse(urljoin("https://catalog-check.invalid" + route, href))
            if parsed.netloc != "catalog-check.invalid":
                continue
            if parsed.path.rstrip("/") == "/contact":
                service = parse_qs(parsed.query).get("service", [None])[0]
                if service:
                    contact_values.add(service)
                    # contact-form.js accepts ?service=<business-area> as an
                    # area-level inquiry, selecting its radio and leaving the
                    # product blank. Product-specific options remain strictly
                    # checked against the 65 catalog records above and below.
                    require(service in options or service in EXPECTED_AREAS, f"{relative}: inquiry CTA selects unknown service {service!r}", errors)
            if not parsed.fragment.startswith(("product-", "plan-")):
                continue
            link_count += 1
            target = resolve_document(parsed.path)
            target_document = documents.get(target)
            require(target_document is not None, f"{relative}: missing target page for {href}", errors)
            if target_document is not None:
                matches = target_document.xpath('//*[@id=$fragment]', fragment=unquote(parsed.fragment))
                require(len(matches) == 1, f"{relative}: anchor target must exist once: {href} (found {len(matches)})", errors)

    for record in records:
        p = record["product"]
        value = "local-search" if p["id"] == "chikara-meo" else p["id"]
        require(value in contact_values, f"{p['id']}: no built service-specific inquiry CTA found", errors)
        product_page = documents.get((dist / "business" / record["area"] / "index.html").resolve())
        if product_page is not None:
            products = product_page.xpath('//*[@id=$id]', id="product-" + p["id"])
            require(len(products) == 1, f"{p['id']}: expected one rendered catalog product, found {len(products)}", errors)
            if len(products) == 1:
                product = products[0]
                prices = product.xpath('.//*[contains(concat(" ", normalize-space(@class), " "), " catalog-product-price ")]/strong/text()')
                require(len(prices) == 1 and normalized(prices[0]) == normalized(p["price"]["display"]), f"{p['id']}: rendered price differs from the catalog: {prices!r}", errors)
                product_text = "".join(product.itertext())
                require(p["duration"] in product_text, f"{p['id']}: standard duration is missing from its product", errors)
                require("税別" in product_text and "料金目安" in product_text, f"{p['id']}: its price must carry a visible estimate/tax qualification", errors)
    for area in sorted({r["area"] for r in records}):
        path = (dist / "business" / area / "index.html").resolve()
        doc = documents.get(path)
        require(doc is not None, f"Missing catalog business page: {area}", errors)
        if doc is None:
            continue
        text = " ".join(doc.xpath('//body//text()[not(ancestor::script) and not(ancestor::style)]'))
        require(any(label in text for label in ("参考価格", "料金目安", "参考料金", "料金の目安")), f"{area}: no visible reference-price qualification", errors)
        require("税別" in text, f"{area}: no visible tax-exclusive price qualification", errors)
    return {"html_pages": len(documents), "product_plan_links": link_count, "service_cta_values": len(contact_values)}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, help="Read-only workbook JSON extraction with sheets/rows/cells")
    parser.add_argument("--site", nargs="?", const=ROOT / "dist", type=Path, help="Also check built HTML (default path: dist)")
    args = parser.parse_args()
    errors = []
    records = load_catalogs(errors)
    if args.source:
        audit_source(args.source, records, errors)
    result = {"catalog_products": len(records), "source_compared": bool(args.source), "html_checked": bool(args.site)}
    if args.site:
        result.update(audit_site(args.site.resolve(), records, errors))
    if errors:
        for message in errors:
            print(f"ERROR: {message}", file=sys.stderr)
        print(json.dumps({**result, "status": "failed", "errors": len(errors)}, ensure_ascii=False))
        return 1
    print(json.dumps({**result, "status": "passed"}, ensure_ascii=False))
    if not args.source:
        print("Source values were not compared. Supply --source to verify exact worksheet prices and durations.")
    if not args.site:
        print("Built HTML was not checked. Run with --site after building to verify inquiry options and deep links.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
