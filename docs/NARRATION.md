# Narration scripts

## Video 1: how I built it

### Slide 1
Hi, I am Gaurav. The prospect is NVIDIA Marketplace. They sell Jetson modules and partner systems built on them, and their applications engineers spend most of the day answering repeat questions. Which product fits a spec, how two products compare, and where a value is in a datasheet. So I built a pre-sales demo that turns twenty datasheets into a catalogue an agent can filter, compare, and cite.

### Slide 2
I started from first principles. Customers filter on typed numbers, so memory, TOPS, watts, port counts, and temperatures are numbers in the catalogue, not prose. Incomparable numbers do not share a column. Base mode and Super mode are separate. INT8 TOPS and FP4 TFLOPS are separate. Device operating temperature and module temperature are separate. And a blank cell means the datasheet did not state it. It never means zero, and it never means no.

### Slide 3
The pipeline is deterministic Python. It extracts the spec table by geometry, spec type, attribute, and value, grouped by position on the page. There are no LLM calls inside the pipeline, as the brief required. Twenty datasheets produced four hundred and sixty six spec rows, and every value keeps its source datasheet and page number in the Sources sheet. Extraction runs in parallel, about one hundred and forty PDFs per second on this machine, and a thousand datasheets finish end to end in about fifteen seconds.

### Slide 4
The agent answers only from the catalogue. Here is a filter query. At least two MIPI cameras, PoE, and operation up to at least sixty degrees. Two systems fit. The Aetina temperature rating depends on power mode. The Seeed system is end of life and its temperature rating requires airflow. The agent flags both before anyone quotes. A generic chatbot would list both as equal, and that is exactly how trust gets burned on a sales call.

### Slide 5
And here is the refusal. Price, lead time, and warranty appear in none of the twenty datasheets. So the agent refuses, plainly, and offers a spec shortlist to hand to sales instead. Anyone can demo a fluent answer. We demo an answer that knows where it came from, and knows when to stop.

### Slide 6
Where did it fall short? Extraction leans on this table layout. A different manufacturer layout needs a layout profile, or it can fail silently. Facts that live only in the summary line are not mined into typed fields. Cross datasheet disagreements are surfaced with sources, not reconciled yet. To automate for many companies, I would add layout profiles per manufacturer, schema mapping with a human approval gate, coverage and drift checks on every run, and these five queries as a regression eval set, including refusal and basis trap cases. One workflow, end to end, honest about its edges. That is how I would deploy this with a customer. Thank you.

## Video 2, simulated demo call for NVIDIA Marketplace

### Slide 1
Thank you for the time. Your applications engineers spend the day on repeat questions, and customers who cannot pick the right product email you instead of buying. So we built this agent on your own products, from your own datasheets. Every answer carries its source, so your engineers can verify it in one click. Let me show you.

### Slide 2
First, a simple lookup. Memory, bandwidth, and power envelope for the Jetson AGX Orin sixty four gigabyte. Sixty four gigabytes of LPDDR5, two hundred and four point eight gigabytes per second, fifteen to sixty watts, each value cited to the datasheet page. No hunting through PDFs.

### Slide 3
Second, a comparison. Orin NX sixteen gigabyte against Orin Nano eight gigabyte. Memory, TOPS in base and Super mode, bandwidth, and power, side by side. Base and Super are kept apart, so nobody quotes a Super mode number against a base power budget. The agent also gives a clear pick for each constraint.

### Slide 4
Third, filtering by requirements. A finished system, at least two MIPI cameras, PoE for the cameras, operation up to sixty degrees. Two systems fit, and the agent immediately flags that the Aetina temperature rating depends on power mode, while the Seeed system is end of life and its rating requires airflow. That is the difference between a demo and a tool your team can quote from.

### Slide 5
Fourth, a recommendation. A humanoid robot that wants the most AI compute and memory. The agent starts with Jetson AGX Thor T5000, one hundred and twenty eight gigabytes, states the FP4 and TOPS figures separately because they are different precisions, and asks about power budget, thermal design, and module versus finished system before concluding.

### Slide 6
Finally, the question every customer asks. Price and lead time for five hundred units. That information is not in the datasheets, so the agent refuses and routes it to sales with a shortlist attached, instead of inventing a number. That is why Rapidflare. Verified, source traced answers your engineers can stand behind, across thousands of datasheets, not twenty. We would love to run this on your full catalogue next.
