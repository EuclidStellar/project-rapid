# Demo queries and recorded answers

## Lookup

**Query:** What memory, bandwidth and power envelope does the Jetson AGX Orin 64GB have?

**Answer:** Jetson AGX Orin 64GB: 64 GB LPDDR5 [NVIDIA_Jetson_AGX_Orin_64GB_datasheet.pdf, p.1], memory bandwidth 204.8 GB/s [NVIDIA_Jetson_AGX_Orin_64GB_datasheet.pdf, p.1], power envelope 15 to 60 W [NVIDIA_Jetson_AGX_Orin_64GB_datasheet.pdf, p.1], AI performance 275 TOPS (base; no Super mode value is stated for this module).

## Compare

**Query:** Compare Jetson Orin NX 16GB with Jetson Orin Nano 8GB for an edge inference box.

**Answer:** Orin NX 16GB vs Orin Nano 8GB. Memory: 16 GB vs 8 GB. AI performance base: 100 vs 40 TOPS; Super mode: 157 vs 67 TOPS. Bandwidth base: 102 vs 68 GB/s. Power envelope base: 10 to 25 W vs 7 to 15 W, Super mode up to 40 W vs 25 W. Both are Ampere with 1024 CUDA cores; the NX adds 2 NVDLA engines and 2 more CPU cores. Pick NX for memory headroom and DLA offload, Nano for the tighter power budget. [NVIDIA_Jetson_Orin_NX_16GB_datasheet.pdf, p.1] [NVIDIA_Jetson_Orin_Nano_8GB_datasheet.pdf, p.1]

## Filter by requirements

**Query:** We need a finished system with at least 2 MIPI cameras, PoE for the cameras, and operation up to at least 60 C. What fits?

**Answer:** Finished systems with at least 2 MIPI camera inputs, PoE, and a stated max device operating temp of 60 C or more:
- AIB-MN33-S1 (Aetina): 2 MIPI inputs, 2 PoE port(s) 802.3af, temp -25 to 80 C, condition: Depends on power mode, lifecycle Active [Aetina_AIB_MN33_S1_datasheet.pdf, p.1]
- reComputer Industrial J2012 (Seeed Studio): 2 MIPI inputs, 1 PoE port(s) 802.3af, temp -20 to 60 C, condition: Requires airflow, lifecycle EOL [Seeed_Studio_reComputer_Industrial_J2012_datasheet.pdf, p.1]
Note the temp conditions and lifecycle before quoting: a headline temp with an airflow condition is not the same as a sealed-box rating.

## Recommend for a use case

**Query:** We are building a humanoid robot and want the most AI compute and memory available. What should we look at?

**Answer:** For a humanoid or physical AI build that needs the most AI compute and memory in this catalogue, start with Jetson AGX Thor T5000: 128 GB LPDDR5X at 273 GB/s, 2070 FP4 TFLOPS and 1035 TOPS as separately stated figures, power envelope 40 to 130 W [NVIDIA_Jetson_AGX_Thor_T5000_datasheet.pdf, p.1]. If that power envelope is too much, Jetson T4000 is the step down: 64 GB, 1200 FP4 TFLOPS, 40 to 70 W. Do not compare the FP4 TFLOPS figure directly against INT8 TOPS figures for Orin parts; they are different precisions. Next questions before a firm recommendation: your power budget, whether you need a module for a custom carrier or a finished system, and your thermal design.

## Cannot answer from catalogue

**Query:** What is the price and lead time for 500 units of the Jetson AGX Thor T5000, and what warranty do we get?

**Answer:** I cannot answer price, lead time or warranty from this catalogue. None of the 20 datasheets states them, and inventing a number here is exactly the failure this agent exists to prevent. What I can do: shortlist products that fit your spec, with sources, and hand the commercial question to sales with that shortlist attached.
