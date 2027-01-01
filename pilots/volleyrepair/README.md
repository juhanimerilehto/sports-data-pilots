# VolleyRepair

[Sports Data Pilots](../../README.md) · 18 / 20 · Python package 0.1.1

Rank plausible replacements in a volleyball rally log.

**Research preview 0.1.1 · Simulation only.** This diagnostic evaluates substitutions at known positions. Real scouting conventions vary. Suggested changes must be checked against the source match.

## Use the tool

In this pilot directory, use an isolated Python 3.10 environment. Install once and run the offline example.

~~~shell
python -m pip install .
python example.py
~~~

### Try a different input

Edit [example.py](example.py) and run it again. The example uses synthetic data.

~~~python
from volleyrepair import demo, run

data = demo()
data["query"] = ["serve", "?", "set", "attack"]
result = run(data)
print(result[0])
~~~

Use a consistent vocabulary in complete rallies. Reserve ? for a missing event. Each suggestion includes a zero-based index and the log score gain for a substitution. A larger gain favours the replacement. Review it against the match log.

### Input

train contains sequences of event symbols from complete rallies. query contains one event sequence to audit. Optionally supply allowed mapping each predecessor to permitted successors, including START and END.

### Run with your own JSON file

Export a template, replace its synthetic values with your own data, then run the second command. Use UTF-8 and JSON `null` for any permitted missing values.

~~~shell
python -m volleyrepair --example --output sample.json
python -m volleyrepair sample.json --output report.json
~~~

Each run computes the result from the supplied data. No model weights or source datasets are bundled. Keep sensitive data and output files outside version control. Test the method on independent observations before using it for decisions.

### Method

A Laplace-smoothed transition model evaluates the two links around each symbol. Rank changes by gain in local log likelihood subject to optional transition rules. Use ? for a missing event.

## Evaluation

All 150 hidden tokens were recovered under the small simulation grammar. This ceiling result may be a property of the grammar. Real scouting errors and intact match logs still need evaluation.

Synthetic symbol grammar with optional blocks, skipped sets and 1–4 attacks per rally. Evaluate a single hidden interior token and count any proposed change on an intact sequence. No real match validation.

The results below are from [benchmark.py](benchmark.py). The command-line example is a separate functional check. Obtain authorized inputs from the cited sources and use the local filenames shown below. [Input hashes](inputs.sha256) identify the exact files used. Changing data revisions can change the results.

~~~shell
python -m pip install -r requirements-test.txt
python -m pytest -q
python benchmark.py
~~~

~~~json
{
  "simulated_rallies": 150,
  "top1": 1.0,
  "always_set": 0.26666666666666666,
  "any_suggestion_on_intact": 0.0
}
~~~

## Sources and reuse

* [Source](https://datavolley.openvolley.org/articles/datavolley.html)
* [Related work](https://ovdata.openvolley.org/reference/ovdata_example.html)

This pilot contains original code and aggregate metrics. Source datasets retain their own terms. Keep all raw files outside version control. The implementation and tests were developed with OpenAI Codex assistance. Use the evaluation scope above when reporting results.

## Citation and reuse

Cite [Sports Data Pilots](../../CITATION.cff) and identify this pilot by name. [Juhani Merilehto](https://github.com/juhanimerilehto) maintains the collection. [MIT](LICENSE) covers the software. Retain the copyright and permission notice when redistributing the code. External datasets and publications retain their own terms.
