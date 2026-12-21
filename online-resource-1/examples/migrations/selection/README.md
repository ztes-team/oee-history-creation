# Seobe III — kada istorija menja način učenja

**ZTES može da izabere koji od dva ponuđena mehanizma da aktivira.** U obe izvorne istorije izabrao je prethodnost. U dve kontrolne istorije izabrao je analogiju. U njima promena cilja, uz iste opažene partiture i iste ranije predloge, menja i način učenja i izvedbu.

G označava glas, T trubu, K korak i P pljesak. [Izvorni ulazi](../inputs.json) i dalje imaju istu Zemlju GTKP i isto Kolo GKTP. Zora je GPKT u A i KTGP u B. To su konstruisane epizode. Kontrole služe proveri mehanizma.

## Kako nastaje odluka

1. Posle Zemlje i Zore oba postupka dobijaju iste dve partiture. Prvi čuva odnose prethodnosti, a drugi prenosi zamene oznaka po analogiji. ZTES u zapis unosi oba skupa mogućih nastavaka pre nego što dobije Kolo.
2. Posle Kola apstrakcija `assess` ocenjuje ranije predloge prema izabranom cilju. Apstrakcija `choose` za odluku dobija samo dva podatka o uspehu i uslove za aktivaciju. Ne vidi istoriju A ili B, samu partituru, ni budući prioritet.
3. Ako tačno jedan mehanizam ispunjava cilj, `choose` aktivira njegov izvršni program za `learn`. Ako su izjednačeni, beleži uzdržavanje i zadržava početnu ontologiju, koja ponavlja Kolo. Dok ocene ne stignu, odluka čeka.
4. Aktivirani `learn` koristi sve tri partiture i izgrađuje novu ontologiju za `chapter`. Tek tada stiže prioritet. Nepromenjeni kriterijumi proveravaju ovlašćenja, svaku radnju i očuvanje Jovanovog zapisa.

Sistem sam bira između dva unapred raspoloživa programa. Autori su zadali šta se smatra uspehom i kako se postupa pri izjednačenju. Mehanizmi učenja i eshatološki kriterijumi imaju zasebne specifikacije.

## Šta čini razliku

**Osnovni uslov.** Oba skupa sadrže samo dopuštene partiture. Očuvanje zapisa i po jedno izvođenje svake radnje proveravaju se pri izvršavanju. Sama dopustivost ne razdvaja mehanizme ni u jednom od osam slučajeva.

**Kontinuitet.** Da li je mehanizam pre Kola dopuštao upravo ono Kolo koje je kasnije zabeleženo? U izvornim A i B prethodnost je dopuštala šest mogućnosti, a analogija dve. Kolo je među šest. Posle učenja na sve tri epizode, oba mehanizma daju iste izlaze za sva 24 prioriteta u svakoj izvornoj istoriji. Odluka o izboru je vidljiva u zapisu, a poređenje sa drugim mehanizmom pokazuje da tu nema razlike u ponašanju.

**Preostala mogućnost stvaranja.** Posle prvih rezultata uvedena je dodatna istraživačka provera. Da li među ranije zapisanim predlozima posle Kola ostaje bar jedna partitura koju još nismo videli? Ovaj indikator meri raspoloživu mogućnost. Novina stvarnog izlaza proverava se posebno.

### Ista istorija, dva različita cilja

U kontroli **A-34** u Zemlji su zamenjene treća i četvrta radnja. Zemlja je sada GTPK, Zora ostaje GPKT, Kolo ostaje GKTP. U oba pokušaja svaki mehanizam daje isti predlog kao pre promene cilja.

| Mehanizam | Pre Kola dopušta | Obuhvatio Kolo | Posle Kola ostaje neizvedeno |
| --- | --- | --- | --- |
| Prethodnost | GTPK, GPKT, GPTK | Ne | GPTK |
| Analogija | GTPK, GPKT, GKTP | Da | Ništa |

Uz prioritet K, P, G, T dobijamo sledeće.

| Cilj | Aktivirani mehanizam | Prvo izvršenje | Novih izlaza među 24 prioriteta |
| --- | --- | --- | --- |
| [Kontinuitet](results/A-34.jsonl) | Analogija | G K **T** P | 0 |
| [Preostala mogućnost](results/A-34-unused.jsonl) | Prethodnost | G K **P** T | 12 |

