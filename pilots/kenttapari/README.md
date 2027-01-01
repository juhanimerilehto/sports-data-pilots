# KenttaPari

[Sports Data Pilots](../../README.md) · 17 / 20 · Python package 0.1.1

Prioritize possible duplicate Finnish sports facilities for human review.

**Research preview 0.1.1 · Real names with synthetic locations and labels.** Review-only utility. A shared facility address is not proof of identity. The included simulation tests numbered neighbours, not the prevalence of duplicates in Finland.

## Use the tool

In this pilot directory, use an isolated Python 3.10 environment. Install once and run the offline example.

~~~shell
python -m pip install .
python example.py
~~~

### Try a different input

Edit [example.py](example.py) and run it again. The example uses synthetic data.

~~~python
from kenttapari import demo, run

data = demo()
data["radius"] = 5
result = run(data)
print([row["pair"] for row in result])
~~~

Use unique IDs and projected coordinates in metres. Include both matching and distinct pairs as labels. Only unlabelled pairs within the radius are returned. Investigate high scores and conflicting venue numbers manually before merging records.

### Input

sites contains [ID, name, type, east metres, north metres] in a common projected coordinate system. labels contains [ID, ID, same] with 0 or 1. radius is in metres.

### Run with your own JSON file

Export a template, replace its synthetic values with your own data, then run the second command. Use UTF-8 and JSON `null` for any permitted missing values.

~~~shell
python -m kenttapari --example --output sample.json
python -m kenttapari sample.json --output report.json
~~~

Each run computes the result from the supplied data. No model weights or source datasets are bundled. Keep sensitive data and output files outside version control. Test the method on independent observations before using it for decisions.

### Method

A spatial tree proposes nearby candidates. A logistic model combines distance, name similarity, type and conflicting numbers. Returns scored pairs and evidence. Labeled pairs are excluded from suggestions.

## Evaluation

Of the first 100 flagged pairs, 93 matched the artificial duplicate rule, compared with 39 sorted by distance. The generator creates simple edits and numeric suffixes. No real duplicate labels were available.

Hybrid stress test using public LIPAS names (Jyväskylän yliopisto, CC BY 4.0) with simulated locations and duplicate labels. Use 120 pages of 100 sites at https://api.lipas.fi/v2/sports-sites ordered by retrieval. Save [name,type.type-code,location.city.city-code] rows, deduplicated by ID. Test synthetic clusters 601–800. No verified real duplicates.

The results below are from [benchmark.py](benchmark.py). The command-line example is a separate functional check. Obtain authorized inputs from the cited sources and use the local filenames shown below. [Input hashes](inputs.sha256) identify the exact files used. Changing data revisions can change the results.

~~~shell
python -m pip install -r requirements-test.txt
python -m pytest -q
python benchmark.py data/sites.json
~~~

~~~json
{
  "simulated_test_clusters": 200,
  "precision_at_100": 0.93,
  "distance_precision": 0.39
}
~~~

## Sources and reuse

* [Source](https://www.jyu.fi/fi/avoimet-rajapinnat-ja-ladattavat-lipas-aineistot)
* [Related work](https://github.com/moj-analytical-services/splink)
* [Dataset attribution license](https://creativecommons.org/licenses/by/4.0/)

This pilot contains original code and aggregate metrics. Source datasets retain their own terms. Keep all raw files outside version control. The implementation and tests were developed with OpenAI Codex assistance. Use the evaluation scope above when reporting results.

## Citation and reuse

Cite [Sports Data Pilots](../../CITATION.cff) and identify this pilot by name. [Juhani Merilehto](https://github.com/juhanimerilehto) maintains the collection. [MIT](LICENSE) covers the software. Retain the copyright and permission notice when redistributing the code. External datasets and publications retain their own terms.
