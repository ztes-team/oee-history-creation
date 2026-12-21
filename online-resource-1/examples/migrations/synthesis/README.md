# Seobe IV — može li ZTES da izgradi nov mehanizam učenja?

U [trećem ogledu](../selection/README.md) izabrani program već se nalazio u katalogu. U ovom ogledu početna apstrakcija učenja je neaktivna. ZTES iz zapisa poređenja i ishoda Kola sastavlja izraz, ugrađuje ga u izvršni program za učenje i aktivira ga. Taj program iz konkretnih epizoda izvodi pravilo za novo poglavlje.

**Na obe izvorne istorije ZTES je sastavio isti program.** Za novu partituru traži raniju epizodu sa istom prvom i istom poslednjom radnjom. Konkretni parovi koje će taj program naučiti zavise od istorije na kojoj se izvrši.

## Jedan program, dva različita naučena paterna

G označava glas, T trubu, K korak, a P pljesak. [Ulazi](../inputs.json) su isti kao u prva tri ogleda. Kolo u obe istorije ima oblik GKTP, a epilog ostaje isti.

| Šta je zabeleženo ili izvedeno | Istorija A | Istorija B |
| --- | --- | --- |
| Zemlja, Zora, Kolo | GTKP, GPKT, GKTP | GTKP, KTGP, GKTP |
| Uočeni parovi prve i poslednje radnje | G…P, G…T | G…P, K…P |
| Sve dopuštene partiture | GTKP, GPKT, GKTP, **GKPT** | GTKP, KTGP, GKTP, **KGTP** |
| Prvo izvršenje za prioritet K, P, G, T | glas, korak, pljesak, truba | korak, glas, truba, pljesak |

Podebljane partiture nisu viđene u tri epizode svoje istorije. Za prvobitni prioritet i oba ranija postupka daju iste izlaze. Za osam od 24 prioriteta u svakoj istoriji novi postupak daje drugačiji izlaz od oba ranija postupka.

| Istorija | Isti ulazni prioritet | Prethodnost i analogija | Novi postupak | Prva razlika |
| --- | --- | --- | --- | --- |
| A | G T P K | G T **P** K | G T **K** P | treća radnja |
| B | T G K P | **T** G K P | **G** T K P | prva radnja |

Razlika se odnosi na odluku pri istom prioritetu. U A i B nove četiri mogućnosti su podskup ranijih šest. Uže pravilo dopušta po jednu ranije neizvedenu partituru, a ranija dva postupka po tri. Kada je cilj raznovrsnost, to je važan gubitak.

## Odakle je program došao

Zadali smo poređenje radnji na istom mestu u dve partiture, logičke operacije „i“ i „ili“ i proveru da li postoji odgovarajuća epizoda. Svako od četiri mesta može se upotrebiti najviše jednom u izrazu. Granica ogleda je tri poređenja. Nijedno mesto nema prednost. Programi iz prethodnih ogleda služe samo za poređenje ishoda.

1. ZTES posle Zemlje i Zore za svako mesto beleži koje se od 24 partiture poklapaju sa svakom od tih epizoda. Time čuva i podatak koja epizoda potvrđuje poklapanje.
2. Po prijemu Kola ocenjuje taj zapis. Program sastavlja **posle** ovog iskustva. Da bi bio prihvatljiv, primenjen samo na prve dve partiture mora da dopusti sve tri opažene i bar jednu još neizvedenu.
3. Od prihvatljivih programa traži onaj sa najmanjim skupom mogućnosti, a zatim najmanjim brojem operacija i poređenja. Ako više izraza ostane izjednačeno, zadržava početnu ontologiju koja ponavlja Kolo.
4. Izabrani izraz postaje telo nove ontologije za učenje. Ona se izvršava na sve tri epizode i gradi ontologiju poglavlja. Zahtev za prioritet stiže tek potom.

