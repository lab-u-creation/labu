# Service catalog source and publishing notes

## Source and coverage

The service catalogs use the owner-supplied service workbook received on 2026-12-04. The four summary tabs are the priority offerings; the corresponding detailed price tabs provide units, deliverables and scope conditions. The source workbook is not copied into the public site or repository.

| Summary tab | Paid-service rows | Products | Catalog |
| --- | --- | ---: | --- |
| コンサルサマリ | B3:H25 | 23 | `content/catalog-consulting.json` |
| クリエイティブ サマリ | B3:H20 | 18 | `content/catalog-creative.json` |
| AI導入 サマリ | B3:H13 | 11 | `content/catalog-ai-dx.json` |
| DX・システム サマリ | B3:H15 | 13 | `content/catalog-ai-dx.json` |

There are **65 paid summary products**. Row 2 of each summary describes a free 60-minute initial consultation, handled by the page inquiry treatment rather than as a paid catalog product. Every product retains its source sheet, row and range. The site continues to have four business areas: consulting, marketing, creative, and the combined AI/DX/system area.

## Pricing interpretation

- The source identifies these as **reference prices**, not a final binding quotation. Publish them with a visible price-guide qualification and retain `price.kind: reference`.
- All listed prices are **exclusive of tax**. The summary `F` cell is the authority for the visitor-facing starting-price string; the `G` cell is the standard-duration guide. Do not remove a monthly, per-session, per-tool or success-fee qualifier when formatting prices.
- Detailed-sheet price units distinguish a project total (`一式`), a month (`月額`), a session (`1回`) and one tool (`1本`). A category containing several products does not have one inclusive package price.
- Startup finance support is **an upfront fee plus a success fee**, not a fixed total of the upfront fee alone. Keep the success-fee condition in the visible price and quote contractual details individually.
- AI advisory has a standard duration of **6 months or longer** in the summary (`AI導入 サマリ!G13`) and detailed standard-duration column (`AI導入料金表!H22`). A separate detailed note (`J22`) mentions a 3-month minimum. The catalog uses the standard-duration guide and does not publish an unconfirmed universal minimum term.
- Monthly creative support is a defined work allowance, not unlimited production. Define the work scope when estimating.
- The workbook's corporate-website reference starts at **50万円〜** and the LP reference at **30万円〜**. If other pages display older illustrative ranges for these same products, align the references rather than presenting conflicting starting prices.
- `chikara-meo` is the consulting summary's **集客のチカラMEO** product, priced at **月額3万円〜**. The inquiry form uses the existing `local-search` service value under `marketing`. This is a routing alias, not a second standalone brand or different price.
- The summary's store-acquisition campaign and existing named 集客のチカラ plans have distinct scopes. Do not overwrite a named plan's established price merely because both mention Web advertising.

## Scope and exclusions

- AI tool subscriptions, API usage and cloud usage are additional costs. AI development prices depend on requirements, data and integrations; a diagnosis or PoC informs the formal quotation.
- DX/system licenses, hosting/cloud, equipment and payment fees are additional costs. A takeover of an existing system can require an initial technical investigation.
- Creative production prices do not automatically include printing, materials, installation, studios/models, paid assets, server/domain fees or trademark applications. Agree the revision allowance, rights treatment and original-data handoff in the quotation.
- Consulting organizes business issues, processes, tool selection and adoption. DX/system work performs configuration, implementation, development, integration and operation. Creative work covers customer-facing communication, screens and promotional design. These roles may collaborate; they should not produce conflicting duplicate offers.
- Worksheet benefits are intended effects of the service, **not verified client results**. Avoid turning them into guaranteed outcomes or invented improvement percentages. Existing sample cases must remain explicitly illustrative.
- Do not publish source-only pricing assumptions, internal cost reasoning, market comparisons, illustrative discounts or example payment terms as actual commercial commitments.
- The source notes possible subsidy/grant eligibility only conditionally. The catalog does not assert eligibility or current program terms.

## Validation

Structural audit (no workbook extraction required):

```sh
python3 scripts/check_service_catalog.py
```

Compare exact summary price strings and durations using the read-only workbook extraction:

```sh
python3 scripts/check_service_catalog.py --source /absolute/path/to/workbook.json
```

After the normal site build, check generated inquiry options, four-area routing, service-specific CTAs, product/plan fragment links and visible pricing qualifications:

```sh
python3 scripts/check_service_catalog.py --source /absolute/path/to/workbook.json --site dist
```

The extraction schema is `{sheets: [{name, rows: [{row, cells: [{cell, value}]}]}]}`. The validator normalizes punctuation width only; it does not discard units or success-fee terms. Omitting `--source` is explicitly reported and is not evidence that workbook prices were independently compared. Omitting `--site` is likewise reported and is not a rendering or interaction check. The validator never submits a contact form or changes files.
