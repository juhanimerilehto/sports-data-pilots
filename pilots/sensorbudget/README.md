# SensorBudget

[Sports Data Pilots](../../README.md) · 08 / 20 · Python package 0.1.1

Select wearable placements under a sensor budget.

**Research preview 0.1.1 · Empirical pilot.** Cost counts devices and ignores battery draw. With few participants the winning subset can be unstable.

## Use the tool

In this pilot directory, use an isolated Python 3.10 environment. Install once and run the offline example.

~~~shell
python -m pip install .
python example.py
~~~

### Try a different input

Edit [example.py](example.py) and run it again. The example uses synthetic data.

~~~python
from sensorbudget import demo, run

data = demo()
data["budget"] = 1
result = run(data)
print(result[0])
~~~

Align observations, labels and participant IDs row by row. Include at least two people and at most ten sensor locations. The top row maximizes mean macro-F1 over grouped folds. Sensor indices start at zero. Confirm the selected subset with new participants.

### Input

x has axes observation, sensor, feature. y stores activity labels. group identifies people. budget sets the maximum number of sensors (1–8).

### Run with your own JSON file

Export a template, replace its synthetic values with your own data, then run the second command. Use UTF-8 and JSON `null` for any permitted missing values.

~~~shell
python -m sensorbudget --example --output sample.json
python -m sensorbudget sample.json --output report.json
~~~

Each run computes the result from the supplied data. No model weights or source datasets are bundled. Keep sensitive data and output files outside version control. Test the method on independent observations before using it for decisions.

### Method

Exhaustively compare subsets using group-disjoint cross-validation of a decision tree. Select on mean macro F1, breaking ties in favour of fewer sensors. The benchmark re-tests selected subsets on unseen people.

## Evaluation

The single left-leg sensor selected by inner validation reached 0.557 macro F1 on two held-out participants. Five devices reached 0.683. The selected two-device configuration was slightly worse than one device.

UCI Daily and Sports Activities, CC BY 4.0. Use every fifth 5-second segment. Summarize acceleration axes by mean and standard deviation. Select on participants 1–6, evaluate on 7–8. Indices 0–4 are torso, right arm, left arm, right leg and left leg.

The results below are from [benchmark.py](benchmark.py). The command-line example is a separate functional check. Obtain authorized inputs from the cited sources and use the local filenames shown below. [Input hashes](inputs.sha256) identify the exact files used. Changing data revisions can change the results.

~~~shell
python -m pip install -r requirements-test.txt
python -m pytest -q
python benchmark.py data/dsads.zip
~~~

~~~json
{
  "train": 1368,
  "test": 456,
  "by_count": {
    "1": {
      "sensors": [
        4
      ],
      "test_macro_f1": 0.5572862049346395
    },
    "2": {
      "sensors": [
        1,
        4
      ],
      "test_macro_f1": 0.5456060689746718
    },
    "3": {
      "sensors": [
        0,
        2,
        4
      ],
      "test_macro_f1": 0.6464164216280144
    },
    "4": {
      "sensors": [
        0,
        1,
        2,
        4
      ],
      "test_macro_f1": 0.6714752733011659
    },
    "5": {
      "sensors": [
        0,
        1,
        2,
        3,
        4
      ],
      "test_macro_f1": 0.6827790108889269
    }
  }
}
~~~

## Sources and reuse

* [Source](https://archive.ics.uci.edu/dataset/256/daily+and+sports+activities)
* [Related work](https://pubmed.ncbi.nlm.nih.gov/24553085/)
* [Dataset attribution license](https://creativecommons.org/licenses/by/4.0/)

This pilot contains original code and aggregate metrics. Source datasets retain their own terms. Keep all raw files outside version control. The implementation and tests were developed with OpenAI Codex assistance. Use the evaluation scope above when reporting results.

## Citation and reuse

Cite [Sports Data Pilots](../../CITATION.cff) and identify this pilot by name. [Juhani Merilehto](https://github.com/juhanimerilehto) maintains the collection. [MIT](LICENSE) covers the software. Retain the copyright and permission notice when redistributing the code. External datasets and publications retain their own terms.
