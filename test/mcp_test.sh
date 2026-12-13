#!/bin/bash
# Calls the local connector like Claude would.
U=http://127.0.0.1:8000/functions/v1/mcp
H=(-H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream')
call(){ curl -s "$U" "${H[@]}" -H 'Authorization: Bearer good-token' -d "$1"; echo; }
echo "== no token =="; curl -s -i "$U" "${H[@]}" -d '{}' | grep -i -E "^HTTP|www-authenticate"
echo "== metadata =="; curl -s "$U/.well-known/oauth-protected-resource"; echo
echo "== bad token =="; curl -s -o /dev/null -w "%{http_code}\n" "$U" "${H[@]}" -H 'Authorization: Bearer nope' -d '{}'
echo "== init =="; call '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"t","version":"1"}}}' | head -c 400; echo
echo "== tools =="; call '{"jsonrpc":"2.0","id":2,"method":"tools/list"}' | python3 -c "import sys,json;print([t['name'] for t in json.load(sys.stdin)['result']['tools']])"
t(){ call "{\"jsonrpc\":\"2.0\",\"id\":3,\"method\":\"tools/call\",\"params\":{\"name\":\"$1\",\"arguments\":$2}}" | python3 -c "import sys,json;r=json.load(sys.stdin);x=r.get('result') or r;print(('ERR ' if x.get('isError') else '')+(x['content'][0]['text'][:${3:-300}] if 'content' in x else json.dumps(x)[:300]))"; }
echo "== overview =="; t get_overview '{"today":"2026-12-13"}' 900
echo "== log run =="; t log_session '{"date":"2026-12-13","kind":"run","km":3,"minutes":28,"effort":6}'
echo "== manage sport =="; t manage_sport '{"action":"add","name":"Padel","emoji":"🏓","days":[5],"minutes":90}'
echo "== cancel tennis past =="; t change_day '{"date":"2026-12-12","today":"2026-12-13","action":"cancel","kind":"sport","sport_id":"tennis"}'
echo "== move tennis =="; t change_day '{"date":"2026-12-16","today":"2026-12-13","action":"move","kind":"sport","sport_id":"tennis","to_date":"2026-12-17"}'
echo "== bad session (too many sets) =="; t save_gym_session '{"name":"X","exercises":[{"name":"Squat","sets":40,"target":"5","rest_sec":90}]}'
echo "== new session =="; t save_gym_session '{"name":"Upper push","focus":"Chest and shoulders","exercises":[{"name":"Push-ups","sets":3,"target":"max minus 2","rest_sec":75,"track":"reps","muscles":["chest","triceps"]},{"name":"Overhead press","sets":3,"target":"8","rest_sec":120,"muscles":["shoulders"]}]}'
echo "== too long session =="; t save_gym_session '{"name":"Huge","exercises":[{"name":"A","sets":12,"target":"10","rest_sec":600},{"name":"B","sets":12,"target":"10","rest_sec":600}]}'
echo "== ramp too fast =="; t set_runs '{"weeks":[{"type":"steady","minutes":20},{"type":"steady","minutes":40}]}'
echo "== ramp ok =="; t set_runs '{"weeks":[{"type":"intervals","repeats":6,"run_min":1,"walk_min":2},{"type":"intervals","repeats":6,"run_min":1.5,"walk_min":1.5},{"type":"steady","minutes":22},{"type":"steady","minutes":20}]}'
echo "== pattern =="; t set_weekly_pattern '{"gym_days":{"2":"S4"},"run_days":[0,4]}'
echo "== swap =="; t swap_exercise '{"session_key":"A","old_name":"Goblet squat","new_exercise":{"name":"Back squat","muscles":["quads","glutes"]}}'
echo "== board =="; t friends_board '{}'
echo "== overview after =="; t get_overview '{"today":"2026-12-13"}' 2500
