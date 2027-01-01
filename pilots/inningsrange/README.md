# InningsRange

[Sports Data Pilots](../../README.md) · 10 / 20 · Python package 0.1.1

Estimate a T20 first-innings score distribution at six or ten overs.

**Research preview 0.1.1 · Empirical pilot.** Training and inference must use the same landmarks and competition rules. Rain-curtailed matches and innings already over at the landmark are outside scope.

## Use the tool

In this pilot directory, use an isolated Python 3.10 environment. Install once and run the offline example.

~~~shell
python -m pip install .
python example.py
~~~

### Try a different input

Edit [example.py](example.py) and run it again. The example uses synthetic data.

~~~python
from inningsrange import demo, run

data = demo()
data["query"] = [[10, 82, 2]]
result = run(data)
print(result[0])
~~~

Use an ongoing first innings at exactly 6 or 10 completed overs. Here a team has 82 runs and has lost two wickets. The three outputs describe the predicted final total in runs. Check empirical coverage before relying on the outer quantiles.

### Input

train contains [completed overs, runs, wickets lost, final score]. query contains the first three values. Use scheduled 20-over matches.

### Run with your own JSON file

Export a template, replace its synthetic values with your own data, then run the second command. Use UTF-8 and JSON `null` for any permitted missing values.

~~~shell
python -m inningsrange --example --output sample.json
python -m inningsrange sample.json --output report.json
~~~

Each run computes the result from the supplied data. No model weights or source datasets are bundled. Keep sensitive data and output files outside version control. Test the method on independent observations before using it for decisions.

### Method

Three quantile regressions model the remaining runs. Sort fitted quantiles to repair crossings and add the current score back.

## Evaluation

MAE was 21.67 runs compared with 24.58 for the run-rate projection. The central 80% interval covered only 69.5% of outcomes. Recalibrate before relying on these bounds.

Cricsheet IPL JSON (ODC-By 1.0, https://cricsheet.org/downloads/ipl_json.zip). Train before 2023, test seasons 2023–2025. Pool eligible six- and ten-over landmarks. Exclude marked special outcomes and unfinished innings. Compare a linear run-rate projection.

The results below are from [benchmark.py](benchmark.py). The command-line example is a separate functional check. Obtain authorized inputs from the cited sources and use the local filenames shown below. [Input hashes](inputs.sha256) identify the exact files used. Changing data revisions can change the results.

~~~shell
python -m pip install -r requirements-test.txt
python -m pytest -q
python benchmark.py data/cricket.zip
~~~

~~~json
{
  "train": 1844,
  "test": 426,
  "mae": 21.672984059140752,
  "run_rate_mae": 24.57589984350548,
  "coverage80": 0.6948356807511737
}
~~~

## Sources and reuse

* [Source](https://cricsheet.org/downloads/)
* [Related work](https://cricsheet.org/licensing/)
* [Related work](https://ieeexplore.ieee.org/abstract/document/10355397)
* [ODC-By 1.0](https://opendatacommons.org/licenses/by/1-0/)

This pilot contains original code and aggregate metrics. Source datasets retain their own terms. Keep all raw files outside version control. The implementation and tests were developed with OpenAI Codex assistance. Use the evaluation scope above when reporting results.

## Citation and reuse

Cite [Sports Data Pilots](../../CITATION.cff) and identify this pilot by name. [Juhani Merilehto](https://github.com/juhanimerilehto) maintains the collection. [MIT](LICENSE) covers the software. Retain the copyright and permission notice when redistributing the code. External datasets and publications retain their own terms.
