# Claude Certified Architect – Foundations, Episode 7 of 10: Structured Data Extraction

**HERE AND NOW AI** · *AI is Good*

Episode 7 of our **Claude Certified Architect – Foundations** exam-prep course on the
[HERE AND NOW AI YouTube channel](https://youtube.com/@hereandnow_ai).
We continue the project from [episode 6](../06-claude-code-ci/): Maple & Co.'s support agent, for a made-up outdoor-gear
shop. Today Maple's return forms (emails, scanned slips, handwritten notes typed up as text) become **clean, checked data**.

- **Extraction with tool use**: a tool we never run. Its input is our data. `tool_choice`: auto, any, tool.
- **A schema that can say "the form doesn't say"**: nullable fields, `unclear`, `other` + a detail field.
- **Validation and one retry** with the exact errors fed back, and the errors no retry can fix.
- **Format rules and few-shot examples** that show the reason for a decision.
- **Batches** (built and checked, not sent: sending needs an API key), **confidence, calibration and human review**.

Exam coverage: Domain 4 (20%) task statements **4.2, 4.3, 4.4, 4.5** · Domain 5 (15%) task statement **5.5**. Scenario 6 of
the exam: "Structured Data Extraction".

> Independent course: not affiliated with or endorsed by Anthropic. Claude is a trademark of Anthropic, PBC.
> We never use real exam questions (candidates sign a confidentiality agreement); all practice questions are our own.

**The question of this episode:** *is this value on the form, or did the model make it up?*

Eleven returns × six fields = 66 values. The forms leave **17** of them out. One run per version (claude-haiku-5-5), see output.txt:

| Version | Right | Missing values filled in anyway | Retried |
|---|---|---|---|
| `json`: every field required | 44 of 66 | **17 of 17** (6 made up, 11 placeholders) | no checks yet |
| `honest`: null, unclear, other + checks + one retry | 61 of 66 | 2 | 6 |
| `rules`: + format rules | 60 of 66 | 1 | 2 |
| `examples`: + three few-shot examples | 63 of 66 | **0** | 2 |

**7 parts, 16 steps.** Tick each one as you go.

| Part | Step | |
|---|---|---|
| 1. Pick up where we left off | 1. What we have built · 2. Save episode 6, open the project, check it still runs | ☐ ☐ |
| 2. A form becomes data (4.3) | 3. The forms · 4. An extraction tool by hand · 5. Twelve documents: auto · 6. The same schema as JSON | ☐ ☐ ☐ ☐ |
| 3. A schema that can say "I don't know" (4.3) | 7. null, unclear, other · 8. Two tools, and the honest run | ☐ ☐ |
| 4. Check it, then retry once (4.4) | 9. Our own checks · 10. The retry · 11. What no retry can fix | ☐ ☐ ☐ |
| 5. Rules and examples (4.2) | 12. Format rules · 13. Three examples | ☐ ☐ |
| 6. Hundreds of forms (4.5, 5.5) | 14. Batches · 15. Calibrate · 16. Who checks what | ☐ ☐ ☐ |
| 7. Exam lens + practice | 10 practice questions (in the video) + [cheatsheet.md](cheatsheet.md) | |

You need episode 1's setup (uv, VS Code, Claude Code signed in with a paid Claude plan, Ollama with `qwen3.5:4b`) and git
(episode 5). Nothing new to install. Official links: [uv](https://docs.astral.sh/uv/getting-started/installation/) ·
[VS Code](https://code.visualstudio.com/download) · [Claude Code](https://code.claude.com/docs/en/setup) ·
[Ollama](https://ollama.com/download) · [git](https://git-scm.com/downloads).

---

## Part 1. Pick up where we left off
### Step 1. What we have built
Episode 4: hooks no customer can talk around. Episode 5: one CLAUDE.md, rules, commands and skills for the team.
Episode 6: a CI review with explicit rules, a JSON schema and a git hook, and gift-card refunds.

### Step 2. Save episode 6, open the project, check it still runs
VS Code → **File → Open Folder** → Desktop → `claude-architect-course` → **Open**. **Terminal → New Terminal**.
```sh
git add -A
git commit -m "CI review: rules, schema, script and git hook"
git switch main
git merge gift-cards
export MAPLE_API_KEY=maple-demo-key        # Windows PowerShell: $env:MAPLE_API_KEY="maple-demo-key"
uv run mcp_check.py
```
Starting from the repo instead? `git clone https://github.com/hereandnowai/claude-architect-course`, open the
`07-structured-data` folder in VS Code and run `uv sync`. (Our folder holds the END of this episode.)

## Part 2. A form becomes data (4.3)
### Step 3. The forms → `forms/` (copy from our repository), `maple_data.py` (six more customers and orders)
Twelve text files: four emails, four scanned slips, four handwritten notes (already typed up as text). `forms/labels.json`
holds the right answers, typed by a person. One of the twelve isn't a return: Noah only has a question.

### Step 4. An extraction tool by hand → `return_form.py`, `extract_by_hand.py`
```sh
uv run extract_by_hand.py      # a free local model: stop_reason: tool_use, and the tool's input is the record
```
The record fits the schema. One value is wrong anyway: `condition: used`, for a jacket that arrived torn. A schema
removes **syntax** errors, never **semantic** errors.

### Step 5. Twelve documents: auto → `extract.py`, `score.py`
```sh
uv run extract.py tool
uv run score.py tool
```
With `tool_choice: auto` (the only setting the Agent SDK gives us) Claude may answer in text: 4 of 12 documents had no tool call.

| `tool_choice` | Claude's API (needs an API key) |
|---|---|
| `auto` | a tool call or plain text |
| `any` | must call one of the tools; it picks which: for unknown document types |
| `{"type": "tool", "name": …}` | must call this tool: one certain extraction first |
| `none` | no tool call |

**Exam guide vs today's docs:** the guide teaches `any` and a forced tool as the guarantee. Today's docs say several newer
models (Claude Opus 5.5 and Sonnet 5.5 among them) answer `any` and `tool` with a 400 error; use `auto` with
`strict: true`, or structured outputs. Claude Haiku 5.5 accepts them. Know the guide for the exam; check the docs for your model.

### Step 6. The same schema as JSON
```sh
uv run extract.py json         # output_format json_schema: every answer must match the schema
uv run score.py json
```
12 of 12 documents became data. 17 of the 17 values that aren't on the forms were filled in anyway. Noah's question became
a return. Under the hood, the Agent SDK does this with a tool call of its own, named `StructuredOutput`.

## Part 3. A schema that can say "I don't know" (4.3)
### Step 7. null, unclear, other
`"type": ["string", "null"]` · `unclear` in the enum · `other` + `reason_detail` · `stated_total` next to `calculated_total` ·
`conflict_detected` · `reason_quote` · a confidence for each field. Every field stays in `required`; it may just be null.

### Step 8. Two tools, and the honest run
```sh
uv run extract.py honest
uv run score.py honest         # filled in anyway: 2 of 17, and Noah's question is a question
```

## Part 4. Check it, then retry once (4.4)
### Step 9. Our own checks → `validate_return.py`, `extraction_check.py`
`fixable()`: the information is on the form and the record has it wrong. `for_a_person()`: the form itself is the problem.
```sh
uv run extraction_check.py     # 7 checks, no AI
```
### Step 10. The retry
The follow-up request holds three things: the form, the failed record, the exact errors. In the honest run 6 records were
retried: 5 came back right. Liam's order number `1002` came back as null, so a person gets it.

### Step 11. What no retry can fix → `ask_again.py`
```sh
uv run ask_again.py            # Theo's note has no order number. After a retry: still None
```

## Part 5. Rules and examples (4.2)
### Step 12. Format rules
```sh
uv run extract.py rules        # 2 retries instead of 6
```
### Step 13. Three examples
```sh
uv run extract.py examples
uv run score.py examples       # 63 of 66 right, 0 of 17 filled in
```
Each example has a form, a record and a **why**.

## Part 6. Hundreds of forms (4.5, 5.5)
### Step 14. Batches → `batch_requests.py`
```sh
uv run batch_requests.py       # builds and checks 12 requests. NOT SENT: that needs an API key
```
Half the price, up to 24 hours, results in any order (match by `custom_id`), no promise about speed. For nightly piles,
never for someone who is waiting. Send again only what failed. Our tools run on our side, so a batch request can ask for
a tool call but can't run it and continue: perfect for extraction, where the call is the answer.

### Step 15. Calibrate → `review_queue.py`
```sh
uv run review_queue.py
```
63 of 66 is 95%. But the reason code is right on 9 of 11 forms: 82%. Look at every field and every document type. At a
confidence of 0.8 or more, 59 of 66 values are left, and none is wrong. That number comes from labeled forms, for this
prompt and this model. Change either one, and calibrate again.

### Step 16. Who checks what
4 returns are automatic, 7 go to a person (the most doubtful first), and a person also checks a random sample of the
automatic ones: one of every document type.

## Part 7. Practice questions (our own, not from the exam)
The 10 questions are in the video (Part 7), with answers, explanations and a rule to remember for each.

---

## Try it yourself (3 exercises)

**1. A field that can be empty.** Add a nullable `phone` field to the honest tool. Run only the scoring afterward: what
would you have to add to `forms/labels.json` first?
*Hint:* a nullable field has a type list. A label is what a person wrote down before the model ran.

**2. One more check.** Maple never takes back more items than were ordered. Add that check to `validate_return.py`. Is it
fixable, or for a person? Add a line to `extraction_check.py`, and run it with no AI.
*Hint:* `ORDERS[order_id]["items"]` is a list.

**3. A stricter threshold.** Run `uv run review_queue.py honest`. Is 0.8 still a good threshold? Find a wrong value with a
high confidence, and say what you learn from it.
*Hint:* the table at the top. No AI needed: the records are saved in `results/`.

### Solutions
<details><summary>1. A field that can be empty</summary>

```python
"phone": {"type": ["string", "null"], "description": "The phone number on the form; null if there is none"},
```
None of our forms has a phone number, so every label is null. Without labels you can't measure anything, so label first.
(We didn't run the extraction for this exercise.)
</details>

<details><summary>2. One more check</summary>

```python
# in for_a_person(): asking again can't change what the customer wrote
if order and sum(i["quantity"] for i in record["items"]) > len(order["items"]):
    reasons.append("more items than we sent")
```
For a person. Careful with Ella's two left boots: Claude recorded them as two items, the order says one pair. A rule like
this one needs a unit ("pair"), or it sends good forms to a person.
</details>

<details><summary>3. A stricter threshold</summary>

In the honest run, at 0.8 there are still wrong values: Liam's reason code has 0.85 and Nora's 0.80. A threshold belongs to
one prompt and one model. Choose it from labeled forms, and choose it again after every change.
</details>

New words from this episode are in the course [GLOSSARY.md](../GLOSSARY.md); a one-page review is in [cheatsheet.md](cheatsheet.md).
Every real output is in [output.txt](output.txt).

## Next: Episode 8 of 10, a multi-agent research team
A coordinator and its subagents: who gets which task, what they must be told, and where every claim came from.
