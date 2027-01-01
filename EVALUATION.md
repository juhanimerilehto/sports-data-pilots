# Evaluation and reproducibility

[Suomeksi](README.md) · [English](README.en.md) · [Interactive guide](guide/Sports-Data-Pilots.html)

Kaikki 20 vertailukoetta on toistettu. Vertailuissa tarkistettiin 70 syötteen SHA-256-tiivisteet. Eri tiedostoja oli 69, sillä LajiLuokka ja KenttaPari käyttävät samaa `sites.json`-tiedostoa. Kaksi koetta käyttää pelkkää simulaatiota. Jokaisen pilotin koejärjestely ja rajoitukset löytyvät sen omasta ohjeesta. Numerot eivät ole keskenään vertailukelpoisia.

## Reproduce the checks

The reference run used CPython 3.10.9 with the versions in [requirements-test.txt](requirements-test.txt). Install the test dependencies in a dedicated environment. Some of these older scientific packages have limited support for newer versions of Python. The test scripts do not download data.

~~~sh
python -m pip install -r requirements-test.txt
python tools/check.py
python tools/reproduce.py --only 18 19
~~~

The first check runs the collection tests and four tests per pilot. The next command reproduces VolleyRepair and BracketLab with fixed simulations. For a measured-data benchmark, read the relevant pilot README and obtain the listed files under their original terms. Store them in one directory and preserve the names in that pilot's inputs.sha256.

~~~sh
python tools/reproduce.py --data ./data --only CycleGap
python tools/reproduce.py --data ./data
~~~

The second command requires 69 distinct files. The 70 input checks include the same `sites.json` file for both LajiLuokka and KenttaPari. The script checks filenames and SHA-256 before invoking benchmark.py in the specified order. It compares all JSON fields with relative tolerance 1e-8 and absolute tolerance 1e-9 for numbers. The original datasets are excluded from this release. Revised public data may have different checksums.

All 20 runs reproduced the recorded metrics in the reference environment. Depending on the pilot, the evaluation uses observations, simulated changes to measured data or entirely simulated events. A separate set of synthetic examples exercises the interfaces. Reproduction here measures computational agreement, and does not establish accuracy on new people, sites or competitions.

## Rebuild and verify

The Zenodo ZIP includes `SHA256SUMS.txt` at its root. The automatic GitHub source ZIP contains the project files. Use the build command below to create a ZIP with its checksum manifest from the GitHub version.

- Run `python tools/guide.py` to regenerate the illustrated HTML guide from the catalogue, Finnish notes, the local slide illustrations and the 20 live examples.
- To test the guide, supply Playwright and a local Chromium browser. Use `node tests/browser.cjs`. The test uses an offline temporary profile. Set `EDGE_PATH` if needed.
- To build the combined wheel use `python -m pip wheel --no-deps . --wheel-dir release` in a clean source checkout.
- To build one archive from the supplied source and wheel run `python tools/package.py --check`. Verify an extracted copy with `python tools/verify_release.py --extracted`.

## Pilot results

### 01 · [CycleGap](pilots/cyclegap/README.md)

Helsingin kolmella laskurilla peitettiin tunnettuja lukemia. Ohjelma antoi arvion 25 045 tunnille ja jätti 1 212 tuntia avoimeksi. Keskimääräinen poikkeama oli laskurista riippuen 6,45–10,48 ohitusta tunnissa.

On accepted hours, mean absolute error ranged from 6.45 to 10.48 crossings per hour across three Helsinki stations. Of 26,257 eligible hours, 1,212 were withheld. Coverage varied from 90.0% to 98.1%. The weekday-hour comparison does not account for month or recent traffic.

Offline reconstruction requires functioning nearby counters. Calendar drift can degrade coverage. Intervals measure model error against the recorded counter, including any undetected faults.

[Input hashes](pilots/cyclegap/inputs.sha256) · [Script](pilots/cyclegap/benchmark.py) · [Recorded results](pilots/cyclegap/results.json)

### 02 · [SkiSwitch](pilots/skiswitch/README.md)

Kolmen hiihtäjän 255 valmiiksi rajatusta syklistä 15,3 % sai tarkistusmerkinnän. Käyttäjä rajaa liikesyklit ennen analyysiä.

Macro F1 was 0.930 across 255 pre-segmented cycles from three held-out skiers. The review flag covered 15.3% of cycles. Results do not extend to an unsegmented video stream.

Requires segmented cycles. A low vote share is a review heuristic. Transition timestamps between videos cannot be inferred. No videos, athlete tracks or pretrained weights are distributed.

[Input hashes](pilots/skiswitch/inputs.sha256) · [Script](pilots/skiswitch/benchmark.py) · [Recorded results](pilots/skiswitch/results.json)

