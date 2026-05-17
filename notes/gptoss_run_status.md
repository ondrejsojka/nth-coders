# GPT-OSS run status

Background runs started on `2026-03-16` local time.

## Active PTY sessions

- `manifestos` with short guidance `v3`
  - session id: `74275`
  - command:
    - `python3 reproduce_halterman.py --backend gptoss --datasets manifestos --codebook-types new_format --max-workers 1 --extra-guidance-file manifestos_guidance_v3.txt --output repro_results/gptoss_manifestos_v3.md`

- `ccc,bfrs` plain structured prompt
  - session id: `92359`
  - command:
    - `python3 reproduce_halterman.py --backend gptoss --datasets ccc,bfrs --codebook-types new_format --max-workers 1 --output repro_results/gptoss_ccc_bfrs_new_format.md`

## Server session

- local `llama-server` / `gpt-oss-20b`
  - session id: `12160`
  - port: `8013`

## Tuning artifacts

- Manifestos hillclimb report: `manifestos_hillclimb_report.md`
- Short guidance winner: `manifestos_guidance_v3.txt`
- Earlier rejected guidance variants:
  - `manifestos_guidance_v1.txt`
  - `manifestos_guidance_v2.txt`
