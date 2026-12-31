"""Read-only review of a single, explicitly selected skin region. Python 3.9+."""
import argparse
import json
import math
import sys
from pathlib import Path

def _number(x):
    return (isinstance(x, (int, float)) and not isinstance(x, bool)
            and -sys.float_info.max <= x <= sys.float_info.max)

def _name(x):
    return isinstance(x, str) and bool(x.strip()) and x.strip() == x

def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f'duplicate JSON key: {key}')
        result[key] = value
    return result

def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'), object_pairs_hook=_object)

def audit(data):
    """Check all supplied vertices. Reject incomplete inputs instead of recording a pass."""
    if not isinstance(data, dict) or not _name(data.get('region')):
        raise ValueError('missing region name')
    allowed = data.get('allowed')
    if not isinstance(allowed, list) or not allowed or not all(map(_name, allowed)):
        raise ValueError('provide non-empty allowed bone names for this region')
    if len(set(allowed)) != len(allowed):
        raise ValueError('duplicate bone in allowed list')
    allowed = set(allowed)
    limit = data.get('max_influences')
    if type(limit) is not int or limit < 1:
        raise ValueError('max_influences must be a positive integer')
    eps, tol = data.get('epsilon', 1e-5), data.get('sum_tolerance', 1e-4)
    for name, value in [('epsilon',eps), ('sum_tolerance',tol)]:
        if not _number(value) or not 0 <= value < 1:
            raise ValueError(name + ' must be in [0, 1)')
    vertices = data.get('vertices')
    if not isinstance(vertices, list) or not vertices:
        raise ValueError('no vertices to check')
    seen, rows = set(), []
    for v in vertices:
        i = v.get('id') if isinstance(v, dict) else None
        if type(i) is not int or i < 0 or i in seen:
            raise ValueError('invalid or duplicate vertex ID')
        seen.add(i)
        w = v.get('weights')
        if not isinstance(w, dict) or not all(map(_name, w)):
            raise ValueError(f'vtx[{i}] needs a mapping of bones to weights')
        if not all(_number(n) and 0 <= n <= 1 for n in w.values()):
            raise ValueError(f'vtx[{i}] has invalid weights')
        # A tiny weight still contributes to the sum even when ignored in the count.
        total = math.fsum(w.values())
        active = {bone for bone, n in w.items() if n > eps}
        outside = sorted(active - allowed)
        codes = []
        if not active:
            codes.append('NO_ACTIVE_WEIGHT')
        if outside:
            codes.append('OUTSIDE_REGION')
        if len(active) > limit:
            codes.append('OVER_LIMIT')
        if not math.isclose(total, 1.0, abs_tol=tol, rel_tol=0.0):
            codes.append('WEIGHT_SUM')
        rows.append(dict(id=i, total=total, active=len(active),
                         outside=outside, codes=codes))
    return dict(region=data['region'], checked=len(rows),
                flagged=sum(bool(r['codes']) for r in rows),
                rows=sorted(rows, key=lambda r:r['id']))

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file', type=Path)
    args = parser.parse_args(argv)
    try:
        result = audit(load(args.file))
    except (OSError, ValueError) as exc:
        print('NOT CHECKED:', exc, file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False))
    return int(result['flagged'] > 0)

if __name__ == '__main__':
    sys.exit(main())
