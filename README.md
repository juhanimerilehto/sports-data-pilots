# Sports Data Pilots

[English](README.en.md) · Pilotit 01–20 · [DOI 10.5281/zenodo.25854236](https://doi.org/10.5281/zenodo.25854236) · [Viitetiedot](CITATION.cff)

**Voiko pyörälaskurin puuttuvan tunnin arvioida muiden laskurien tiedoista? Entä mistä huomaa, että kahden liikeanturin tiedot vaihtuivat keskenään?** Tässä kokoelmassa on 20 Python-pilottia urheilun ja liikunnan datan analyysiin. Voit tutkia valmiita esimerkkejä tai kokeilla menetelmiä omilla tiedoillasi.

[Lataa selainopas · HTML](https://github.com/juhanimerilehto/sports-data-pilots/releases/download/v1.0.0/Sports-Data-Pilots.html) · [Lataa kokoelma · ZIP](https://github.com/juhanimerilehto/sports-data-pilots/releases/download/v1.0.0/Sports-Data-Pilots-1.0.0.zip) · [Kuvitettu PDF](guide/Sports-Data-Pilots.pdf) · [PowerPoint](guide/Sports-Data-Pilots.pptx) · [Vertailukokeet](EVALUATION.md)

## Avaa esimerkit selaimessa

Avaa ladattu HTML-tiedosto selaimessa. Jos latasit kokoelman, pura ZIP ja avaa `guide/Sports-Data-Pilots.html`. PDF-opas on mukana ZIP-paketissa. Valitse aihe, tarkastele koetta ja lataa halutessasi esimerkkisyöte tai sen laskettu tulos. Hakemisto toimii ilman asennuksia ja verkkoyhteyttä. Voit avata yksittäisen pilotin lisäämällä osoitteen loppuun esimerkiksi `?pilot=06&lang=fi`.

Esimerkit käyttävät synteettistä dataa. Jokaisella työkalulla on erillinen vertailukoe. Näet sen tuloksen, koeasetelman, alkuperäislähteet ja rajoitukset pilotin omasta englanninkielisestä ohjeesta.

## Aja ensimmäinen pilotti

Käytä erillistä Python-ympäristöä. Kokeet on toistettu Pythonilla 3.10.9. Yhteispaketti tukee Pythonin versioita 3.10–3.12. Aja komennot kokoelman pääkansiosta. Asennus voi hakea riippuvuuksia verkosta.

~~~sh
python -m pip install .
python -m sports_data_pilots list --fi
python -m sports_data_pilots run BikeBalance
~~~

Komento arvioi, miltä kaupunkipyöräasemilta pyöriä lähtee aamulla enemmän kuin niille palautetaan. Kokeile seuraavaksi omia lukuja. Luo syöte, muokkaa sitä ja suorita viimeinen komento. Tiedostojen nimien on oltava uusia.

~~~sh
python -m sports_data_pilots describe 06
python -m sports_data_pilots example 06 --output sample.json
python -m sports_data_pilots run 06 sample.json --output report.json
~~~

Sama analyysi Pythonissa

~~~python
from sports_data_pilots import demo, run

data = demo("BikeBalance")
result = run("BikeBalance", data)
print(result[0])
~~~

[Yhteisen asennuspaketin](release/sports_data_pilots-1.0.0-py3-none-any.whl) voi asentaa myös suoraan. Yksittäisen pilotin asentamiseen riittää esimerkiksi `python -m pip install ./pilots/bikebalance`. Sen jälkeen komento `python -m bikebalance` ajaa esimerkin. Kokoelman oma asennus käyttää nimiavaruutta `sports_data_pilots`.

## Valitse kysymys

| Nro | Pilotti | Mitä voi tutkia? | Koe |
|---|---|---|---|
| 01 | [CycleGap](pilots/cyclegap/README.md) | Montako pyöräilijää ajoi ohi katkon aikana? | [JSON](pilots/cyclegap/results.json) |
| 02 | [SkiSwitch](pilots/skiswitch/README.md) | Mitä tekniikkaa hiihtäjä käyttää? | [JSON](pilots/skiswitch/results.json) |
| 03 | [StepGap](pilots/stepgap/README.md) | Montako askelta mittarilta jäi väliin? | [JSON](pilots/stepgap/results.json) |
| 04 | [LajiLuokka](pilots/lajiluokka/README.md) | Mikä liikuntapaikka on kyseessä? | [JSON](pilots/lajiluokka/results.json) |
| 05 | [TurnOrRest](pilots/turnorrest/README.md) | Milloin uimari kääntyi päädyssä? | [JSON](pilots/turnorrest/results.json) |
| 06 | [BikeBalance](pilots/bikebalance/README.md) | Miltä asemilta pyörät vähenevät aamulla? | [JSON](pilots/bikebalance/results.json) |
| 07 | [SitBreak](pilots/sitbreak/README.md) | Milloin istuminen keskeytyi? | [JSON](pilots/sitbreak/results.json) |
| 08 | [SensorBudget](pilots/sensorbudget/README.md) | Mihin liikeanturi kannattaa kiinnittää? | [JSON](pilots/sensorbudget/results.json) |
| 09 | [RegainClock](pilots/regainclock/README.md) | Ehtiikö joukkue syöttää viidessä sekunnissa? | [JSON](pilots/regainclock/results.json) |
| 10 | [InningsRange](pilots/inningsrange/README.md) | Montako pistettä krikettijoukkue saa? | [JSON](pilots/inningsrange/results.json) |
| 11 | [StrideCheck](pilots/stridecheck/README.md) | Kuinka paljon askel jarruttaa juoksua? | [JSON](pilots/stridecheck/results.json) |
| 12 | [HoldTrace](pilots/holdtrace/README.md) | Mikä kiipeilyote jäi kirjaamatta? | [JSON](pilots/holdtrace/results.json) |
| 13 | [SetBoundary](pilots/setboundary/README.md) | Milloin treenisarja alkaa ja päättyy? | [JSON](pilots/setboundary/results.json) |
| 14 | [SensorSwap](pilots/sensorswap/README.md) | Menivätkö anturien tiedot sekaisin? | [JSON](pilots/sensorswap/results.json) |
| 15 | [RallySearch](pilots/rallysearch/README.md) | Mistä löytyy tuttu sulkapalloralli? | [JSON](pilots/rallysearch/results.json) |
| 16 | [ServeMap](pilots/servemap/README.md) | Mihin pelaaja syöttää tasatilanteessa? | [JSON](pilots/servemap/results.json) |
| 17 | [KenttaPari](pilots/kenttapari/README.md) | Onko sama kenttä rekisterissä kahdesti? | [JSON](pilots/kenttapari/results.json) |
| 18 | [VolleyRepair](pilots/volleyrepair/README.md) | Mikä lentopallorallin tapahtuma puuttuu? | [JSON](pilots/volleyrepair/results.json) |
| 19 | [BracketLab](pilots/bracketlab/README.md) | Miten turnaukseen saa tasaisia otteluita? | [JSON](pilots/bracketlab/results.json) |
| 20 | [PulseWindow](pilots/pulsewindow/README.md) | Milloin sykelukemaa kannattaa epäillä? | [JSON](pilots/pulsewindow/results.json) |

## Käyttö ja viittaaminen

Tarkista, että aineiston aikaväli, yksiköt ja mittaustapa sopivat valittuun menetelmään. Arvioi tulos itsenäisellä aineistolla ennen käyttöä. Pidä tunnisteet ja alkuperäiset mittaustiedostot poissa versionhallinnasta. Sykepilotti on tarkoitettu tutkimusaineiston laadun tarkistamiseen.

Kokoelman ylläpitäjä on Juhani Merilehto · University of Turku - Faculty of Technology. Viittaa [kokoelmaan](CITATION.cff) ja nimeä käyttämäsi pilotti ja versio. Ohjelmat ja dokumentaatio on toteutettu tekoälyavusteisesti. [MIT-lisenssi](LICENSE) koskee ohjelmakoodia. Ulkopuolisten aineistojen ja lähteiden käyttöehdot ovat erillisiä. Kuvitettu opas käyttää tätä kokoelmaa varten tuotettuja tekoälykuvia.

[Liikelabra](https://github.com/juhanimerilehto/liikelabra) sisältää seuraavat 20 pilottia. Siinä voit analysoida omia taulukoita suoraan selaimessa.
