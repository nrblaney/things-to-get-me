---
name: things-to-get-me
description: Generate Things To Get Me (TTGM) wishlist CSVs ready for bulk import, including exact products, direct purchase URLs, hosted product images, quantities, and prices. Use when a user asks in ordinary language to make, add items to, or convert a gift or shopping list for Things To Get Me (even if they never mention a CSV or skill), or troubleshoot its import.
---

# Things To Get Me wishlists

Produce a downloadable or locally saved import CSV, not a generic shopping spreadsheet. Preserve selected variants, quantities, and the user's price/priority preferences. Deduplicate repeated titles in pasted product listings without confusing distinct variants or changing requested quantities.

## Make it easy for a first-time user

- A request such as “Can you put these gifts on Things To Get Me?” is enough. Do not require the user to know the skill name, CSV terminology, a command, or product identifiers. Accept pasted product links, titles, or messy copied shopping-page text. Ask only for genuinely unresolved choices (for example, which shoe size) that would risk buying the wrong item; otherwise proceed.
- Deliver the actual file with a prominent, plain-language link such as **[Download your wishlist file](path)**. For additions to an existing list, deliver a file with only the newly requested items, and tell the user not to re-import the earlier items. When the user clearly identifies the new items, do not require their entire existing list just to generate the additions file. Explain that the file excludes earlier items but cannot check whether a new item is already on an unseen live list. Ask for the existing list only if the user requests an actual comparison or merge. Do not tell a novice to copy raw CSV text into a spreadsheet or manually rename columns.
- Explain the handoff in a few short numbered steps: (1) click the download link here, (2) open their existing Things To Get Me list, (3) open the **Import** screen (on mobile, under **More**), find **Upload a CSV file**, and select the downloaded file, (4) confirm or check that the items, links and images appear. Tell first-time users that they do not need to open or edit the downloaded file: when the site asks for a file, choose it from Downloads (or wherever their browser saved it). The [official FAQ](https://www.thingstogetme.com/faq) describes accessing Import while editing a list (More on mobile); the [How it works page](https://www.thingstogetme.com/how-it-works) confirms CSV upload. If the interface has changed, do not invent further controls; offer to guide them from a screenshot. Say explicitly that the existing wishlist has not changed until the user imports the file. If the user is already familiar with the process, compress these steps.
- Present product names, quantities and prices in ordinary language; show the total if known. Avoid exposing ASINs, schema details and validation jargon unless they are useful to the user's question. Mention any missing or uncertain information briefly, without implying the live import or checkout was tested.

## Import contract (confirmed successful 2026-12-05)

Use this exact lowercase header, in this order:

```csv
name,note,quantity,url,image,price,priority,category
```

- `name`: required; a concise, recognizable product name.
- `note`: optional; variant, model, edition or other useful buyer instructions.
- `quantity`: positive integer or literal `unlimited`; default to one purchase unit if unspecified (a pack counts as one item).
- `url`: direct HTTP(S) product purchase page, not a search or wishlist page.
- `image`: direct publicly accessible HTTP(S) image URL, not a product page, data URI, or local path.
- `price`: numeric price without currency symbols, preferably two decimal places; blank if unknown. Preserve the user's currency and supplied wishlist price when appropriate; identify price source/date separately when useful.
- `priority`: `high`, `medium`, or `low`; use `medium` if unspecified and all items are equally preferred.
- `category`: optional; new categories are created by the site.

The site accepts only `name` as required, but the complete eight-column format was tested successfully with populated product and image URLs. Do **not** model imports on the site's export format: the export uses numeric priorities and extra status columns, and does not expose images. Use `image`, not `image_url`, `Image URL`, or `photo`; omit `reserved`, `received`, and the separate `unlimited` column. A user-confirmed successful import of this exact header resolved earlier missing links/images.

## Workflow

1. Gather or research exact products. Match model numbers, ASINs, edition, color, pack size and material. If the user supplies a list or copy/paste from a retailer, retain its prices unless explicitly asked to update them. Use current sources when researching prices and be honest about stock and price verification.
2. Use stable direct product URLs; prefer a clean `https://www.amazon.com/dp/{ASIN}` for exact Amazon items. If Amazon cannot be opened, corroborate the ASIN and variant from credible public sources and disclose that the live listing is unverified. Provide a verified alternative merchant if practical; never invent identifiers or silently substitute a different item. Do not bypass blocked sites.
3. Find a matching public product image from the manufacturer, retailer, or its public image CDN. Use the actual image URL; confirm by retrieving it and checking response content or decoding the image, not just a successful HTML page response. Check visual variant fit when possible. Prefer common JPEG/PNG images and avoid authenticated, temporary, or hotlink-restricted URLs. An image can work locally yet fail on TTGM's servers; do not promise remote fetching without an observed import. If no usable image is available, leave blank and report it rather than fabricate. Optionally save images for manual upload when useful.
4. Write the CSV with a native CSV writer (UTF-8, real quoting, one item per record). Use `scripts/build_csv.py` to serialize and validate a JSON array of objects using the eight fields above. Select the file location the user requested, otherwise a sensible working/output directory. For provenance or additional metadata, save a separate detail file, not additional columns in the import CSV.
5. Verify row count, field mapping, exact header, URLs and image coverage; report total where known and link to the CSV. State whether purchase pages, image URLs, and live TTGM import were actually tested. Do not upload, publish or change the live wishlist unless authorized. If an import drops fields, compare the importer instructions to the CSV and test a single safe item before advising retry of the full batch (to avoid duplicates).

## CSV generator

Create a JSON array of items, then run:

```bash
python3 <skill-directory>/scripts/build_csv.py items.json wishlist.csv
python3 <skill-directory>/scripts/build_csv.py --check wishlist.csv
```

The script defaults missing quantity and priority to `1` and `medium`, leaves other optional fields blank, rejects unknown fields and invalid values, and does not overwrite existing output. URL validation is syntactic; actual link and image reachability must be checked separately.
