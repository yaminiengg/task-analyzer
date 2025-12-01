import json
from django.http import JsonResponse, HttpResponseBadRequest
from django.views.decorators.csrf import csrf_exempt
from .scoring import compute_scores
from django.views.decorators.http import require_http_methods

@csrf_exempt
@require_http_methods(['POST'])
def analyze_tasks(request):
    try:
        payload = json.loads(request.body.decode('utf-8') or '{}')
    except Exception:
        return HttpResponseBadRequest(json.dumps({'error': 'Invalid JSON'}), content_type='application/json')

    tasks = payload.get('tasks') or payload.get('data') or []
    for idx, t in enumerate(tasks):
        if 'id' not in t:
            t['id'] = str(idx)

    strategy = (payload.get('strategy') or 'smart').lower()
    weights = payload.get('weights', None)
    out = compute_scores(tasks, strategy=strategy, weights_override=weights)

    resp = []
    for it in out['items']:
        t = it['task']
        resp.append({
            'id': t['id'],
            'title': t.get('title'),
            'due_date': t.get('due_date'),
            'estimated_hours': t.get('estimated_hours'),
            'importance': t.get('importance'),
            'dependencies': t.get('dependencies', []),
            'score': it['score'],
            'components': it['components'],
            'notes': it['notes'],
            'cycle': it['cycle'],
        })

    return JsonResponse({'results': resp, 'cycles': out['cycles'], 'strategy': strategy})


@csrf_exempt
@require_http_methods(['POST'])
def suggest_tasks(request):
    try:
        payload = json.loads(request.body.decode('utf-8') or '{}')
    except Exception:
        return HttpResponseBadRequest(json.dumps({'error': 'Invalid JSON'}), content_type='application/json')

    tasks = payload.get('tasks') or []
    for idx, t in enumerate(tasks):
        if 'id' not in t:
            t['id'] = str(idx)

    strategy = (payload.get('strategy') or 'smart').lower()
    weights = payload.get('weights', None)
    out = compute_scores(tasks, strategy=strategy, weights_override=weights)
    items = out['items']
    top = items[:3]
    suggestions = []
    for it in top:
        t = it['task']
        comps = it['components']
        main = max(comps.items(), key=lambda kv: kv[1])[0]
        explanation = [f"Main driver: {main} (component score={comps[main]})"] + it['notes']
        suggestions.append({
            'id': t['id'],
            'title': t.get('title'),
            'due_date': t.get('due_date'),
            'estimated_hours': t.get('estimated_hours'),
            'importance': t.get('importance'),
            'score': it['score'],
            'explanation': explanation
        })

    return JsonResponse({'suggestions': suggestions, 'strategy': strategy, 'cycles': out['cycles']})
