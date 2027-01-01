# SensorSwap

[Sports Data Pilots](../../README.md) · 14 / 20 · Python package 0.1.1

Audit wrist, chest and ankle channel order.

**Research preview 0.1.1 · Controlled perturbations of real observations.** The synthetic swap test measures channel permutations. Mounting angle and physical dislodgement are different failure modes.

## Use the tool

In this pilot directory, use an isolated Python 3.10 environment. Install once and run the offline example.

~~~shell
python -m pip install .
python example.py
~~~

### Try a different input

Edit [example.py](example.py) and run it again. The example uses synthetic data.

~~~python
from sensorswap import demo, run

data = demo()
wrist, chest, ankle = data["query"][0]
data["query"] = [[chest, ankle, wrist]]
result = run(data)
print(result[0])
~~~

Use synchronized windows and identical units for all three devices. The output names the likely location of each input stream in the supplied order. A small margin means the next permutation was nearly as likely. Verify labels before reordering any files.

### Input

train and query contain windows with axes [three devices, time samples, three acceleration axes]. Training devices must be in wrist, chest, ankle order. Query order is unknown.

### Run with your own JSON file

Export a template, replace its synthetic values with your own data, then run the second command. Use UTF-8 and JSON `null` for any permitted missing values.

~~~shell
python -m sensorswap --example --output sample.json
python -m sensorswap sample.json --output report.json
~~~

Each run computes the result from the supplied data. No model weights or source datasets are bundled. Keep sensitive data and output files outside version control. Test the method on independent observations before using it for decisions.

### Method

Model orientation and signal energy with a forest, then maximize joint log probability over all six permutations. A margin between the two best assignments helps prioritize review.

## Evaluation

Across 94 windows with known permutations, 93 assignments were exactly correct. No unchanged window triggered an alert in this small sample. Physical sensor swaps remain untested.

UCI PAMAP2, CC BY 4.0. Protocol sessions. Train participants 101–106, evaluate the remaining participants. Every 25 seconds take five seconds of finite ±16g acceleration. Rotate through the six known channel orders.

The results below are from [benchmark.py](benchmark.py). The command-line example is a separate functional check. Obtain authorized inputs from the cited sources and use the local filenames shown below. [Input hashes](inputs.sha256) identify the exact files used. Changing data revisions can change the results.

~~~shell
python -m pip install -r requirements-test.txt
python -m pytest -q
python benchmark.py data/pamap.zip
~~~

~~~json
{
  "train": 260,
  "test": 94,
  "exact_order": 0.9893617021276596,
  "false_alarm": 0.0
}
~~~

## Sources and reuse

* [Source](https://archive.ics.uci.edu/dataset/231/pamap2+physical+activity+monitoring)
* [Related work](https://pubmed.ncbi.nlm.nih.gov/38318391/)
* [Dataset attribution license](https://creativecommons.org/licenses/by/4.0/)

This pilot contains original code and aggregate metrics. Source datasets retain their own terms. Keep all raw files outside version control. The implementation and tests were developed with OpenAI Codex assistance. Use the evaluation scope above when reporting results.

## Citation and reuse

Cite [Sports Data Pilots](../../CITATION.cff) and identify this pilot by name. [Juhani Merilehto](https://github.com/juhanimerilehto) maintains the collection. [MIT](LICENSE) covers the software. Retain the copyright and permission notice when redistributing the code. External datasets and publications retain their own terms.
