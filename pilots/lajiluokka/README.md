# LajiLuokka

[Sports Data Pilots](../../README.md) · 04 / 20 · Python package 0.1.1

Suggest Finnish sports facility codes from names.

**Research preview 0.1.1 · Empirical pilot.** Only use non-sensitive public names. The support values are relative neighbour weights. Shared names and conventional suffixes can inflate accuracy.

## Use the tool

In this pilot directory, use an isolated Python 3.10 environment. Install once and run the offline example.

~~~shell
python -m pip install .
python example.py
~~~

### Try a different input

Edit [example.py](example.py) and run it again. The example uses synthetic data.

~~~python
from lajiluokka import demo, run

data = demo()
data["train"].extend([["Harjun kuntosali", "gym"], ["Kylän kuntosali", "gym"]])
data["query"] = ["Rannan kuntosali"]
result = run(data)
print(result[0]["candidates"])
~~~

Replace the training pairs with names and codes from your own register. Here we add a new class. Support measures the relative weight of matching names. Check the nearest example and review flag before assigning a code. An empty candidate list means no close match was found.

### Input

train contains [Finnish name, type code] pairs. query is a list of new names. Codes are returned as strings.

### Run with your own JSON file

Export a template, replace its synthetic values with your own data, then run the second command. Use UTF-8 and JSON `null` for any permitted missing values.

~~~shell
python -m lajiluokka --example --output sample.json
python -m lajiluokka sample.json --output report.json
~~~

Each run computes the result from the supplied data. No model weights or source datasets are bundled. Keep sensitive data and output files outside version control. Test the method on independent observations before using it for decisions.

### Method

Character n-grams work across inflections and compound words. TF-IDF neighbours vote by cosine similarity squared. The strongest supporting name is returned for audit.

## Evaluation

On 2,590 names from held-out municipalities, the top-three match rate was 95.5%, compared with 43.1% for the three most frequent codes. A name can explicitly contain the type. The test does not isolate ambiguous names.

LIPAS, Jyväskylän yliopisto, CC BY 4.0. Snapshot 2026-12-27. GET https://api.lipas.fi/v2/sports-sites with page-size=100 and pages 1–120. Deduplicate by lipas-id. Save each [name,type.type-code,location.city.city-code] to a JSON array. Hold out municipalities with code divisible by five. First pages may concentrate particular sports.

The results below are from [benchmark.py](benchmark.py). The command-line example is a separate functional check. Obtain authorized inputs from the cited sources and use the local filenames shown below. [Input hashes](inputs.sha256) identify the exact files used. Changing data revisions can change the results.

~~~shell
python -m pip install -r requirements-test.txt
python -m pytest -q
python benchmark.py data/sites.json
~~~

~~~json
{
  "train": 9410,
  "test": 2590,
  "top1": 0.9034749034749034,
  "top3": 0.9552123552123553,
  "frequency_top3": 0.4308880308880309
}
~~~

## Sources and reuse

* [Source](https://www.jyu.fi/fi/avoimet-rajapinnat-ja-ladattavat-lipas-aineistot)
* [Related work](https://github.com/TurkuNLP/FinBERT)
* [Dataset attribution license](https://creativecommons.org/licenses/by/4.0/)

This pilot contains original code and aggregate metrics. Source datasets retain their own terms. Keep all raw files outside version control. The implementation and tests were developed with OpenAI Codex assistance. Use the evaluation scope above when reporting results.

## Citation and reuse

Cite [Sports Data Pilots](../../CITATION.cff) and identify this pilot by name. [Juhani Merilehto](https://github.com/juhanimerilehto) maintains the collection. [MIT](LICENSE) covers the software. Retain the copyright and permission notice when redistributing the code. External datasets and publications retain their own terms.
