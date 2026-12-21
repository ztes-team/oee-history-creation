# Seobe II — kako iz tri partiture nastaje pravilo za četvrtu

U [prvom ogledu](../DESIGN.md) program je znao koje pitanje da postavi. Tražio je parove radnji koje su uvek išle istim redom. Ovde ga pitamo šta može da izvede ako mu damo samo opštu operaciju analogije. Može li promenu koja vodi od jedne partiture do druge da prenese na treću?

**Rezultat za ove dve istorije** je isti skup mogućih početaka kao u prvom ogledu. Do njega se došlo drugim putem. Kada iz prikaza istorije izostavimo jednu epizodu, razlika između pravila postaje vidljiva.

## Jedan trag od događaja do nove ontologije

G je glas, T truba, K korak, a P pljesak. [Ulazi](../inputs.json) su isti u oba ogleda. Zemlja je GTKP, a Kolo GKTP. Samo se Zora razlikuje. U epilogu Jovan Bogoslov u obe istorije čuva isti zapis.

| Korak | Istorija A | Istorija B |
| --- | --- | --- |
| Zora | GPKT | KTGP |
| Promena koja Zemlju pretvara u Zoru | T ↔ P | G ↔ K |
| Promena koja Zemlju pretvara u Kolo | T ↔ K | T ↔ K |
| Primena prve promene na isto Kolo | GKPT | KGTP |
| Naučene klase radnji | {G} i {K, P, T} | {G, K, T} i {P} |
| Raspored klasa po mestima, sa brojanjem od nule | 0 1 1 1 | 0 0 0 1 |
| Izvršenje uz zajednički prioritet K, P, G, T | **glas → korak → pljesak → truba** | **korak → glas → truba → pljesak** |

U A prva klasa dopušta samo glas. U B ista želja da se počne korakom odmah može da se ispuni. Od svih još neiskorišćenih radnji odgovarajuće klase bira se ona sa najvećim prioritetom. Tako nastaju dve partiture koje se nigde u ove dve istorije nisu pojavile. Istu analogiju možemo da pročitamo iz traga izvođenja, mada izvođač dobija samo šemu uloga i zahtev za novo poglavlje.

### Šta smo dali sistemu

- Sve epizode imaju isti oblik. Svaka od četiri radnje javlja se tačno jednom. Postoji korespondencija između istih mesta u različitim epizodama.
- Ponuđen je opšti način prenošenja promene. Jedna ista zamena oznaka važi za celu partituru i može se ponovo primeniti. Dopuštena je svaka bijekcija, uključujući cikluse.
- Zadati su postupak izgradnje klasa, provera da se njihovim korišćenjem ništa ne dodaje ni gubi i način izbora sledeće radnje. Cilj ostaje isti, sačuvati Jovanov zapis i izvesti svaku radnju jednom.

### Šta je ZTES izveo

U [apstrakciji učenja](learner.py) računaju se konkretne zamene, sve partiture koje one mogu da proizvedu i poreklo svake od njih. Zatim se za svako mesto okupe sve radnje koje se na njemu mogu pojaviti. Jednaki skupovi postaju jedna uloga. Ako uloge dopuštaju tačno izvedeni skup partitura, nova ontologija nosi samo klase i njihov raspored. Inače nosi tačno dozvoljene prelaze posle svakog prefiksa.

Nijedna radnja, početna ili završna pozicija nema povlašćen status u učenju. Nema pitanja da li jedna radnja prethodi drugoj. Imena istorija A i B služe samo za poređenje izvan ZTES-a. Nova ontologija se aktivira pre nego što stigne prioritet. Proverava se da li je pravilo izvedeno u okviru zadatog modela. Umetnička vrednost mogućeg nastavka ostaje izvan te provere.

## Kako proveriti nalaz

Iz korena raspakovanog paketa pokrenite

```sh
python -B -X utf8 examples/migrations/discover.py
```

[Program](../discover.py) izvršava ZTES Minimal lokalno i poredi rezultate sa sačuvanim zapisima. Za prvi ogled komanda se završava sa `run.py` umesto `discover.py`. Originalni rezultati ulaze samo u završno poređenje. Opcija `--write` obnavlja rezultate odgovarajućeg ogleda.

U zapisima [A](results/A.jsonl) i [B](results/B.jsonl) tražite polje `coord.n`. Događaj 16 je Zora, 19 epilog, a 20 sadrži predlog i prihvaćenu novu ontologiju. U polju `payload.images` čitaju se slike oznaka redom G, T, K, P. U oba zapisa `payload.proof[4] = [2, 0]` znači da je peta partitura izvedena iz treće, Kola, primenom prve zamene. Polje `payload.specifications[0].constants` sadrži klase i njihov raspored. Prioritet stiže u 21. Potezi 22–25 koriste adresu ontologije iz 20. Događaj 26 zaključuje novo poglavlje.

## Provere i granice

| Provera | Nalaz |
| --- | --- |
| Neizmenjena početna ontologija | Obe istorije vraćaju poslednju partituru GKTP za sva 24 prioriteta. |
| Sve tri epizode | Po šest dostižnih partitura, od kojih su tri nove za datu istoriju. Dve su zajedničke istorijama. |
| Isti prioritet, različite istorije | Različit prvi potez u 16 od 24 slučaja. Različita cela partitura u 22 od 24. |
| Ista istorija, dva postupka učenja | Svih 48 izlaznih partitura podudara se sa prvim ogledom. |
| Neutralne oznake u, v, w, x | Svih 24 preimenovanja po istoriji čuvaju klase, trag izvođenja i izlaz za izabrani prioritet kada vratimo imena. |
| [Zora sakrivena u A](results/A-without-zora.jsonl) i [Zora sakrivena u B](results/B-without-zora.jsonl) | Isti predlog, ista ontologija i isti izlaz GKTP. |

U posebnoj kontroli predstava i završna slika ostaju cele. Samo apstrakcija učenja i njen kriterijum vide po dve epizode. Od epiloga dobijaju jedino podatak da se dogodio. Za obe metode proveravamo da li izostavljena epizoda pripada skupu mogućih izlaza, nezavisno od konkretnog prioriteta.

| Skrivena epizoda | Broj dopuštenih partitura po istoriji, analogija / prethodnost | Obuhvaćena skrivena, analogija / prethodnost |
| --- | --- | --- |
| Zemlja | 3 / 3 | 0 od 2 / 0 od 2 |
| Zora | 2 / 2 | 0 od 2 / 0 od 2 |
| Kolo | 2 / 6 | 0 od 2 / 2 od 2 |

Kad sakrijemo Zemlju, preostala promena ciklično menja tri oznake. Nezavisna zamena članova te klase dopustila bi šest partitura, a iz promene se izvode samo tri. Zato ZTES zadržava tačne prelaze. Kad sakrijemo Kolo, staro pravilo obuhvata obe skrivene partiture, ali dopušta i četiri mogućnosti više po istoriji. Obuhvat nije isto što i tačno predviđanje.

**Zaključak.** Na ovom primeru ZTES može iz istorije izgraditi izvršnu ontologiju bez unapred zadate relacije prethodnosti. Pretpostavka o prenosivosti zamena i dalje dolazi od autora modela. Tri epizode nisu dovoljne da utvrdimo koja je porodica pravila prava. To se posebno vidi po tome što postupci sa istim ponašanjem na punoj istoriji različito generalizuju kada se deo istorije sakrije.

[Formalizacija i dokaz](FORMAL.md) · [Rezultati svih provera](results/summary.json) · [Početna ontologija A](results/A-frozen.jsonl) · [Početna ontologija B](results/B-frozen.jsonl)
