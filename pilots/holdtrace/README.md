# HoldTrace

[Sports Data Pilots](../../README.md) · 12 / 20 · Python package 0.1.1

Rank missing climbing holds using route-specific movement sequences.

**Research preview 0.1.1 · Controlled perturbations of real observations.** Input consists of annotated contacts. Visibility without contact annotations cannot be inferred. No computer vision or automatic correction. Unseen holds cannot be proposed.

## Use the tool

In this pilot directory, use an isolated Python 3.10 environment. Install once and run the offline example.

~~~shell
python -m pip install .
python example.py
~~~

### Try a different input

Edit [example.py](example.py) and run it again. The example uses synthetic data.

~~~python
from holdtrace import demo, run

data = demo()
data["sequence"] = [1, 2, None, 7]
result = run(data)
print(result[0])
~~~

Keep the route, limb and hold numbering consistent across tracks. Mark one gap with None in Python. The top row gives the highest ranked hold. Scores sum to one over holds observed during training. Verify the suggestion against the recording.

### Input

train is a list of hold-ID sequences for one route. sequence is an observed track with a single missing contact encoded as null. Use separate tracks per hand or foot.

### Run with your own JSON file

Export a template, replace its synthetic values with your own data, then run the second command. Use UTF-8 and JSON `null` for any permitted missing values.

~~~shell
python -m holdtrace --example --output sample.json
python -m holdtrace sample.json --output report.json
~~~

Each run computes the result from the supplied data. No model weights or source datasets are bundled. Keep sensitive data and output files outside version control. Test the method on independent observations before using it for decisions.

### Method

A smoothed bidirectional Markov bridge ranks the hidden hold by predecessor and successor evidence. Scores are normalized across the training vocabulary.

## Evaluation

The model restored 77.6% of 732 hidden interior contacts, compared with 9.7% for a route-and-limb mode. This is a constrained reconstruction task with both adjacent contacts visible.

The Way Up, Zenodo 15196867, CC BY 4.0. Use the 22 holdUsage.csv files, flattening the folder separator to an underscore. Leave one participant out per route and limb. Mask each interior contact independently. This assesses simulated omissions on real annotated sequences.

The results below are from [benchmark.py](benchmark.py). The command-line example is a separate functional check. Obtain authorized inputs from the cited sources and use the local filenames shown below. [Input hashes](inputs.sha256) identify the exact files used. Changing data revisions can change the results.

~~~shell
python -m pip install -r requirements-test.txt
python -m pytest -q
python benchmark.py data/p1_green_holdUsage.csv data/p1_orange_holdUsage.csv data/p2a_green_holdUsage.csv data/p2a_orange_holdUsage.csv data/p2b_green_holdUsage.csv data/p2b_orange_holdUsage.csv data/p3_green_holdUsage.csv data/p3_orange_holdUsage.csv data/p4_green_holdUsage.csv data/p4_orange_holdUsage.csv data/p5_green_holdUsage.csv data/p5_orange_holdUsage.csv data/p6_green_holdUsage.csv data/p6_orange_holdUsage.csv data/p7_green_holdUsage.csv data/p7_orange_holdUsage.csv data/p8_green_holdUsage.csv data/p8_orange_holdUsage.csv data/p9_green_holdUsage.csv data/p9_orange_holdUsage.csv data/p10_green_holdUsage.csv data/p10_orange_holdUsage.csv
~~~

~~~json
{
  "masked": 732,
  "top1": 0.7759562841530054,
  "mode_accuracy": 0.09699453551912568
}
~~~

## Sources and reuse

* [Source](https://zenodo.org/records/15196867)
* [Dataset attribution license](https://creativecommons.org/licenses/by/4.0/)

This pilot contains original code and aggregate metrics. Source datasets retain their own terms. Keep all raw files outside version control. The implementation and tests were developed with OpenAI Codex assistance. Use the evaluation scope above when reporting results.

## Citation and reuse

Cite [Sports Data Pilots](../../CITATION.cff) and identify this pilot by name. [Juhani Merilehto](https://github.com/juhanimerilehto) maintains the collection. [MIT](LICENSE) covers the software. Retain the copyright and permission notice when redistributing the code. External datasets and publications retain their own terms.
