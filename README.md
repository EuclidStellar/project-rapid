# NVIDIA Marketplace pre-sales demo

A pre-sales demo for NVIDIA Marketplace, which sells NVIDIA Jetson
modules and partner systems built on them. This repo turns 20
datasheet PDFs into one Excel catalogue an agent can filter, compare
and cite, then proves the agent on 5 demo queries.

Working demo: open index.html in the repo root, or run python -m http.server and visit http://localhost:8000

Demo Pack: docs/DEMO_PACK.md in this repo.

There are no LLM or AI model calls inside the ingestion pipeline.

## Run it

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
# Put the datasheet PDFs anywhere under data/datasheets/
.venv/bin/python src/pipeline.py
.venv/bin/python src/agent.py
```

Outputs:

- `output/nvidia_marketplace_catalogue.xlsx` - the catalogue, produced
  in a single run.
- `output/demo_queries.md` - the 5 demo queries with recorded answers.

## End to end workflow

```mermaid
flowchart LR
    A[20 datasheet PDFs] --> B[Geometry extraction<br/>spec type / attribute / value<br/>by x position, grouped by y]
    B --> C[466 spec rows<br/>each with datasheet + page]
    C --> D[Curated schema<br/>typed numbers, base vs Super,<br/>TOPS vs FP4 kept apart]
    D --> E[Excel catalogue<br/>Catalogue / Sources /<br/>Field Guide / Coverage QA]
    E --> F[Demo agent<br/>answers only from catalogue,<br/>cites source, refuses blanks]
    F --> G[5 demo queries<br/>lookup, compare, filter,<br/>recommend, cannot answer]
```

## Catalogue format and why

One row per product, 20 products. Four sheets:

- **Catalogue** - curated columns a customer actually filters on.
  Identity and lifecycle, AI performance, memory, compute, power, I/O
  counts, thermal, mechanical, certifications, plus the manufacturer's
  own summary and the source datasheet name.
- **Sources** - every extracted value, 466 rows, with spec type,
  attribute, raw value, source datasheet and source page. This is the
  provenance layer the agent cites.
- **Field Guide** - why each field group earned its column.
- **Coverage QA** - per product extraction counts, filled vs blank
  fields, warnings, and the known traps.

Design decisions, from first principles:

1. **Typed numbers where customers filter.** Memory GB, TOPS, power
   watts, port counts and temperatures are numbers, so "at least 2 PoE
   ports and 60 C" is a filter, not a reading exercise.
2. **Incomparable numbers do not share a column.** Base vs Super mode,
   INT8 TOPS vs FP4 TFLOPS, device operating temp vs module TTP temp.
   A generic chatbot that merges these produces confident wrong answers.
   That merge is the exact failure this demo is built to avoid.
3. **Blank means not stated.** Never zero, never No. Jetson Nano has no
   TOPS value in its datasheet, so the cell is blank and the agent must
   say so.
4. **Counts over flags.** Ethernet, PoE, USB, CAN, MIPI, GMSL, serial
   and DIO are counts because real questions have thresholds.
5. **Lifecycle is a first class field.** Three products are stated EOL.
   Recommending one without flagging it would burn trust on the call.
6. **The summary is context, not data.** The manufacturer's one-liner is
   kept verbatim for agent context, but typed fields win on conflict.

## Performance

Extraction is parallel across PDFs. Measured on this machine:

- 20 datasheets: extraction 0.25s, full run under 2s including Excel.
- 1,000 datasheets (the 20 repeated 50 times): extraction about 7s
  with 4 workers, about 142 PDFs per second, full run about 15s
  including a 23,300 row Sources sheet. Single worker extraction was
  about 9.3s, so extraction is not the bottleneck at scale, Excel
  writing is. For tens of thousands of datasheets I would stream the
  Sources sheet with a write-only workbook and chunk by manufacturer.

Run `python src/pipeline.py --workers 8` to tune parallelism.

## Where extraction fell short

- **It leans on this table layout.** Extraction buckets words by x
  position into spec type, attribute and value. A datasheet with a
  different column layout, a two column spec list, or specs buried in
  prose and footnotes would need a layout profile per manufacturer, or
  a fallback parser. The failure mode to guard is silent: values landing
  in the wrong column look plausible.
- **Wrapped lines are handled, merged cells are a risk.** Continuation
  lines are joined to the current row. A value that spans rows, or a
  footnote marker attached to a number, would need explicit rules.
- **Units are parsed, not normalised beyond the schema.** Ranges become
  min and max. Mixed units across manufacturers, for example mW vs W or
  inches vs mm, would need a unit normalisation layer with the raw value
  kept beside it, which the Sources sheet already supports.
- **Summary text is not mined.** Some facts live only in the one-liner,
  for example a price for the Orin Nano Super Developer Kit or lifecycle
  years for IGX Orin. I deliberately did not promote summary claims into
  typed fields without a spec row behind them. That is a judgement call
  worth revisiting with the customer.
- **No cross datasheet reconciliation.** If a partner system datasheet
  and the module datasheet disagree on TOPS, both values stand with
  their sources. Detecting and surfacing disagreement is the next layer.

Where an LLM would have helped, outside the pipeline constraint: mapping
free text attribute names from new manufacturers onto the curated schema,
reading prose specs and footnotes, and drafting the field guide for a new
product category. Inside the pipeline, deterministic extraction is the
right default for values a customer will filter on, because every value
can be traced and re-run byte for byte.

## Reviewing my own catalogue

- Coverage is uneven by design of the source material. Partner systems
  carry 43 to 52 spec rows, NVIDIA modules 10 to 21. The catalogue makes
  that visible instead of papering over it.
- I would add a stated vs derived flag if any field ever gets computed,
  for example TOPS per watt, so derived numbers never masquerade as
  datasheet values.
- I would split certifications into one column per scheme once there are
  enough products to filter on CE, FCC or EN50155 directly.
- The agent should ask one clarifying question on module vs finished
  system earlier. Half the catalogue needs a carrier board.

## Automating this for many companies

1. **Layout profiles per manufacturer.** Detect the table geometry once,
   store the profile, reuse it for thousands of datasheets. New layout
   goes to a review queue, never silently into the catalogue.
2. **Schema mapping with a human gate.** New attribute names get proposed
   mappings, a person approves them once, then the mapping is code.
3. **Coverage and drift checks per run.** Spec rows per product, blank
   rate per field, conflicting values, and summary vs table mismatches
   as a QA report, like the Coverage QA sheet here.
4. **Provenance everywhere.** Every value keeps datasheet and page, so a
   customer dispute is a lookup, not an argument.
5. **Agent evals from real questions.** The 5 demo queries become a
   regression set. Add refusal cases and basis trap cases, run them on
   every catalogue rebuild.

## Files

- `src/pipeline.py` - ingestion pipeline, no LLM calls.
- `src/agent.py` - deterministic demo agent over the catalogue.
- `docs/AGENT_PROMPT.md` - same agent behaviour as a prompt for Claude or
  ChatGPT with the catalogue attached.
- `docs/DEMO_PACK.md` - the Demo Pack for the sales rep.
- `output/nvidia_marketplace_catalogue.xlsx` - generated catalogue.
- `output/demo_queries.md` - recorded demo answers.

Datasheet PDFs are not committed. Put them under
`data/datasheets/` to re-run.
