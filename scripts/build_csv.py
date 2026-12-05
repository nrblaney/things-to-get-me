#!/usr/bin/env python3
"""Serialize/validate the confirmed Things To Get Me import format."""
import argparse
import csv
import json
import re
import sys
from decimal import Decimal
from pathlib import Path
from urllib.parse import urlsplit

FIELDS = ('name', 'note', 'quantity', 'url', 'image', 'price', 'priority', 'category')
DEFAULTS = {'quantity': '1', 'priority': 'medium'}


def normalize(row, n, *, defaults=False):
    if not isinstance(row, dict):
        raise ValueError(f'Item {n}: expected an object')
    unknown = set(row) - set(FIELDS)
    if unknown:
        raise ValueError(f'Item {n}: unsupported fields: {", ".join(sorted(unknown))}')
    result = {}
    for key in FIELDS:
        value = row.get(key, DEFAULTS.get(key, '') if defaults else '')
        if value is None:
            value = ''
        if isinstance(value, bool) or not isinstance(value, (str, int, Decimal)):
            raise ValueError(f'Item {n}: {key} must be a string or number')
        value = str(value).strip()
        if key in ('name', 'note', 'category'):
            value = ' '.join(value.split())
        if key in ('url', 'image') and value:
            parts = urlsplit(value)
            if parts.scheme not in ('http', 'https') or not parts.hostname or parts.username or parts.password or any(c.isspace() for c in value):
                raise ValueError(f'Item {n}: {key} must be a public HTTP(S) URL')
        result[key] = value
    if not result['name']:
        raise ValueError(f'Item {n}: name is required')
    q = result['quantity']
    if q and q != 'unlimited' and not re.fullmatch(r'[1-9][0-9]*', q):
        raise ValueError(f'Item {n}: quantity must be a positive integer or unlimited')
    if result['priority'] not in ('', 'high', 'medium', 'low'):
        raise ValueError(f'Item {n}: priority must be high, medium or low')
    price = result['price']
    if price:
        if not re.fullmatch(r'[0-9]+(?:\.[0-9]{1,2})?', price):
            raise ValueError(f'Item {n}: price must be a non-negative decimal without a currency symbol')
        result['price'] = format(Decimal(price), '.2f')
    return result


def check(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != list(FIELDS):
            raise ValueError('Incorrect CSV header; expected ' + ','.join(FIELDS))
        rows = []
        for n, row in enumerate(reader, 1):
            if None in row or None in row.values():
                raise ValueError(f'Item {n}: wrong number of columns')
            rows.append(normalize(row, n))
        if not rows:
            raise ValueError('No items in CSV')
        return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path, help='JSON input, or CSV for --check')
    parser.add_argument('output', type=Path, nargs='?')
    parser.add_argument('--check', action='store_true', help='Validate an existing import CSV')
    args = parser.parse_args()
    try:
        if args.check:
            if args.output:
                parser.error('--check accepts only one path')
            rows = check(args.input)
            path = args.input
        else:
            if not args.output:
                parser.error('Provide an output CSV path')
            with args.input.open(encoding='utf-8-sig') as f:
                data = json.load(f, parse_float=Decimal)
            if not isinstance(data, list) or not data:
                raise ValueError('Input must be a non-empty JSON array of item objects')
            rows = [normalize(row, n, defaults=True) for n, row in enumerate(data, 1)]
            path = args.output
            with path.open('x', encoding='utf-8', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=FIELDS, lineterminator='\r\n')
                writer.writeheader()
                writer.writerows(rows)
            if check(path) != rows:
                raise ValueError('CSV round-trip did not preserve normalized items')
        print(f'{path}: {len(rows)} items; {sum(bool(r["url"]) for r in rows)} purchase URLs; {sum(bool(r["image"]) for r in rows)} image URLs (syntax checked only)')
    except (OSError, ValueError, csv.Error) as e:
        print(f'Error: {e}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