U A i B već posle četiri jednostavna i 24 složena izraza dostignuta je donja granica od četiri partiture. Nezavisna provera svih 172 izraza potvrdila je ishod. Pet izraza ostvaruje isti minimalni skup, a jedan je najkraći među njima. Podaci sami ne određuju jedinstveno pravilo.

### Zašto je bitno da li se radnje nalaze u istoj epizodi

U [kontroli A-12](results/A-12.jsonl) zamenjena su prva dva mesta u Zemlji. Partiture sada glase TGKP, GPKT i GKTP. Da bi objasnio Kolo iz prve dve epizode, program mora da prihvati početno G iz Zore i završno P iz Zemlje. Nijedna od te dve epizode nema obe radnje na traženim mestima.

ZTES je sastavio izraz sa **dve zasebne provere postojanja**. Za prvu i poslednju radnju sada mogu da posluže različite epizode. Kada na tom istom prefiksu izvršimo neizmenjeni program iz A, on isključuje Kolo. Novi program iz A-12 ga uključuje. Tako se vidi promena samog načina učenja.

## Kontrole

| Istorije | Izvedeni mehanizam uz prednost užem skupu | Kada je najvažniji kraći program |
| --- | --- | --- |
| A i B | Prva i poslednja radnja u istoj epizodi | A koristi samo prvo, B samo poslednje mesto |
| A-12 i B-34 | Prva i poslednja radnja mogu biti iz različitih epizoda | Uzdržavanje |
| A-34 i B-12 | A-34 koristi prvo mesto, B-12 poslednje | Isto |
| A-23 i B-23 | Uzdržavanje zbog šest jednako rangiranih izraza po istoriji | A-23 koristi prvo mesto, B-23 poslednje |

Brojevi označavaju zamenjena susedna mesta u Zemlji. U posebnoj kontroli prve dve epizode A i zapis poređenja ostaju isti, a menjamo isključivo Kolo. Među 24 moguća Kola nastalo je sedam različitih programa. U šest slučajeva sistem se uzdržao. Promena Kola u toj proveri menja i završnu sliku.

## Kako proveriti

Iz korena paketa pokrenite

```sh
python -B -X utf8 examples/migrations/synthesize.py
```

[Program ogleda](../synthesize.py) proverava oba kriterijuma i oba ranija postupka za osam istorija i 24 prioriteta. Sa 24 promene Kola to daje 792 izvršavanja. Oba režima reprodukcije proveravaju se pri svakom izvršavanju. Šesnaest dodatnih provera zamrznutog programa nad prefiksima koristi funkciju realizacije ZTES-a bez upisa događaja. Nisu uračunate u 792. Za obnovu samo ove serije služi opcija `--write`.

U zapisima [A](results/A.jsonl) i [B](results/B.jsonl) potražite `coord.n`. Događaj 25 beleži poređenja, 27 Kolo, 29 povratnu informaciju, a 30 izgradnju izraza. U 31 pogledajte `payload.specifications[0].body.words`. To je program koji se izvršava u 32 i nosi ontologiju novog poglavlja. Prioritet stiže u 33, a prvi potez u 34. Pri uzdržavanju nema izmene ni izvršenja novog programa.

**Granica nalaza.** Ovo je sinteza programa unutar zadatog jezika. Mi smo zadali operacije, veličinu izraza, kriterijum i izvršavanje poglavlja. Kolo je deo iskustva korišćenog za sintezu. Nema nezavisne četvrte epizode za ocenu prediktivnog kvaliteta. Prethodni rezultati su bili poznati pri osmišljavanju ovog istraživačkog ogleda.

[Formalizacija i dokaz](FORMAL.md) · [Izgradnja programa u ZTES-u](grammar.py) · [Rezultati i sve odluke](results/summary.json) · [A sa prednošću kraćem programu](results/A-shortest.jsonl) · [B sa prednošću kraćem programu](results/B-shortest.jsonl)
