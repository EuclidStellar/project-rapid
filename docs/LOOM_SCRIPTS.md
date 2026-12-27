# Loom scripts, about 5 minutes each

Record screen share, camera on if comfortable. Energy matters more than
polish. Do not read word for word, hit the beats.

## Video 1: how I built it

0:00 Hook. "The prospect is NVIDIA Marketplace. The pain is applications
engineers answering repeat questions. My job was to turn 20 datasheets
into a catalogue an agent can filter, compare and cite, without letting
it invent numbers."

0:40 First principles. Show the Catalogue sheet. "Customers filter on
typed numbers, so memory, TOPS, watts, port counts and temps are
numbers. Incomparable numbers do not share a column: base vs Super mode,
INT8 TOPS vs FP4 TFLOPS, device temp vs module temp. Blank means not
stated, never zero."

1:40 Pipeline. Show code briefly, then run it. "Deterministic geometry
extraction, spec type, attribute, value by x position. No LLM calls in
the pipeline. 466 spec rows, every value keeps datasheet and page in the
Sources sheet."

2:40 Agent. Run two queries live, the filter and the refusal. "The
refusal is the product. Price is not in any datasheet, so the agent says
so and routes to sales with a shortlist."

3:40 What fell short. "Extraction leans on this table layout. A different
manufacturer layout needs a profile or it fails silently. Summary line
facts are not mined. Cross datasheet disagreements are not reconciled
yet. Units are parsed, not fully normalised."

4:30 Automate further. "Layout profiles per manufacturer, schema mapping
with a human gate, coverage and drift checks per run, provenance
everywhere, and these 5 queries as a regression eval set with refusal
and basis trap cases."

Close. "One workflow end to end, honest about its edges. That is how I
would deploy this with a customer."

## Video 2, simulated demo call for NVIDIA Marketplace

Audience: Director of Applications Engineering plus 2 from Sales.
You are Rapidflare, showing their agent on their products.

0:00 Their problem. "Your applications engineers spend the day on repeat
questions: which product fits, how two compare, where a value is in a
datasheet. Customers who cannot pick a product email you instead. This
agent answers from your own catalogue, with the source attached."

0:50 Lookup. Run query 1. Point at the citation. "Every value traces to
a datasheet page. Your engineers can verify in one click."

1:40 Compare. Run query 2. "Base and Super mode kept apart, so nobody
quotes a Super number for a base power budget."

2:30 Filter. Run query 3. "Two systems fit. One is EOL, one temp rating
needs airflow. The agent flags both before your team quotes. A generic
chatbot would have listed both as equal."

3:30 Recommend. Run query 4. "Most compute and memory, with the FP4 vs
TOPS basis stated plainly, and the next questions your team would ask."

4:20 Refusal and close. Run query 5. "Price and lead time are not in
the datasheets, so it refuses and hands sales a shortlist instead of
inventing a number. That is why Rapidflare: verified, source traced
answers your engineers can stand behind, on thousands of datasheets,
not 20."
