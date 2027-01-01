# RallySearch

[Sports Data Pilots](../../README.md) · 15 / 20 · Python package 0.1.1

Find badminton rallies by ordered stroke patterns.

**Research preview 0.1.1 · Controlled perturbations of real observations.** Results reflect sequence similarity. Tactical usefulness requires independent coach review. Videos and tracking data are excluded.

## Use the tool

In this pilot directory, use an isolated Python 3.10 environment. Install once and run the offline example.

~~~shell
python -m pip install .
python example.py
~~~

### Try a different input

Edit [example.py](example.py) and run it again. The example uses synthetic data.

~~~python
from rallysearch import demo, run

data = demo()
data["rallies"]["practice"] = ["serve", "drop", "net"]
data["query"] = ["serve", "drop", "net"]
data["k"] = 1
result = run(data)
print(result[0])
~~~

Give every rally a unique ID and reuse a single stroke vocabulary. The score ranks similar sequences. Use the ID to retrieve the clip in your own archive. This example looks up a known rally to check indexing.

### Input

rallies maps recording IDs to ordered stroke labels. query is a sequence of labels. Optional k sets the number of results.

### Run with your own JSON file

Export a template, replace its synthetic values with your own data, then run the second command. Use UTF-8 and JSON `null` for any permitted missing values.

~~~shell
python -m rallysearch --example --output sample.json
python -m rallysearch sample.json --output report.json
~~~

Each run computes the result from the supplied data. No model weights or source datasets are bundled. Keep sensitive data and output files outside version control. Test the method on independent observations before using it for decisions.

### Method

Fit a TF-IDF index over contiguous stroke unigrams, bigrams and trigrams. Rerank nearest vectors with length-normalized edit similarity to separate patterns with the same stroke counts.

## Evaluation

The target appeared among the first five results for all 270 shortened queries. Each target was present in the index. This easy known-item test gives no evidence about coach preferences.

CoachAI ShuttleSet, Wang et al. (KDD 2023). Use the CoachAI-Projects main archive. Take every eighth indexed rally of at least seven strokes, remove its middle stroke, then look for the original ID in the top five. This is a known-item retrieval check with the target included in the search corpus.

The results below are from [benchmark.py](benchmark.py). The command-line example is a separate functional check. Obtain authorized inputs from the cited sources and use the local filenames shown below. [Input hashes](inputs.sha256) identify the exact files used. Changing data revisions can change the results.

~~~shell
python -m pip install -r requirements-test.txt
python -m pytest -q
python benchmark.py data/shuttle.zip
~~~

~~~json
{
  "indexed": 2159,
  "queries": 270,
  "recovery_at_5": 1.0
}
~~~

## Sources and reuse

* [Source](https://github.com/wywyWang/CoachAI-Projects/blob/main/ShuttleSet/README.md)

This pilot contains original code and aggregate metrics. Source datasets retain their own terms. Keep all raw files outside version control. The implementation and tests were developed with OpenAI Codex assistance. Use the evaluation scope above when reporting results.

## Citation and reuse

Cite [Sports Data Pilots](../../CITATION.cff) and identify this pilot by name. [Juhani Merilehto](https://github.com/juhanimerilehto) maintains the collection. [MIT](LICENSE) covers the software. Retain the copyright and permission notice when redistributing the code. External datasets and publications retain their own terms.
