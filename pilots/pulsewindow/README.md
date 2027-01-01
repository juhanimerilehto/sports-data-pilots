# PulseWindow

[Sports Data Pilots](../../README.md) · 20 / 20 · Python package 0.1.1

Flag wrist pulse windows with likely spectral estimation error.

**Research preview 0.1.1 · Empirical pilot.** Research quality control only. Results apply to this peak estimator. Excluding intense motion can change the population under analysis. Never use as clinical guidance.

## Use the tool

In this pilot directory, use an isolated Python 3.10 environment. Install once and run the offline example.

~~~shell
python -m pip install .
python example.py
~~~

### Try a different input

Edit [example.py](example.py) and run it again. The example uses synthetic data.

~~~python
import numpy as np
from pulsewindow import describe
from pulsewindow import demo, run

data = demo()
bvp = np.sin(2 * np.pi * 1.5 * np.arange(512) / 64)
acc = np.zeros((256, 3))
rate, features = describe(bvp, acc)
data["query"] = [features]
data["tolerance"] = 5
result = run(data)
print(result[0])
~~~

Use synchronized wrist signals. For training, pair the features returned by describe with the absolute difference between its rate estimate and a time-aligned reference in beats per minute. The output estimates error in bpm. Review marks windows above your tolerance.

### Input

train contains [feature vector, absolute error in bpm] rows. query is a list of feature vectors. describe() takes one 8-second BVP vector (64 Hz) and a 256 by 3 wrist acceleration matrix (32 Hz).

### Run with your own JSON file

Export a template, replace its synthetic values with your own data, then run the second command. Use UTF-8 and JSON `null` for any permitted missing values.

~~~shell
python -m pulsewindow --example --output sample.json
python -m pulsewindow sample.json --output report.json
~~~

Each run computes the result from the supplied data. No model weights or source datasets are bundled. Keep sensitive data and output files outside version control. Test the method on independent observations before using it for decisions.

### Method

Estimate pulse from the strongest 0.7–3 Hz spectral peak. Fit a regression forest to absolute reference errors using spectral concentration, acceleration and motion overlap. Compare rejection with an acceleration-only filter.

## Evaluation

Retaining 75% of windows by estimated error gave 4.59 bpm MAE versus 10.43 bpm by motion alone on two held-out participants. Across all windows the spectral estimator missed by 12.79 bpm on average. Activity-specific retention needs further study.

UCI PPG-DaLiA, CC BY 4.0. Use the six original study files S10.pkl through S15.pkl in order. Fit S10–13 and test S14–15. Use every fourth 8-second window (no overlap). Report pulse MAE at 75% retention and compare acceleration rejection. Only six participants, two held out.

The results below are from [benchmark.py](benchmark.py). The command-line example is a separate functional check. Obtain authorized inputs from the cited sources and use the local filenames shown below. [Input hashes](inputs.sha256) identify the exact files used. Changing data revisions can change the results.

~~~shell
python -m pip install -r requirements-test.txt
python -m pytest -q
python benchmark.py data/S10.pkl data/S11.pkl data/S12.pkl data/S13.pkl data/S14.pkl data/S15.pkl
~~~

~~~json
{
  "train": 4593,
  "test": 2111,
  "all_mae": 12.786462990161658,
  "retained75_mae": 4.586670484588733,
  "motion75_mae": 10.430767393753236
}
~~~

## Sources and reuse

* [Source](https://archive.ics.uci.edu/dataset/495/ppg-dalia)
* [Related work](https://github.com/marcellosicbaldi/PPG_HR_estimation_benchmark)
* [Dataset attribution license](https://creativecommons.org/licenses/by/4.0/)

This pilot contains original code and aggregate metrics. Source datasets retain their own terms. Keep all raw files outside version control. The implementation and tests were developed with OpenAI Codex assistance. Use the evaluation scope above when reporting results.

## Citation and reuse

Cite [Sports Data Pilots](../../CITATION.cff) and identify this pilot by name. [Juhani Merilehto](https://github.com/juhanimerilehto) maintains the collection. [MIT](LICENSE) covers the software. Retain the copyright and permission notice when redistributing the code. External datasets and publications retain their own terms.