### 03 · [StepGap](pilots/stepgap/README.md)

Testissä peitettiin osa kymmenen tunnin mittausjaksosta. Neljän tunnin aukolla arvio poikkesi mitatusta määrästä keskimäärin 1 874 askelta. Yksinkertaisen vertailutavan vastaava virhe oli 2 220 askelta.

With four hours hidden, median-based total predictions from neighbouring profiles missed by 1,874 steps on average versus 2,220 for the unconditional gap median. The 90% donor range covered 82.6% of totals. The timing of the peak was off by 1.34 hours on average.

Donor spreads are sensitivity summaries without nominal coverage guarantees. Missing periods may be systematically more active. Peak ties select the first bin.

[Input hashes](pilots/stepgap/inputs.sha256) · [Script](pilots/stepgap/benchmark.py) · [Recorded results](pilots/stepgap/results.json)

### 04 · [LajiLuokka](pilots/lajiluokka/README.md)

Testissä oli 2 590 kohdetta kunnista, joiden kohteita ohjelma ei ollut nähnyt aiemmin. Ensimmäinen ehdotus osui 90,3 prosentissa tapauksista. Nimi voi sisältää lajityypin suoraan.

On 2,590 names from held-out municipalities, the top-three match rate was 95.5%, compared with 43.1% for the three most frequent codes. A name can explicitly contain the type. The test does not isolate ambiguous names.

Only use non-sensitive public names. The support values are relative neighbour weights. Shared names and conventional suffixes can inflate accuracy.

[Input hashes](pilots/lajiluokka/inputs.sha256) · [Script](pilots/lajiluokka/benchmark.py) · [Recorded results](pilots/lajiluokka/results.json)

### 05 · [TurnOrRest](pilots/turnorrest/README.md)

Valitulla tunnistusherkkyydellä 12 uimarin testissä löytyi 21 käännöstä 39:stä. Vääriä havaintoja oli kuusi. Käännösmäärä vaatii vielä tarkistuksen.

Among 39 annotated turns, the selected 0.45 threshold identified 21 with six false positives. Event F1 rose from 0.537 at the 0.35 default to 0.636. A first exploratory run on swimmers 8–11 found four of 13 turns. Those records are excluded from the final comparison.

Label 0 includes activities beyond rest. Only turn detections and window scores are estimated. Start, finish and pool length are unknown.

[Input hashes](pilots/turnorrest/inputs.sha256) · [Script](pilots/turnorrest/benchmark.py) · [Recorded results](pilots/turnorrest/results.json)

### 06 · [BikeBalance](pilots/bikebalance/README.md)

Helsingin seudun testissä tarkasteltiin neljää aamua kello 6–10. Asemakohtainen virhe oli keskimäärin 5,23 pyörää. Pyörien siirrot ja toteutumaton kysyntä jäävät tarkastelun ulkopuolelle.

Over four test mornings, station MAE was 5.23 bikes versus 6.66 for a one-week lag. On average seven of the ten largest absolute net flows appeared in the predicted top ten. The four dates do not represent a full season.

The output describes recorded trips. Rebalancing, occupancy and unmet demand are unobserved. Seven residuals per station give a coarse range.

[Input hashes](pilots/bikebalance/inputs.sha256) · [Script](pilots/bikebalance/benchmark.py) · [Recorded results](pilots/bikebalance/results.json)

### 07 · [SitBreak](pilots/sitbreak/README.md)

Testin 12 mittauksessa oli 24 asennonvaihtoa. Ohjelma tunnisti niistä 20 oikeaan suuntaan kahden sekunnin tarkkuudella ja tuotti neljä väärää havaintoa.

Twenty of 24 transitions matched in 12 test sessions with four false positives. The 0.318-second mean absolute timing error is conditional on a correct match.

Designed for the HAPT waist-mounted protocol. Window centering is retrospective. Brief events can merge. Test independently before interpreting daily behaviour.

[Input hashes](pilots/sitbreak/inputs.sha256) · [Script](pilots/sitbreak/benchmark.py) · [Recorded results](pilots/sitbreak/results.json)

### 08 · [SensorBudget](pilots/sensorbudget/README.md)

Valinta tehtiin kuuden henkilön mittauksilla ja arvioitiin kahdella muulla henkilöllä. Vasemman jalan anturi oli yhden laitteen valinta tässä aineistossa. Tulos voi vaihtua osallistujajoukon mukana.

The single left-leg sensor selected by inner validation reached 0.557 macro F1 on two held-out participants. Five devices reached 0.683. The selected two-device configuration was slightly worse than one device.

Cost counts devices and ignores battery draw. With few participants the winning subset can be unstable.

[Input hashes](pilots/sensorbudget/inputs.sha256) · [Script](pilots/sensorbudget/benchmark.py) · [Recorded results](pilots/sensorbudget/results.json)

