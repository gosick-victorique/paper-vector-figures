"""Minimal interchange validator for Executable Micro-Trace `instance.json` artifacts."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ALLOWED_KINDS = {'computed_example', 'observed', 'model_output', 'schematic_contract'}


def validate_instance(payload: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(payload, dict):
        raise ValueError('instance.json root must be a JSON object')
    if payload.get('schema_version') != 1:
        raise ValueError(f'Unsupported instance schema_version: {payload.get("schema_version")}')
    kind = payload.get('kind')
    if kind not in ALLOWED_KINDS:
        raise ValueError(f'instance.kind must be one of {sorted(ALLOWED_KINDS)}, got {kind!r}')

    producer = payload.get('producer')
    if not isinstance(producer, dict) or not producer.get('script'):
        raise ValueError('instance.producer.script is required')

    evidence = payload.get('evidence', [])
    if not isinstance(evidence, list) or not evidence:
        raise ValueError('instance.evidence must be a non-empty list of primary paper locators')
    ev_ids: set[str] = set()
    for item in evidence:
        if not isinstance(item, dict) or not item.get('id') or not item.get('source') or not item.get('locator'):
            raise ValueError(f'Invalid evidence entry: {item!r}')
        if item['id'] in ev_ids:
            raise ValueError(f'Duplicate evidence id: {item["id"]}')
        ev_ids.add(item['id'])

    objects = payload.get('objects')
    if not isinstance(objects, dict) or not objects:
        raise ValueError('instance.objects must be a non-empty mapping of semantic object IDs')

    relations = payload.get('relations', [])
    if not isinstance(relations, list):
        raise ValueError('instance.relations must be a list')
    rel_ids: set[str] = set()
    for rel in relations:
        if not isinstance(rel, dict) or not rel.get('id') or not rel.get('kind'):
            raise ValueError(f'Invalid relation entry: {rel!r}')
        if rel['id'] in rel_ids:
            raise ValueError(f'Duplicate relation id: {rel["id"]}')
        rel_ids.add(rel['id'])
        for endpoint in ('from', 'to'):
            ref = rel.get(endpoint)
            if ref not in objects:
                raise ValueError(f'Relation {rel["id"]} references unknown {endpoint} object {ref!r}')
        if rel.get('evidence') and rel['evidence'] not in ev_ids:
            raise ValueError(f'Relation {rel["id"]} cites unknown evidence id {rel["evidence"]!r}')

    checks = payload.get('checks', [])
    if not isinstance(checks, list) or (kind == 'computed_example' and not checks):
        raise ValueError('computed_example instance requires non-empty invariant checks')
    for chk in checks:
        if not isinstance(chk, dict) or not chk.get('name') or not isinstance(chk.get('passed'), bool):
            raise ValueError(f'Invalid check entry: {chk!r}')
        if not chk['passed']:
            raise ValueError(f'Scientific invariant failed [{chk["name"]}]: {chk.get("detail", "")}')

    return payload


def load_instance(path: str | Path) -> dict[str, Any]:
    data = json.loads(Path(path).read_text(encoding='utf-8'))
    return validate_instance(data)
