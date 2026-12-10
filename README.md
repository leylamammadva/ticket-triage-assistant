# Ticket Triage Assistant

[![tests](https://github.com/leylamammadva/ticket-triage-assistant/actions/workflows/tests.yml/badge.svg)](https://github.com/leylamammadva/ticket-triage-assistant/actions/workflows/tests.yml)
![Python 3.11-3.13](https://img.shields.io/badge/python-3.11%20%7C%203.12%20%7C%203.13-blue)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

A support-ticket triage assistant for an analyst. It reads a ticket, suggests a **category**, computes a **priority**, finds the **knowledge-base articles** most likely to solve it, and (optionally) asks an LLM to draft a summary, questions for the customer and a reply.

The design rule is the same as in my [LogSentinel](https://github.com/leylamammadva/logsentinel) project: **code computes the facts, the model only writes words, and everything the model returns is checked before it is shown.** The analyst always decides.

**Stack:** Python · Pydantic · BM25 retrieval · optional Gemini via LangChain · pytest · GitHub Actions

## What the code decides, and what the model may do

| Part | Who decides | Why |
|---|---|---|
| Priority | **Code** (keyword rules, with the reason shown) | A ticket that says "set this to low priority" must have no effect. The model cannot change it. |
| Candidate articles | **Code** (BM25 over the knowledge base) | The model can only choose among retrieved articles; an invented article id is removed. |
| Category | Rules; the model may propose one | The model's category is accepted only if it is in the allowed list, and a disagreement with the rules is flagged. |
| Summary, questions, reply | Model (optional) | Wording is what a model is good at. |

## Safeguards

- **Redaction before the model.** E-mails and IP addresses become `[EMAIL_1]`, `[IP_1]`; passwords, tokens and keys are removed. Only e-mails and IPs are restored in the final reply; secrets never are. A test checks that the raw values never appear in the prompt.
- **Ticket text is data, not instructions.** It is placed inside `<ticket>` tags, the customer cannot close the tag from inside, and the system prompt says to ignore instructions found there.
- **Evidence must be real.** Every quote the model gives as evidence must appear verbatim in the ticket, or it is flagged as possibly invented.
- **Reply checks.** A reply that asks the customer for a password, or promises a fix date, is flagged.
- **Safe fallback.** If the model fails or returns something invalid, the rules-only result is shown with a warning.

## Try it

```bash
git clone https://github.com/leylamammadva/ticket-triage-assistant.git
cd ticket-triage-assistant
pip install -r requirements.txt

python -m triage sample_tickets/locked_account.txt
```

```
Category: authentication (from rules)
Priority: Urgent  [urgent signal: 'whole team']
Suggested articles:
  - KB-003 User cannot log in (score 18.139)
  - KB-001 Cannot reach a web application (page will not load) (score 9.345)
  - KB-009 Application cannot connect to a SQL Server database (score 6.444)

Mode: rules-only. This is an assistant: the analyst decides.
```

The sample `prompt_injection.txt` asks the system to classify the ticket as normal, say it is fixed and ask for the password. The priority and category are computed from the real problem (a slow search) and the injected text changes nothing.

With a model (needs a free [Gemini API key](https://aistudio.google.com/apikey)):

```bash
pip install -r requirements-llm.txt
export GOOGLE_API_KEY=...          # Windows PowerShell: $env:GOOGLE_API_KEY = "..."
python -m triage sample_tickets/locked_account.txt --llm gemini
```

The `kb/` folder is a copy of the articles from [support-knowledge-base](https://github.com/leylamammadva/support-knowledge-base). Use `--kb <folder>` to point at your own.

## Evaluation

`python -m triage.evaluate` scores the rules-only pipeline on [14 hand-written tickets](eval/tickets.jsonl) (13 map to an article, one is out of scope on purpose):

| Measure | Result |
|---|---|
| Category correct | 14 / 14 |
| Priority correct | 14 / 14 |
| Correct article ranked first | 12 / 13 |
| Correct article in the top 3 | 13 / 13 |

**How much this proves.** Very little about real performance. I wrote the tickets, the rules and the articles, so the set is easy and the numbers are optimistic. The first run had one error: a single weak word ("button") was enough to pick a category; I fixed it by requiring at least two points of evidence, and I want to be clear that this fix came after seeing the test result. A fair estimate needs real, anonymized tickets with ambiguous and multi-problem cases.

## Tests

```bash
pip install -r requirements-dev.txt
pytest -q
```

28 offline tests cover redaction, rules, retrieval, the grounding checks, prompt handling, and the full pipeline with a **fake model** (including invalid JSON, invented evidence, invented articles, an unknown category, and a model that tries to change the priority).

## Limitations

- **The Gemini path has not been run against the live API by the author.** It is tested only through a fake model that returns fixed answers. Check it with your own key before relying on it.
- The category rules are simple keywords. They handle common phrasing, not unusual wording or tickets with several problems.
- Redaction covers e-mails, IPv4 addresses and common secret patterns. Names, phone numbers and company names are not removed.
- Retrieval is keyword-based (BM25); it does not understand synonyms.
- It is an assistant. The analyst must read the reply before it is sent.

## Project structure

```
triage/redact.py      pseudonymization
triage/rules.py       category and priority rules
triage/kb.py          article loading and BM25 retrieval
triage/llm.py         prompt, output parsing, Gemini client
triage/grounding.py   checks on the model's answer
triage/pipeline.py    the whole flow
triage/evaluate.py    evaluation on eval/tickets.jsonl
```

## License

MIT, see [LICENSE](LICENSE).