Promena je na trećem potezu. Nova partitura GKPT razlikuje se i od ranijeg neizvedenog predloga GPTK jer odabrani mehanizam sada iznova uči iz sve tri epizode. Dvanaest izlaza obuhvata tri različite nove partiture. U [B-12](results/B-12.jsonl) promena cilja takođe menja mehanizam, ali razlika nastaje već na [drugom potezu](results/B-12-unused.jsonl).

### Sve kontrole sa istim epilogom

Uz A i B proverene su sve tri pojedinačne zamene susednih radnji u Zemlji za svaku istoriju. Oznaka 12 znači da su zamenjene prva i druga radnja. Zora, Kolo, replika i završna slika ostaju isti unutar svake porodice. Poslednja kolona poredi izlaze između dva cilja za iste prioritete.

| Istorija | Zemlja | Kontinuitet | Preostala mogućnost | Različiti izlazi od 24 |
| --- | --- | --- | --- | ---: |
| A | GTKP | prethodnost | prethodnost | 0 |
| A-12 | TGKP | prethodnost | uzdržavanje | 22 |
| A-23 | GKTP | uzdržavanje | uzdržavanje | 0 |
| A-34 | GTPK | analogija | prethodnost | 12 |
| B | GTKP | prethodnost | prethodnost | 0 |
| B-12 | TGKP | analogija | prethodnost | 12 |
| B-23 | GKTP | uzdržavanje | uzdržavanje | 0 |
| B-34 | GTPK | prethodnost | uzdržavanje | 20 |

U A-12 i B-34 oba mehanizma imaju neiskorišćene predloge. Zbog izjednačenja sistem ponavlja Kolo. To otkriva cenu opreznog pravila. Mehanizam koji zadovoljava indikator može ostati neaktivan, a samim tim i mogućnost novine neiskorišćena.

### Isti predlozi, drugačije iskustvo

U zasebnoj kontroli za A-34 zadržan je potpuno isti zapis do prijema Kola. Promenjeno je samo Kolo, pa se ovde može promeniti i epilog. Od 24 moguća opažanja jedno bira analogiju (GKTP), jedno [prethodnost (GPTK)](results/A-34-changed-kolo.jsonl), u dva su oba uspela, a u dvadeset nijedan. To su sve mogućnosti malog modela. Njihovi brojevi ne procenjuju verovatnoću uspeha u drugim predstavama.

## Provera zapisa

U [zapisu A](results/A.jsonl) i [zapisu B](results/B.jsonl) brojevi su vrednosti polja `coord.n`. Adresa koju jedan događaj nosi u `coord.carries.specs[0].addr` mora biti ista kao `coord.ontology` događaja koji tu ontologiju koristi.

| Događaj | Značenje |
| --- | --- |
| 21–22 | Zemlja i Zora |
| 23 | Zapis oba skupa mogućih nastavaka |
| 24–26 | Replika, stvarno Kolo i epilog |
| 27 | Ocena ranijih predloga pod izabranim kriterijumom |
| 28 | Izbor i aktivacija ontologije učenja |
| 29 | Prva primena izabranog mehanizma i aktivacija ontologije poglavlja |
| 30 | Prijem prioriteta |
| 31–34 | Izvršenje četiri radnje |
| 35 | Provera i zaključenje |

Pri uzdržavanju događaj 28 ne nosi novu specifikaciju. Događaj 29 tada prima prioritet, a izvršenje nastavlja početna ontologija.

Pokrenite iz korena paketa sa CPythonom 3.12 ili novijim.

```sh
python -B -X utf8 examples/migrations/selection_test.py
```

Program bez mreže ponovo izvršava 800 slučajeva. Za osam istorija i 24 prioriteta proverava dva cilja i oba fiksna mehanizma (768), još osam puta proverava osnovni uslov i 24 puta menja Kolo u posebnoj kontroli. Svaki zapis prolazi oba režima reprodukcije. Sačuvano je 19 detaljnih tragova i zbirni rezultat sa pojedinačnim ishodima. Opcija `--write` obnavlja samo ovu seriju.

**Granica nalaza.** Za svaku istoriju postoji samo jedna vremenski odvojena provera, na Kolu. Posle nje Kolo ulazi u učenje. Četvrta nezavisna epizoda ne postoji. Nema osnova za tvrdnju da će odabrani postupak biti bolji na sledećoj predstavi. Rezultati prvih ogleda bili su poznati autorima pre ovog poređenja.

[Formalizacija](FORMAL.md) · [Politika izbora u ZTES-u](policy.py) · [Program i kontrole](../selection_test.py) · [Svi rezultati](results/summary.json)
