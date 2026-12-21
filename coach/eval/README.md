Coach test bench
- scenarios.json: 33 situations with fake data (built by make_scenarios.py). Edit the .py, run it, push; the bench fetches it from runset.fit.
- tools.json: the coach's tool list (from tools.ts).
- Run: for each scenario, POST to the coacheval function with x-hook-secret and {run, id, variant}. variant 'base' = the live coach instructions (coach_config.about); 'pb'/'pb2' append coach_config.playbook / playbook2 for A/B tests.
- Results: public.coach_evals (rule failures, accuracy/coaching/tone 1-5 from a stronger grader model, reply, tool calls, token usage).
Scores so far (2 runs x 29 scenarios each, 1-5): before playbook coaching 3.28 / accuracy 4.12 / tone 3.93 / rules 84%; playbook v3 coaching 3.86 / accuracy 4.34 / tone 4.29 / rules 93%.
