# TurnOrRest

[Sports Data Pilots](../../README.md) · 05 / 20 · Python package 0.1.1

Separate pool turns from other wrist-motion windows.

**Research preview 0.1.1 · Empirical pilot.** Label 0 includes activities beyond rest. Only turn detections and window scores are estimated. Start, finish and pool length are unknown.

## Use the tool

In this pilot directory, use an isolated Python 3.10 environment. Install once and run the offline example.

~~~shell
python -m pip install .
python example.py
~~~

### Try a different input

Edit [example.py](example.py) and run it again. The example uses synthetic data.

~~~python
from turnorrest import demo, run

data = demo()
data["signal"] = data["signal"][:300]  # First ten seconds at 30 Hz
result = run(data)
print(result["turn_seconds"])
~~~

For a labelled training swim, call `describe(samples)` from this module. Each row represents 60 samples, advancing 15 samples at a time. Pair the row converted with .tolist() with its label, including examples of turns. Use a separate swim for inference. Times are seconds from the start of the supplied signal.

### Input

train contains [vector, label] rows from describe(). Labels 0, 1 and 5 indicate other, swimming and turn. signal contains ordered 30 Hz rows [ax,ay,az,gx,gy,gz].

### Run with your own JSON file

Export a template, replace its synthetic values with your own data, then run the second command. Use UTF-8 and JSON `null` for any permitted missing values.

~~~shell
python -m turnorrest --example --output sample.json
python -m turnorrest sample.json --output report.json
~~~

Each run computes the result from the supplied data. No model weights or source datasets are bundled. Keep sensitive data and output files outside version control. Test the method on independent observations before using it for decisions.

### Method

A balanced forest scans two-second windows at half-second spacing. Consecutive turn predictions within three seconds are treated as one event. The highest vote sets its timestamp.

## Evaluation

Among 39 annotated turns, the selected 0.45 threshold identified 21 with six false positives. Event F1 rose from 0.537 at the 0.35 default to 0.636. A first exploratory run on swimmers 8–11 found four of 13 turns. Those records are excluded from the final comparison.

Brunner et al. ISWC 2019. Use one recording per swimmer in ID order 0–23, the first CSV over 1,300,000 bytes in Git tree order under data/processed_30hz_relabeled. Train 0–5, select a threshold on 6–7, exclude earlier pilot swimmers 8–11 and test 12–23. One-to-one matching within two seconds of a labeled turn center. Data excluded. Verify applicable permissions before reuse.

The results below are from [benchmark.py](benchmark.py). The command-line example is a separate functional check. Obtain authorized inputs from the cited sources and use the local filenames shown below. [Input hashes](inputs.sha256) identify the exact files used. Changing data revisions can change the results.

~~~shell
python -m pip install -r requirements-test.txt
python -m pytest -q
python benchmark.py data/swim0.csv data/swim1.csv data/swim2.csv data/swim3.csv data/swim4.csv data/swim5.csv data/swim6.csv data/swim7.csv data/swim8.csv data/swim9.csv data/swim10.csv data/swim11.csv data/swim12.csv data/swim13.csv data/swim14.csv data/swim15.csv data/swim16.csv data/swim17.csv data/swim18.csv data/swim19.csv data/swim20.csv data/swim21.csv data/swim22.csv data/swim23.csv
~~~

~~~json
{
  "test_swimmers": 12,
  "threshold": 0.45,
  "selected": {
    "turns": 39,
    "detected": 27,
    "matched": 21,
    "event_f1": 0.6363636363636364
  },
  "default": {
    "turns": 39,
    "detected": 43,
    "matched": 22,
    "event_f1": 0.5365853658536586
  }
}
~~~

## Sources and reuse

* [Source](https://github.com/brunnergino/swimming-recognition-lap-counting)
* [Recording selection and URLs](sources.json)

This pilot contains original code and aggregate metrics. Source datasets retain their own terms. Keep all raw files outside version control. The implementation and tests were developed with OpenAI Codex assistance. Use the evaluation scope above when reporting results.

## Citation and reuse

Cite [Sports Data Pilots](../../CITATION.cff) and identify this pilot by name. [Juhani Merilehto](https://github.com/juhanimerilehto) maintains the collection. [MIT](LICENSE) covers the software. Retain the copyright and permission notice when redistributing the code. External datasets and publications retain their own terms.
