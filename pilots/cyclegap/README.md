# CycleGap

[Sports Data Pilots](../../README.md) · 01 / 20 · Python package 0.1.1

Reconstruct missing hourly bicycle counts with an abstention rule.

**Research preview 0.1.1 · Artificial gaps in recorded counts.** Offline reconstruction requires functioning nearby counters. Calendar drift can degrade coverage. Intervals measure model error against the recorded counter, including any undetected faults.

## Use the tool

In this pilot directory, use an isolated Python 3.10 environment. Install once and run the offline example.

~~~shell
python -m pip install .
python example.py
~~~

### Try a different input

Edit [example.py](example.py) and run it again. The example uses synthetic data.

~~~python
from cyclegap import demo, run

data = demo()
data["query"] = [[8, 0, 27, 21], [9, 0, None, None]]
result = run(data)
print([(row["estimate"], row["reason"]) for row in result])
~~~

Keep the same reference stations in the same columns. Reserve at least ten later hours with known targets for calibration. Read each estimate in crossings per hour. A missing estimate is a withheld result, never a zero. Check the reason before filling a gap.

### Input

train and calibration rows contain [hour, weekday, reference counter counts..., target count]. query rows omit the last column. Use null for missing reference readings. The optional max_width limits acceptable interval width in passages per hour.

### Run with your own JSON file

Export a template, replace its synthetic values with your own data, then run the second command. Use UTF-8 and JSON `null` for any permitted missing values.

~~~shell
python -m cyclegap --example --output sample.json
python -m cyclegap sample.json --output report.json
~~~

Each run computes the result from the supplied data. No model weights or source datasets are bundled. Keep sensitive data and output files outside version control. Test the method on independent observations before using it for decisions.

### Method

A histogram boosting model borrows strength from simultaneous counters. Scale holdout residuals by the square root of the predicted count plus one. Withhold estimates for sparse inputs and wide intervals.

## Evaluation

On accepted hours, mean absolute error ranged from 6.45 to 10.48 crossings per hour across three Helsinki stations. Of 26,257 eligible hours, 1,212 were withheld. Coverage varied from 90.0% to 98.1%. The weekday-hour comparison does not account for month or recent traffic.

Helsingin kaupunkiympäristön toimiala, Helsingin pyöräilijämäärät, CC BY 4.0. Train 2019–23, calibrate 2024, mask 2025 by station. Compare weekday-hour medians on the same accepted hours. Count only hours with at least three reporting references. The 2025 run is separate from the earlier 2024 pilot.

The results below are from [benchmark.py](benchmark.py). The command-line example is a separate functional check. Obtain authorized inputs from the cited sources and use the local filenames shown below. [Input hashes](inputs.sha256) identify the exact files used. Changing data revisions can change the results.

~~~shell
python -m pip install -r requirements-test.txt
python -m pytest -q
python benchmark.py data/Helsingin_pyorailijamaarat.xlsx
~~~

~~~json
{
  "Auroransilta": {
    "test": 8759,
    "kept": 7980,
    "mae": 10.47770582137908,
    "calendar_mae": 23.32218045112782,
    "coverage": 0.9197994987468672
  },
  "Huopalahti (asema)": {
    "test": 8749,
    "kept": 8729,
    "mae": 9.7313425998081,
    "calendar_mae": 19.952801008133807,
    "coverage": 0.9003322259136213
  },
  "Kuusisaarentie": {
    "test": 8749,
    "kept": 8336,
    "mae": 6.454133592409632,
    "calendar_mae": 19.308901151631478,
    "coverage": 0.9810460652591171
  }
}
~~~

## Sources and reuse

* [Source](https://avoindata.suomi.fi/data/fi/dataset/helsingin-pyorailijamaarat)
* [Related work](https://www.sciencedirect.com/science/article/abs/pii/S019897151830005X)
* [Dataset attribution license](https://creativecommons.org/licenses/by/4.0/)

This pilot contains original code and aggregate metrics. Source datasets retain their own terms. Keep all raw files outside version control. The implementation and tests were developed with OpenAI Codex assistance. Use the evaluation scope above when reporting results.

## Citation and reuse

Cite [Sports Data Pilots](../../CITATION.cff) and identify this pilot by name. [Juhani Merilehto](https://github.com/juhanimerilehto) maintains the collection. [MIT](LICENSE) covers the software. Retain the copyright and permission notice when redistributing the code. External datasets and publications retain their own terms.
