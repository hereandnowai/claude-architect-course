# Rules that matter: Episode 7 of 10, structured data extraction

One screen to review before the exam (task statements 4.2–4.5, 5.5). Our own summary of the public exam guide.

| Whenever… | …the right answer is |
|---|---|
| a program needs data from a text | an **extraction tool with a JSON schema**; the tool call's input is the record. |
| the model must not answer in text | guide: `tool_choice: "any"` (some tool) or a named tool (this tool). Today: some newer models accept only `auto` / `none` → `strict: true` or structured outputs. |
| the document type is unknown and you have several schemas | `tool_choice: "any"`: it must call a tool, and picks which one. |
| one extraction must run before everything else | force **that** tool by name. |
| the form may not have the value | a **nullable** field. A required field that can't be empty invites a made-up value. |
| a category is ambiguous / new | `unclear` in the enum / `other` + a detail field. |
| the data fits the schema | it can still be **wrong**: semantic errors need your own checks. |
| totals or two parts of a form may disagree | `stated_total` next to `calculated_total`, and `conflict_detected`. |
| a record fails a check | **one follow-up** with the document, the failed record and the exact errors. |
| the information isn't in the document | **no retry**: a person, or another source. |
| reviewers keep dismissing findings | a `detected_pattern` field, so you can see which pattern causes the false alarms. |
| values come in many formats | **format rules** in the prompt, next to the schema. |
| judgment is inconsistent | **2–4 few-shot examples** with the reason for each decision (Anthropic's docs today: 3–5). |
| nobody is waiting for the answer | **Message Batches**: half the price, up to 24 hours, no promise about speed. Someone is waiting: a normal request. |
| part of a batch failed | send again **only the failed `custom_id`s**, with a fix (like splitting a document that was too long). |
| you promise an answer in 30 hours | time between batches + 24 hours must fit: a batch every 4 hours leaves 2 to spare. |
| before a large batch | refine the prompt on a **small sample** first. |
| overall accuracy looks great | check it **by document type and by field** before you remove human review. |
| you want to trust confidence | **field-level** scores, with a threshold **calibrated on labeled documents**. |
| records are accepted automatically | a person still checks a **stratified random sample** of them. |
| reviewers have little time | route low confidence, contradictions and missing values to them **first**. |

No API key in this course: Message Batches and `tool_choice` are explained from the official docs and were not run on Claude's API.
