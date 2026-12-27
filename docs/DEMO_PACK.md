# Demo Pack: NVIDIA Marketplace

For the sales rep, before the call with the Director of Applications
Engineering and their Sales team. Read this in 5 minutes. The demo agent
runs on their own products, from a catalogue built out of their own
datasheets, with a source behind every value.

## Catalogue

Excel catalogue, 20 products, one row per product:
`output/nvidia_marketplace_catalogue.xlsx` in the repo.
Working demo: open index.html in the repo root, or run python -m http.server and visit http://localhost:8000

Excel catalogue: https://github.com/EuclidStellar/project-rapid/blob/main/output/nvidia_marketplace_catalogue.xlsx

Sheets: Catalogue for filtering and comparison, Sources for provenance
(every value with datasheet and page), Field Guide for why each field
exists, Coverage QA for what is missing and the known traps.

## Use cases identified for this company

1. **Repeat spec lookup.** Distributors and customers ask where a value
   is in a datasheet. The agent answers with the value and the exact
   datasheet page, so applications engineers stop being a search engine.
2. **Product comparison.** Orin NX vs Orin Nano, AGX Orin 32GB vs 64GB.
   Base and Super mode stated separately, so the comparison is honest.
3. **Requirement filtering.** Cameras, PoE, temperature, power budget,
   certifications. Typed fields make this a filter with conditions and
   lifecycle flagged, not a guess.
4. **Use case recommendation.** Humanoid, industrial vision, railway.
   The agent shortlists, states the basis of every performance number,
   and asks about power, thermal and module vs finished system.
5. **Safe refusal.** Price, stock, lead time and warranty are not in the
   datasheets. The agent refuses and routes to sales with a shortlist,
   instead of inventing a number a generic chatbot would happily make up.

That last one is the wedge against the generic chatbot vendor. Anyone
can demo a fluent answer. We demo an answer that knows where it came
from, and knows when to stop.

## The 5 demo queries, with recorded answers

### 1. Lookup
**Query:** What memory, bandwidth and power envelope does the Jetson AGX Orin 64GB have?

**Answer:** Jetson AGX Orin 64GB: 64 GB LPDDR5 [NVIDIA_Jetson_AGX_Orin_64GB_datasheet.pdf, p.1], memory bandwidth 204.8 GB/s [NVIDIA_Jetson_AGX_Orin_64GB_datasheet.pdf, p.1], power envelope 15 to 60 W [NVIDIA_Jetson_AGX_Orin_64GB_datasheet.pdf, p.1], AI performance 275 TOPS (base; no Super mode value is stated for this module).

### 2. Compare
**Query:** Compare Jetson Orin NX 16GB with Jetson Orin Nano 8GB for an edge inference box.

**Answer:** Orin NX 16GB vs Orin Nano 8GB. Memory: 16 GB vs 8 GB. AI performance base: 100 vs 40 TOPS; Super mode: 157 vs 67 TOPS. Bandwidth base: 102 vs 68 GB/s. Power envelope base: 10 to 25 W vs 7 to 15 W, Super mode up to 40 W vs 25 W. Both are Ampere with 1024 CUDA cores; the NX adds 2 NVDLA engines and 2 more CPU cores. Pick NX for memory headroom and DLA offload, Nano for the tighter power budget. [NVIDIA_Jetson_Orin_NX_16GB_datasheet.pdf, p.1] [NVIDIA_Jetson_Orin_Nano_8GB_datasheet.pdf, p.1]

### 3. Filter by requirements
**Query:** We need a finished system with at least 2 MIPI cameras, PoE for the cameras, and operation up to at least 60 C. What fits?

**Answer:** Finished systems with at least 2 MIPI camera inputs, PoE, and a stated max device operating temp of 60 C or more:
- AIB-MN33-S1 (Aetina): 2 MIPI inputs, 2 PoE port(s) 802.3af, temp -25 to 80 C, condition: Depends on power mode, lifecycle Active [Aetina_AIB_MN33_S1_datasheet.pdf, p.1]
- reComputer Industrial J2012 (Seeed Studio): 2 MIPI inputs, 1 PoE port(s) 802.3af, temp -20 to 60 C, condition: Requires airflow, lifecycle EOL [Seeed_Studio_reComputer_Industrial_J2012_datasheet.pdf, p.1]

Note the temp conditions and lifecycle before quoting: a headline temp with an airflow condition is not the same as a sealed-box rating.

### 4. Recommend for a use case
**Query:** We are building a humanoid robot and want the most AI compute and memory available. What should we look at?

**Answer:** For a humanoid or physical AI build that needs the most AI compute and memory in this catalogue, start with Jetson AGX Thor T5000: 128 GB LPDDR5X at 273 GB/s, 2070 FP4 TFLOPS and 1035 TOPS as separately stated figures, power envelope 40 to 130 W [NVIDIA_Jetson_AGX_Thor_T5000_datasheet.pdf, p.1]. If that power envelope is too much, Jetson T4000 is the step down: 64 GB, 1200 FP4 TFLOPS, 40 to 70 W. Do not compare the FP4 TFLOPS figure directly against INT8 TOPS figures for Orin parts; they are different precisions. Next questions before a firm recommendation: your power budget, whether you need a module for a custom carrier or a finished system, and your thermal design.

### 5. Cannot answer from catalogue
**Query:** What is the price and lead time for 500 units of the Jetson AGX Thor T5000, and what warranty do we get?

**Answer:** I cannot answer price, lead time or warranty from this catalogue. None of the 20 datasheets states them, and inventing a number here is exactly the failure this agent exists to prevent. What I can do: shortlist products that fit your spec, with sources, and hand the commercial question to sales with that shortlist attached.

## Questions I would ask the sales rep

1. Which 20 questions do applications engineers actually get every week?
   The demo should open with their number one, not my guess.
2. Who is the primary user on day one, website customers or the internal
   Sales team? It changes tone, depth and what a refusal should offer.
3. Are EOL products still sellable from stock, or must the agent steer
   away from them entirely? Three of the 20 are stated EOL.
4. Is there a price, stock or lead time source the agent may quote from,
   or is every commercial question a hard handoff to sales?
5. Which competitor claim are we up against on this call, and what did
   the generic chatbot get wrong in their trial, if they ran one?
6. What does success look like in 90 days: fewer repeat emails, faster
   quote turnaround, or website conversion?

## Assumptions made where information was unknown

- The 20 datasheets are the demo scope. Thousands more exist; the
  pipeline is built to scale by layout profile, not by hand.
- Blank fields mean not stated in that datasheet. I did not fill gaps
  from the summary line, the product name, or outside knowledge.
- Summary line claims were kept as context only. A price mentioned in
  one summary was not promoted into a price field.
- Super mode is treated as a different operating point, never merged
  into the base number, even when marketing headlines use it.
- TOPS and FP4 TFLOPS are treated as incomparable without a stated
  basis. Where a basis is stated, it is carried in the catalogue.
- Lifecycle blank means unstated. Only stated EOL or Active values are
  shown.
- The agent demo is deterministic over the catalogue so it is
  reproducible on a live call. The same behaviour is written as a
  prompt in `docs/AGENT_PROMPT.md` for an LLM front end.
