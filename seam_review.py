"""Read-only comparison for explicitly matched seam vertices, Python 3.9+."""
import argparse
import json
import math
import sys
from skin_audit import audit, load


def compare(data):
    if not isinstance(data, dict):
        raise ValueError('expected an object')
    limit = data.get('max_delta')
    if type(limit) not in (float, int) or not 0 <= limit <= 1:
        raise ValueError('max_delta must be in [0, 1]')
    pairs = data.get('pairs')
    if not isinstance(pairs, list) or not pairs:
        raise ValueError('provide explicit vertex pairs')
    sides = []
    for side in ('upper', 'lower'):
        vertices = data.get(side)
        check = audit(dict(vertices=vertices, region=side, allowed=data.get('allowed'),
                           max_influences=data.get('max_influences')))
        if check['flagged']:
            raise ValueError(side + ': resolve regional audit warnings first')
        sides.append({v['id']: v['weights'] for v in vertices})
    rows, seen = [], set()
    for pair in pairs:
        if not isinstance(pair, list) or len(pair) != 2 or any(type(i) is not int for i in pair):
            raise ValueError('expected [upper id, lower id]')
        if tuple(pair) in seen:
            raise ValueError('duplicate pair')
        seen.add(tuple(pair))
        if any(i not in side for i, side in zip(pair, sides)):
            raise ValueError('unknown vertex')
        a, b = (side[i] for i, side in zip(pair, sides))
        delta = {k: abs(a.get(k, 0) - b.get(k, 0)) for k in sorted(a.keys() | b.keys())}
        peak = max(delta.values())
        warn = peak > limit and not math.isclose(peak, limit, rel_tol=0, abs_tol=1e-12)
        rows.append(dict(pair=pair, delta=delta, review=warn))
    return dict(checked=len(rows), flagged=sum(r['review'] for r in rows), rows=rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file')
    try:
        result = compare(load(parser.parse_args().file))
    except (OSError, ValueError) as exc:
        print('NOT CHECKED:', exc, file=sys.stderr)
        sys.exit(2)
    print(json.dumps(result, indent=2))
    sys.exit(int(result['flagged'] > 0))
