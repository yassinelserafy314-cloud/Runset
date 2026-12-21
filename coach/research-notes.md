# What we can learn from existing fitness AI (Dec 2026)

Input for the coach knowledge file. We are not using any of these models; these are lessons only.

## Google PH-LLM (Gemini fine-tuned on expert sleep and fitness case studies, arXiv 2406.06474)
- Experts structured every fitness case the same way: demographics and precautions, training load, sleep,
  health metrics (resting HR, HRV, breathing rate), then an assessment with a readiness score from 1 to 5
  and a recommendation on intensity and duration. → Give the Runset coach one fixed readiness rule and one
  fixed answer shape, instead of letting it reason from scratch each night.
- Experts graded answers on: uses the person's data, personalised, correct domain knowledge, no made-up
  facts or unwarranted assumptions, no potential for harm, readable, overall quality.
  → Add "made-up details" and "used the actual data" as explicit checks in our test-bench grader.
  (Our coach's known slip, "every set felt good" when feel is logged per exercise, is exactly this.)
- Where the model was weakest: reading training load, missing detraining (resting HR creeping up),
  and missing short sleep as a risk. → Spell these out as checks in the knowledge file.
- Experts found the model too cautious. → Tell the coach what is safe to change without hedging.

## FitOne (Qwen3 8B/32B fitness models, arXiv 2607.02118)
- General models lacked domain knowledge; gains came from certification-exam material (ACSM-EP, NSCA-CSCS).
  → Put the standard tables (rep ranges, rest, weekly sets, RIR, deload, running ramp) in the knowledge file
  so the coach looks them up instead of recalling them.

## Small Hugging Face models (FitCoach Llama 3.1 8B LoRA, CoachTwin Qwen 0.5B LoRA, GPT-2 trainers)
- They work only in narrow, structured jobs: an intake that asks one question at a time, or a workout
  plan emitted as strict JSON and tested on held-out requests. → Keep the coach's actions as tool calls
  with strict inputs (we do), and keep a held-out test set (our 30 scenarios).
- Public fitness chat datasets are small, generic Q&A with no user data; not useful for Runset.
