# SkiSwitch

[Sports Data Pilots](../../README.md) · 02 / 20 · Python package 0.1.1

Flag uncertain skating gear cycles from pose tracks.

**Research preview 0.1.1 · Empirical pilot.** Requires segmented cycles. A low vote share is a review heuristic. Transition timestamps between videos cannot be inferred. No videos, athlete tracks or pretrained weights are distributed.

## Use the tool

In this pilot directory, use an isolated Python 3.10 environment. Install once and run the offline example.

~~~shell
python -m pip install .
python example.py
~~~

### Try a different input

Edit [example.py](example.py) and run it again. The example uses synthetic data.

~~~python
from skiswitch import demo, run

data = demo()
cycle = {k: v[::2] for k, v in data["query"][0].items() if k != "Label"}
data["query"] = [cycle]
result = run(data)
print(result[0])
~~~

Segment motion into individual cycles first. Use eight synchronized tracks of at least four finite frames each. This example drops every second frame and removes the known label. The vote share measures tree agreement. Inspect flagged cycles against the original footage.

### Input

train and query are lists of cycles. Each cycle has left and right wrist and ankle x,y trajectories in pixels (LWrist_x, LWrist_y and analogous keys). Supply Label (gear2, gear3, gear4) on training cycles. The order of query cycles is preserved.

### Run with your own JSON file

Export a template, replace its synthetic values with your own data, then run the second command. Use UTF-8 and JSON `null` for any permitted missing values.

~~~shell
python -m skiswitch --example --output sample.json
python -m skiswitch sample.json --output report.json
~~~

Each run computes the result from the supplied data. No model weights or source datasets are bundled. Keep sensitive data and output files outside version control. Test the method on independent observations before using it for decisions.

### Method

Resample each cycle to 24 phases after centering and scaling by typical wrist-to-ankle distance. A forest learns bilateral excursion and synchrony patterns. Send low vote shares to manual review.

## Evaluation

Macro F1 was 0.930 across 255 pre-segmented cycles from three held-out skiers. The review flag covered 15.3% of cycles. Results do not extend to an unsegmented video stream.

Nordic Skiing Dataset, Split_skiers_2_5_10.zip. Skier-disjoint G2/G3/G4 cycles only. Excludes unknown cycles. Compare against always predicting the training majority. The F1 score includes flagged cycles.

The results below are from [benchmark.py](benchmark.py). The command-line example is a separate functional check. Obtain authorized inputs from the cited sources and use the local filenames shown below. [Input hashes](inputs.sha256) identify the exact files used. Changing data revisions can change the results.

~~~shell
python -m pip install -r requirements-test.txt
python -m pytest -q
python benchmark.py data/ski.zip
~~~

~~~json
{
  "train": 1235,
  "test": 255,
  "macro_f1": 0.9301261760309506,
  "majority_macro_f1": 0.21693121693121695,
  "review_fraction": 0.15294117647058825
}
~~~

## Sources and reuse

* [Source](https://www.nordicskiingdataset.se/)
* [Original classification project](https://github.com/brittawi/SkiersProject)

This pilot contains original code and aggregate metrics. Source datasets retain their own terms. Keep all raw files outside version control. The implementation and tests were developed with OpenAI Codex assistance. Use the evaluation scope above when reporting results.

## Citation and reuse

Cite [Sports Data Pilots](../../CITATION.cff) and identify this pilot by name. [Juhani Merilehto](https://github.com/juhanimerilehto) maintains the collection. [MIT](LICENSE) covers the software. Retain the copyright and permission notice when redistributing the code. External datasets and publications retain their own terms.
