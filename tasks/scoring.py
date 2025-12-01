from .utils import days_until, detect_cycles_and_inbounds

STRATEGY_PRESETS = {
    'fastest': {'w_urgency': 0.15, 'w_importance': 0.2, 'w_effort': 0.55, 'w_dependency': 0.1},
    'highimpact': {'w_urgency': 0.15, 'w_importance': 0.65, 'w_effort': 0.05, 'w_dependency': 0.15},
    'deadline': {'w_urgency': 0.7, 'w_importance': 0.2, 'w_effort': 0.05, 'w_dependency': 0.05},
    'smart': {'w_urgency': 0.35, 'w_importance': 0.35, 'w_effort': 0.15, 'w_dependency': 0.15},
}

MAX_HORIZON_DAYS = 30

def normalize(x, maxv):
    try:
        if maxv <= 0:
            return 0.0
        return min(1.0, x / maxv)
    except Exception:
        return 0.0

def compute_scores(tasks, strategy='smart', weights_override=None):
    for i, t in enumerate(tasks):
        if 'id' not in t:
            t['id'] = str(i)
        else:
            t['id'] = str(t['id'])

    weights = STRATEGY_PRESETS.get(strategy, STRATEGY_PRESETS['smart']).copy()
    if weights_override:
        for k, v in (weights_override or {}).items():
            if k in weights:
                try:
                    weights[k] = float(v)
                except:
                    pass

    meta = detect_cycles_and_inbounds(tasks)
    inbound = meta['inbound']
    cycles = meta['cycles']
    max_inbound = max(inbound.values()) if inbound else 0

    results = []
    for t in tasks:
        notes = []
        title = t.get('title') or ''
        if not title.strip():
            notes.append('Missing title — marked invalid.')
            valid = False
        else:
            valid = True

        duedays = days_until(t.get('due_date'))
        if duedays is None:
            notes.append('No valid due date — low urgency.')
            urgency_score = 0.0
        else:
            if duedays < 0:
                urgency_score = min(1.0, 0.9 + min(abs(duedays) / 30.0, 0.1))
                notes.append('Past due — elevated urgency.')
            else:
                urgency_score = max(0.0, 1.0 - (duedays / MAX_HORIZON_DAYS))
                urgency_score = max(0.0, min(1.0, urgency_score))

        imp = t.get('importance')
        try:
            imp = float(imp)
            if not (1 <= imp <= 10):
                raise ValueError()
        except Exception:
            imp = 5.0
            notes.append('Invalid/missing importance — defaulted to 5.')
        importance_score = (imp - 1.0) / 9.0

        eh = t.get('estimated_hours')
        try:
            eh = float(eh)
            if eh < 0:
                raise ValueError()
        except Exception:
            eh = 4.0
            notes.append('Invalid/missing estimated_hours — defaulted to 4.')
        effort_score = 1.0 / (1.0 + eh)

        dep_count = inbound.get(t['id'], 0)
        dependency_score = normalize(dep_count, max_inbound) if max_inbound > 0 else 0.0
        if dep_count:
            notes.append(f'Blocks {dep_count} task(s) — prioritized.')

        cyc_flag = False
        for cyc in cycles:
            if t['id'] in cyc:
                cyc_flag = True
                notes.append('Part of a circular dependency — check graph.')
                dependency_score = dependency_score * 0.5
                break

        score = (weights['w_urgency'] * urgency_score +
                 weights['w_importance'] * importance_score +
                 weights['w_effort'] * effort_score +
                 weights['w_dependency'] * dependency_score)

        results.append({
            'task': t,
            'score': round(score, 6),
            'components': {
                'urgency': round(urgency_score, 4),
                'importance': round(importance_score, 4),
                'effort': round(effort_score, 4),
                'dependency': round(dependency_score, 4),
            },
            'notes': notes,
            'cycle': cyc_flag
        })

    results.sort(key=lambda x: x['score'], reverse=True)
    return {'items': results, 'cycles': cycles}
