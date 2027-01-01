# SitBreak

[Sports Data Pilots](../../README.md) · 07 / 20 · Python package 0.1.1

Locate sit-to-stand and stand-to-sit events in continuous waist IMU data.

**Research preview 0.1.1 · Empirical pilot.** Designed for the HAPT waist-mounted protocol. Window centering is retrospective. Brief events can merge. Test independently before interpreting daily behaviour.

## Use the tool

In this pilot directory, use an isolated Python 3.10 environment. Install once and run the offline example.

~~~shell
python -m pip install .
python example.py
~~~

### Try a different input

Edit [example.py](example.py) and run it again. The example uses synthetic data.

~~~python
from sitbreak import demo, run

data = demo()
data["signal"] = data["signal"][:300]  # First six seconds at 50 Hz
result = run(data)
print(result)
~~~

Build training rows with `windows(samples)` from this module. Each window contains 100 samples and advances by 12. Pair each vector converted with .tolist() with the annotation at its centre. Check each event time in seconds and its class. The score expresses model support for that event.

### Input

train contains [feature vector, class] pairs from windows(). Classes are 0 for background, 7 for sitting down and 8 for standing up. signal contains rows of three acceleration and three angular velocity channels at 50 Hz.

### Run with your own JSON file

Export a template, replace its synthetic values with your own data, then run the second command. Use UTF-8 and JSON `null` for any permitted missing values.

~~~shell
python -m sitbreak --example --output sample.json
python -m sitbreak sample.json --output report.json
~~~

Each run computes the result from the supplied data. No model weights or source datasets are bundled. Keep sensitive data and output files outside version control. Test the method on independent observations before using it for decisions.

### Method

Scan two-second windows four times per second. A balanced forest uses directional changes and rotational energy. Suppress competing peaks within 1.5 seconds.

## Evaluation

Twenty of 24 transitions matched in 12 test sessions with four false positives. The 0.318-second mean absolute timing error is conditional on a correct match.

UCI HAPT, CC BY 4.0. Train users 1–24, retain every fourth background window. Test users 25–30. Match event centers one-to-one within two seconds and with the correct direction.

The results below are from [benchmark.py](benchmark.py). The command-line example is a separate functional check. Obtain authorized inputs from the cited sources and use the local filenames shown below. [Input hashes](inputs.sha256) identify the exact files used. Changing data revisions can change the results.

~~~shell
python -m pip install -r requirements-test.txt
python -m pytest -q
python benchmark.py data/hapt.zip
~~~

~~~json
{
  "test_sessions": 12,
  "events": 24,
  "detections": 24,
  "hits": 20,
  "event_f1": 0.8333333333333334,
  "time_mae": 0.31799999999999995
}
~~~

## Sources and reuse

* [Source](https://archive.ics.uci.edu/dataset/341/smartphone+based+recognition+of+human+activities+and+postural+transitions)
* [Related work](https://pubmed.ncbi.nlm.nih.gov/31752158/)
* [Dataset attribution license](https://creativecommons.org/licenses/by/4.0/)

This pilot contains original code and aggregate metrics. Source datasets retain their own terms. Keep all raw files outside version control. The implementation and tests were developed with OpenAI Codex assistance. Use the evaluation scope above when reporting results.

## Citation and reuse

Cite [Sports Data Pilots](../../CITATION.cff) and identify this pilot by name. [Juhani Merilehto](https://github.com/juhanimerilehto) maintains the collection. [MIT](LICENSE) covers the software. Retain the copyright and permission notice when redistributing the code. External datasets and publications retain their own terms.
