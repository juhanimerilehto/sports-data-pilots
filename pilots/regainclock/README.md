# RegainClock

[Sports Data Pilots](../../README.md) · 09 / 20 · Python package 0.1.1

Score fast team returns following a football turnover.

**Research preview 0.1.1 · Empirical pilot.** This event-stream proxy misses unrecorded actions, actions other than passes and control without passing. It does not identify pressing tactics.

## Use the tool

In this pilot directory, use an isolated Python 3.10 environment. Install once and run the offline example.

~~~shell
python -m pip install .
python example.py
~~~

### Try a different input

Edit [example.py](example.py) and run it again. The example uses synthetic data.

~~~python
from regainclock import demo, run

data = demo()
data["query"] = [[62, 35, 900]]
result = run(data)
print(round(result[0], 3))
~~~

Use 0–100 coordinates and include both outcomes in training. In the pilot, a positive outcome meant that the team recorded a pass within five seconds of an opposing pass. The value is an estimated probability for that definition.

### Input

train contains [x,y,seconds_into_half,regained] at turnovers. Coordinates are percentage points from the losing team perspective. query omits regained. Output is conditional on the supplied turnover definition.

### Run with your own JSON file

Export a template, replace its synthetic values with your own data, then run the second command. Use UTF-8 and JSON `null` for any permitted missing values.

~~~shell
python -m regainclock --example --output sample.json
python -m regainclock sample.json --output report.json
~~~

Each run computes the result from the supplied data. No model weights or source datasets are bundled. Keep sensitive data and output files outside version control. Test the method on independent observations before using it for decisions.

### Method

A shallow random forest estimates whether the last passing side will record another pass within five seconds after an opponent pass. Compare with spatial bins.

## Evaluation

On French events, Brier loss was 0.15684 versus 0.15758 for spatial cells. This is a small difference. Evaluate additional leagues and independently audited changes of control before interpreting it.

Pappalardo et al., Scientific Data (2019), https://doi.org/10.1038/s41597-019-0247-7. Figshare events.zip, file 14464685. Train England, test France. Consecutive opposing passes within a period define a turnover proxy. Fouls, free kicks, interruptions and offside reset the sequence. Compare 20-by-20-percentage-point spatial cells.

The results below are from [benchmark.py](benchmark.py). The command-line example is a separate functional check. Obtain authorized inputs from the cited sources and use the local filenames shown below. [Input hashes](inputs.sha256) identify the exact files used. Changing data revisions can change the results.

~~~shell
python -m pip install -r requirements-test.txt
python -m pytest -q
python benchmark.py data/events.zip
~~~

~~~json
{
  "train": 53412,
  "test": 49537,
  "rate": 0.19326967721097363,
  "brier": 0.15684128955067808,
  "zone_brier": 0.1575818918511856
}
~~~

## Sources and reuse

* [Source](https://www.nature.com/articles/s41597-019-0247-7)
* [Related work](https://github.com/ML-KULeuven/socceraction)

This pilot contains original code and aggregate metrics. Source datasets retain their own terms. Keep all raw files outside version control. The implementation and tests were developed with OpenAI Codex assistance. Use the evaluation scope above when reporting results.

## Citation and reuse

Cite [Sports Data Pilots](../../CITATION.cff) and identify this pilot by name. [Juhani Merilehto](https://github.com/juhanimerilehto) maintains the collection. [MIT](LICENSE) covers the software. Retain the copyright and permission notice when redistributing the code. External datasets and publications retain their own terms.