### 09 · [RegainClock](pilots/regainclock/README.md)

Ranskan otteluissa tarkasteltiin 49 537 tilannetta. Ero pelkän kenttäalueen perusteella tehtyyn arvioon oli pieni. Mittari ei yksin kuvaa prässiä tai varsinaista pallonhallintaa.

On French events, Brier loss was 0.15684 versus 0.15758 for spatial cells. This is a small difference. Evaluate additional leagues and independently audited changes of control before interpreting it.

This event-stream proxy misses unrecorded actions, actions other than passes and control without passing. It does not identify pressing tactics.

[Input hashes](pilots/regainclock/inputs.sha256) · [Script](pilots/regainclock/benchmark.py) · [Recorded results](pilots/regainclock/results.json)

### 10 · [InningsRange](pilots/inningsrange/README.md)

Testin 426 pelitilanteessa keskimääräinen poikkeama oli 21,67 juoksua. Tavoiteltu 80 prosentin vaihteluväli kattoi 69,5 prosenttia tuloksista, joten väli jäi liian kapeaksi.

MAE was 21.67 runs compared with 24.58 for the run-rate projection. The central 80% interval covered only 69.5% of outcomes. Recalibrate before relying on these bounds.

Training and inference must use the same landmarks and competition rules. Rain-curtailed matches and innings already over at the landmark are outside scope.

[Input hashes](pilots/inningsrange/inputs.sha256) · [Script](pilots/inningsrange/benchmark.py) · [Recorded results](pilots/inningsrange/results.json)

### 11 · [StrideCheck](pilots/stridecheck/README.md)

Juoksumatolla opetettua mallia kokeiltiin 117 askelsyklillä muilla juoksijoilla eri alustalla. Keskimääräinen poikkeama pieneni noin 14 prosenttia, kun tarkasteluun valittiin luotettavimmaksi arvioitu puolikas.

On 117 held-out overground strides, MAE was 0.0309 in source units. Retaining the half with the smallest expected error reduced MAE to 0.0265. Different athletes and surfaces change together in this test.

Error estimates may fail on new surfaces. A research tool for quality checks only. Force output units match the chosen training labels.

[Input hashes](pilots/stridecheck/inputs.sha256) · [Script](pilots/stridecheck/benchmark.py) · [Recorded results](pilots/stridecheck/results.json)

### 12 · [HoldTrace](pilots/holdtrace/README.md)

Testissä oikea ote löytyi 77,6 prosentissa 732 peitetystä kohdasta. Käyttäjä tarvitsee valmiit otetiedot ja tiedon puuttuvan merkinnän paikasta.

The model restored 77.6% of 732 hidden interior contacts, compared with 9.7% for a route-and-limb mode. This is a constrained reconstruction task with both adjacent contacts visible.

Input consists of annotated contacts. Visibility without contact annotations cannot be inferred. No computer vision or automatic correction. Unseen holds cannot be proposed.

[Input hashes](pilots/holdtrace/inputs.sha256) · [Script](pilots/holdtrace/benchmark.py) · [Recorded results](pilots/holdtrace/results.json)

### 13 · [SetBoundary](pilots/setboundary/README.md)

Tulosta verrattiin 19 henkilön harjoituksissa aikaan, jolle oli kirjattu toistoja. Testi mittasi aktiivisen ajan löytymistä. Sarjojen täsmälliset rajat vaativat oman arvioinnin.

Active-time F1 was 0.743 on first visits from 19 held-out people, versus 0.394 for marking the entire recording as active. Counted segments may omit other genuinely active movements.

The method targets sustained counted exercises. It cannot infer intended splits within continuous activity. Timestamps refer to window centers.

[Input hashes](pilots/setboundary/inputs.sha256) · [Script](pilots/setboundary/benchmark.py) · [Recorded results](pilots/setboundary/results.json)

### 14 · [SensorSwap](pilots/sensorswap/README.md)

Oikea järjestys löytyi 93 mittausjaksolla 94:stä. Järjestyksiä vaihdeltiin tallennetuissa tiedoissa. Käytössä irronneita tai siirtyneitä antureita ei kokeiltu.

Across 94 windows with known permutations, 93 assignments were exactly correct. No unchanged window triggered an alert in this small sample. Physical sensor swaps remain untested.

The synthetic swap test measures channel permutations. Mounting angle and physical dislodgement are different failure modes.

[Input hashes](pilots/sensorswap/inputs.sha256) · [Script](pilots/sensorswap/benchmark.py) · [Recorded results](pilots/sensorswap/results.json)

### 15 · [RallySearch](pilots/rallysearch/README.md)

