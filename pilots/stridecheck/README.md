# StrideCheck

[Sports Data Pilots](../../README.md) · 11 / 20 · Python package 0.1.1

Estimate reliability of stride-level braking force predictions.

**Research preview 0.1.1 · Empirical pilot.** Error estimates may fail on new surfaces. A research tool for quality checks only. Force output units match the chosen training labels.

## Use the tool

In this pilot directory, use an isolated Python 3.10 environment. Install once and run the offline example.

~~~shell
python -m pip install .
python example.py
~~~

### Try a different input

Edit [example.py](example.py) and run it again. The example uses synthetic data.

~~~python
from stridecheck import demo, run

data = demo()
data["query"] = [[0.52, 0.27]]
result = run(data)
print(result[0])
~~~

Replace the two demo features with your own stride descriptors in the same order and units as training. Use distinct runner IDs for grouped evaluation. The predicted braking value and estimated error share the target units. A review flag identifies relatively high estimated error.

### Input

train rows contain [runner ID, stride feature vector, nonnegative braking target]. query contains feature vectors. Use at least three runners.

### Run with your own JSON file

Export a template, replace its synthetic values with your own data, then run the second command. Use UTF-8 and JSON `null` for any permitted missing values.

~~~shell
python -m stridecheck --example --output sample.json
python -m stridecheck sample.json --output report.json
~~~

Each run computes the result from the supplied data. No model weights or source datasets are bundled. Keep sensitive data and output files outside version control. Test the method on independent observations before using it for decisions.

### Method

Fit extra trees to a braking target. Learn expected absolute error with a second forest using out-of-runner residuals. Rank strides by predicted error for selective analysis.

## Evaluation

On 117 held-out overground strides, MAE was 0.0309 in source units. Retaining the half with the smallest expected error reduced MAE to 0.0265. Different athletes and surfaces change together in this test.

Baker et al., https://doi.org/10.5281/zenodo.16541185 (CC BY 4.0). Every third sorted stride per participant. Fit treadmill records for participant numbers ≤10 and test overground force plates for numbers >10. Target is magnitude of the negative peak of ap_grf in source units. Retain the lowest predicted errors at each fraction.

The results below are from [benchmark.py](benchmark.py). The command-line example is a separate functional check. Obtain authorized inputs from the cited sources and use the local filenames shown below. [Input hashes](inputs.sha256) identify the exact files used. Changing data revisions can change the results.

~~~shell
python -m pip install -r requirements-test.txt
python -m pytest -q
python benchmark.py data/run.zip
~~~

~~~json
{
  "train": 1380,
  "test": 117,
  "all_mae": 0.030893642424321403,
  "median_baseline_mae": 0.05888391391798914,
  "by_retained_fraction": {
    "0.5": 0.026528044917168217,
    "0.75": 0.02681925857006372,
    "0.9": 0.02666554832740975
  }
}
~~~

## Sources and reuse

* [Source](https://zenodo.org/records/16541185)
* [Related work](https://doi.org/10.1371/journal.pone.0330042)
* [Dataset attribution license](https://creativecommons.org/licenses/by/4.0/)

This pilot contains original code and aggregate metrics. Source datasets retain their own terms. Keep all raw files outside version control. The implementation and tests were developed with OpenAI Codex assistance. Use the evaluation scope above when reporting results.

## Citation and reuse

Cite [Sports Data Pilots](../../CITATION.cff) and identify this pilot by name. [Juhani Merilehto](https://github.com/juhanimerilehto) maintains the collection. [MIT](LICENSE) covers the software. Retain the copyright and permission notice when redistributing the code. External datasets and publications retain their own terms.
