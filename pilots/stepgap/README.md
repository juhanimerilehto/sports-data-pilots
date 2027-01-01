# StepGap

[Sports Data Pilots](../../README.md) · 03 / 20 · Python package 0.1.1

Estimate daily step totals and peak-hour uncertainty across a missing block.

**Research preview 0.1.1 · Artificial missing blocks in recorded step profiles.** Donor spreads are sensitivity summaries without nominal coverage guarantees. Missing periods may be systematically more active. Peak ties select the first bin.

## Use the tool

In this pilot directory, use an isolated Python 3.10 environment. Install once and run the offline example.

~~~shell
python -m pip install .
python example.py
~~~

### Try a different input

Edit [example.py](example.py) and run it again. The example uses synthetic data.

~~~python
from stepgap import demo, run

data = demo()
data["day"] = [20, None, 780, 370, 48]
result = run(data)
print(result["median_bins"])
~~~

Leave at least two bins observed. In Python use None for a gap and 0 for measured inactivity. The demo has five bins. For a full day, supply 24 hourly bins per profile. The total quantiles are the 5th, 50th and 95th percentiles across reconstructed totals.

### Input

donors is a matrix of complete step profiles. day is a partly observed profile with null gaps. Each bin is one clock hour by default. Keep all profiles on the same time grid.

### Run with your own JSON file

Export a template, replace its synthetic values with your own data, then run the second command. Use UTF-8 and JSON `null` for any permitted missing values.

~~~shell
python -m stepgap --example --output sample.json
python -m stepgap sample.json --output report.json
~~~

Each run computes the result from the supplied data. No model weights or source datasets are bundled. Keep sensitive data and output files outside version control. Test the method on independent observations before using it for decisions.

### Method

Find the closest donor days on observed log counts. Draw complete missing blocks together, preserving their internal correlation. Return empirical quantiles and possible peak bins.

## Evaluation

With four hours hidden, median-based total predictions from neighbouring profiles missed by 1,874 steps on average versus 2,220 for the unconditional gap median. The 90% donor range covered 82.6% of totals. The timing of the peak was off by 1.34 hours on average.

NHANES minute-level steps 1.0.3 (PhysioNet, CC0). Use nhanes_1440_scrfsteps.csv.xz and nhanes_1440_PAXPREDM.csv.xz. Take the first complete 09:00–18:59 wear window per person, up to 1,000 people. Hold out IDs divisible by five. Mask 1, 2 and 4 hours in rotation. Totals refer to this ten-hour window. The step algorithm is a proxy reference.

The results below are from [benchmark.py](benchmark.py). The command-line example is a separate functional check. Obtain authorized inputs from the cited sources and use the local filenames shown below. [Input hashes](inputs.sha256) identify the exact files used. Changing data revisions can change the results.

~~~shell
python -m pip install -r requirements-test.txt
python -m pytest -q
python benchmark.py data/steps.xz data/wear.xz
~~~

~~~json
{
  "train": 765,
  "test": 235,
  "hours": {
    "1": {
      "mae": 618.5510638297873,
      "median_gap_mae": 699.4893617021277,
      "interval_coverage": 0.8,
      "peak_mae_hours": 0.13617021276595745
    },
    "2": {
      "mae": 1019.4255319148937,
      "median_gap_mae": 1222.931914893617,
      "interval_coverage": 0.851063829787234,
      "peak_mae_hours": 0.548936170212766
    },
    "4": {
      "mae": 1873.8978723404255,
      "median_gap_mae": 2219.731914893617,
      "interval_coverage": 0.825531914893617,
      "peak_mae_hours": 1.3404255319148937
    }
  }
}
~~~

## Sources and reuse

* [Source](https://physionet.org/content/minute-level-step-count-nhanes/1.0.3/)
* [Related work](https://pmc.ncbi.nlm.nih.gov/articles/PMC6707749/)
* [Related work](https://github.com/wadpac/GGIR)

This pilot contains original code and aggregate metrics. Source datasets retain their own terms. Keep all raw files outside version control. The implementation and tests were developed with OpenAI Codex assistance. Use the evaluation scope above when reporting results.

## Citation and reuse

Cite [Sports Data Pilots](../../CITATION.cff) and identify this pilot by name. [Juhani Merilehto](https://github.com/juhanimerilehto) maintains the collection. [MIT](LICENSE) covers the software. Retain the copyright and permission notice when redistributing the code. External datasets and publications retain their own terms.