Jokaisesta 270 hausta poistettiin yksi lyönti. Alkuperäinen ralli oli aina valmiiksi hakemistossa. Valmentajat eivät ole vielä arvioineet ehdotusten hyötyä.

The target appeared among the first five results for all 270 shortened queries. Each target was present in the index. This easy known-item test gives no evidence about coach preferences.

Results reflect sequence similarity. Tactical usefulness requires independent coach review. Videos and tracking data are excluded.

[Input hashes](pilots/rallysearch/inputs.sha256) · [Script](pilots/rallysearch/benchmark.py) · [Recorded results](pilots/rallysearch/results.json)

### 16 · [ServeMap](pilots/servemap/README.md)

Vuoden 2025 aineistossa oli 90 301 testipistettä. Pistetilanteen tuoma lisähyöty jäi pieneksi verrattuna pelaajan ja syöttöpuolen tietoihin. Tennis Abstractin aineistolla on erilliset käyttöehdot.

Score-conditioned log loss was 0.92065 compared with 0.92264 for the player-side reference on 90,301 points. The small gain warrants testing on more seasons before drawing tactical conclusions.

The point sample and charting coverage may be selective. Execute only on authorized input. The optional Tennis Abstract input is CC BY-NC-SA 4.0. No points or player models included.

[Input hashes](pilots/servemap/inputs.sha256) · [Script](pilots/servemap/benchmark.py) · [Recorded results](pilots/servemap/results.json)

### 17 · [KenttaPari](pilots/kenttapari/README.md)

Kokeessa käytettiin LIPAS-nimiä sekä simuloituja sijainteja ja kaksoiskirjauksia. Ensimmäisestä sadasta parista 93 vastasi keinotekoista sääntöä. Tulos ei kerro rekisterin todellisten virheiden määrää.

Of the first 100 flagged pairs, 93 matched the artificial duplicate rule, compared with 39 sorted by distance. The generator creates simple edits and numeric suffixes. No real duplicate labels were available.

Review-only utility. A shared facility address is not proof of identity. The included simulation tests numbered neighbours, not the prevalence of duplicates in Finland.

[Input hashes](pilots/kenttapari/inputs.sha256) · [Script](pilots/kenttapari/benchmark.py) · [Recorded results](pilots/kenttapari/results.json)

### 18 · [VolleyRepair](pilots/volleyrepair/README.md)

Ohjelma palautti kaikki 150 piilotettua merkintää simulaatiossa. Yksinkertaiset tapahtumasäännöt helpottivat tehtävää. Oikeilla ottelukirjauksilla tulosta ei ole vahvistettu.

All 150 hidden tokens were recovered under the small simulation grammar. This ceiling result may be a property of the grammar. Real scouting errors and intact match logs still need evaluation.

This diagnostic evaluates substitutions at known positions. Real scouting conventions vary. Suggested changes must be checked against the source match.

[Input hashes](pilots/volleyrepair/inputs.sha256) · [Script](pilots/volleyrepair/benchmark.py) · [Recorded results](pilots/volleyrepair/results.json)

### 19 · [BracketLab](pilots/bracketlab/README.md)

Yhdessä 12 joukkueen ja 30 ottelun simulaatioasetelmassa tasaisten ottelujen osuudet olivat 51,6 % tuloksiin perustuvalla parituksella ja 32,1 % arvonnalla. Edellinen tuotti myös enemmän uusintaotteluita.

With 30 games across 12 teams, adaptive pairing delivered a 51.6% close-match rate in the logistic simulation, compared with 48.9% for noisy seeding and 32.1% for random pairing. Adaptive pairing also produced more rematches than the random policy.

Simulation only. This compares pairing policies over complete rounds. Byes, elimination brackets, simultaneous court constraints and player experience are outside this model.

[Input hashes](pilots/bracketlab/inputs.sha256) · [Script](pilots/bracketlab/benchmark.py) · [Recorded results](pilots/bracketlab/results.json)

### 20 · [PulseWindow](pilots/pulsewindow/README.md)

Kahdella testihenkilöllä virhe oli keskimäärin 4,59 lyöntiä minuutissa, kun 75 % jaksoista säilytettiin. Pelkän liikkeen perusteella valituilla jaksoilla se oli 10,43. Käyttötarkoitus on tutkimusaineiston laadunvalvonta.

Retaining 75% of windows by estimated error gave 4.59 bpm MAE versus 10.43 bpm by motion alone on two held-out participants. Across all windows the spectral estimator missed by 12.79 bpm on average. Activity-specific retention needs further study.

Research quality control only. Results apply to this peak estimator. Excluding intense motion can change the population under analysis. Never use as clinical guidance.

[Input hashes](pilots/pulsewindow/inputs.sha256) · [Script](pilots/pulsewindow/benchmark.py) · [Recorded results](pilots/pulsewindow/results.json)
