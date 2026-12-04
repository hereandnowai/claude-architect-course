---
paths:
  - "**/*_check.py"
  - "**/*_test.py"
---
# Test scripts

- A *_check.py file never calls an AI model: it must run free, offline and in seconds.
- Print one line per check: PASS or FAIL, then what was checked.
- Exit with code 1 if any check fails, so a script or CI can see it.
