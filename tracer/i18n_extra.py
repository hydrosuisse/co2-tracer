"""Additional texts: introduction tab, step-by-step pooling example, merit order, scenario options,
emission-factor tables and the reference list (APA 6th edition)."""
from __future__ import annotations

EXTRA = {
    "repl_h": {"de": "Die Berechnung in R reproduzieren", "fr": "Reproduire le calcul en R", "en": "Reproduce the calculation in R"},
    "repl_text": {
        "de": "Ein Paket mit den ENTSO-E-Rohdaten eines Monats (Format .rds) und einem R-Skript (englisch kommentiert, mit "
              "dplyr, tidyr, zoo und ggplot2), das alle Schritte der Methode 1 und der Merit-Order-Sicht (Methode 2) nachrechnet: Aufbereitung der "
              "Rohdaten, Saldierung der Grenzflüsse, Pool-Regel für ganz Europa je Viertelstunde, Emissionen und "
              "Intensitäten. Nach jedem Schritt vergleicht das Skript sein Ergebnis mit dem der App "
              "(«OK» oder «DEVIATION») und zeichnet beide Verläufe. Monat im Paket: {month}.",
        "fr": "Un paquet contenant les données brutes ENTSO-E d'un mois (format .rds) et un script R (commenté en anglais, avec "
              "dplyr, tidyr, zoo et ggplot2) qui refait toutes les étapes de la méthode 1 et de la vue selon l'ordre de mérite "
              "(méthode 2) : préparation des données brutes, compensation des flux aux frontières, règle du pool pour "
              "toute l'Europe à chaque quart d'heure, émissions et intensités. Après chaque étape, le script compare "
              "son résultat à celui de l'application (« OK » ou « DEVIATION ») et trace les deux courbes. Mois du paquet : {month}.",
        "en": "A package with one month of raw ENTSO-E data (.rds format) and an R script (English comments; dplyr, "
              "tidyr, zoo and ggplot2) that recomputes every step of method 1 and of the merit-order view (method 2): preparing the raw data, "
              "netting the border flows, the pool rule for all of Europe in every quarter-hour, emissions and "
              "intensities. After each step the script compares its result with the app's (\"OK\" or "
              "\"DEVIATION\") and plots both. Month in the package: {month}."},
    "repl_link": {"de": "Paket herunterladen (.zip)", "fr": "Télécharger le paquet (.zip)", "en": "Download the package (.zip)"},
    "repl_build": {"de": "Paket erstellen", "fr": "Créer le paquet", "en": "Build the package"},
    "repl_month": {"de": "Monat", "fr": "Mois", "en": "Month"},
    "data_status": {"de": "Daten bis {until} · zuletzt geprüft {checked} · tägliche Aktualisierung",
                    "fr": "Données jusqu'au {until} · dernière vérification {checked} · mise à jour quotidienne",
                    "en": "Data until {until} · last checked {checked} · updated daily"},
    "update_running": {"de": "Tägliche Prüfung auf neue ENTSO-E-Daten läuft im Hintergrund …",
                       "fr": "Vérification quotidienne de nouvelles données ENTSO-E en cours en arrière-plan …",
                       "en": "Daily check for new ENTSO-E data is running in the background …"},
    "update_off": {"de": "Automatische Aktualisierung aus (Umgebungsvariable ENTSOE_TOKEN nicht gesetzt)",
                   "fr": "Mise à jour automatique désactivée (variable d'environnement ENTSOE_TOKEN absente)",
                   "en": "Automatic update off (environment variable ENTSOE_TOKEN not set)"},
    "sc_not_computed": {
        "de": "Diese Kombination wurde noch nicht vorberechnet. Sie wird bei der nächsten Aktualisierung der Daten erstellt.",
        "fr": "Cette combinaison n'a pas encore été précalculée. Elle le sera lors de la prochaine mise à jour des données.",
        "en": "This combination has not been precomputed yet. It is created at the next data update."},
    "sc_price_missing": {
        "de": "Für «Preisgeführt» fehlen die Schweizer Day-Ahead-Preise. Einmal `python -m tracer.pipeline fetch` ausführen "
              "(lädt nur die fehlenden Preise, eine kleine Anfrage pro Jahr), dann das Szenario erneut berechnen.",
        "fr": "Les prix day-ahead suisses manquent pour « Selon le prix ». Lancez une fois `python -m tracer.pipeline fetch` "
              "(seuls les prix manquants, une petite requête par année), puis recalculez le scénario.",
        "en": "Swiss day-ahead prices are missing for \"price-guided\". Run `python -m tracer.pipeline fetch` once (only the "
              "missing prices, one small request per year), then run the scenario again."},
    "sc_need_raw": {
        "de": "Für das Szenario werden die ENTSO-E-Rohdaten benötigt (`python -m tracer.pipeline fetch`).",
        "fr": "Le scénario a besoin des données brutes ENTSO-E (`python -m tracer.pipeline fetch`).",
        "en": "The scenario needs the raw ENTSO-E data (`python -m tracer.pipeline fetch`)."},
    "app_title": {"de": "CO₂-eq-Intensität im Schweizer Stromverbrauchsmix",
                  "fr": "Intensité en CO₂-éq. du mix de consommation électrique suisse",
                  "en": "CO₂-eq intensity of the Swiss electricity consumption mix"},
    "title": {"de": "CO₂-eq-Intensität im Schweizer Stromverbrauchsmix",
              "fr": "Intensité en CO₂-éq. du mix de consommation électrique suisse",
              "en": "CO₂-eq intensity of the Swiss electricity consumption mix"},
    "no_data_info": {
        "de": "Noch keine rückverfolgten Daten in `{d}`. Daten im Terminal holen und rückverfolgen: "
              "`python -m tracer.pipeline all` (das ENTSO-E-Token wird aus der Umgebungsvariable `ENTSOE_TOKEN` gelesen). "
              "Zum Ausprobieren ohne Token: `python -m tracer.demo`, dann die App mit `TRACER_DATA=data_demo` starten.",
        "fr": "Pas encore de données tracées dans `{d}`. Les obtenir et les tracer dans le terminal : "
              "`python -m tracer.pipeline all` (le jeton ENTSO-E est lu dans la variable d'environnement `ENTSOE_TOKEN`). "
              "Pour essayer sans jeton : `python -m tracer.demo`, puis lancer l'application avec `TRACER_DATA=data_demo`.",
        "en": "No traced data in `{d}` yet. Fetch and trace them in a terminal: `python -m tracer.pipeline all` (the "
              "ENTSO-E token is read from the environment variable `ENTSOE_TOKEN`). To try without a token: "
              "`python -m tracer.demo`, then start the app with `TRACER_DATA=data_demo`."},
    "sc_europe": {"de": "Wirkung in Europa", "fr": "Effet en Europe", "en": "Effect in Europe"},
    "sc_eu_period": {
        "de": "Summiert über die Winterhalbjahre (Oktober–März) der gewählten Jahre: {w}.",
        "fr": "Somme sur les semestres d'hiver (octobre–mars) des années choisies : {w}.",
        "en": "Summed over the winter half-years (October–March) of the selected years: {w}."},
    "sc_eu_partial": {"de": "nur {m}", "fr": "seulement {m}", "en": "{m} only"},
    "sc_eu_explain": {
        "de": """
Die zusätzliche Schweizer Winterproduktion verdrängt Strom im Ausland. Für jedes Land zeigt die Tabelle die
**Veränderung gegenüber heute (Δ = Szenario − heute)**; negative Werte bedeuten weniger Emissionen.
- **Δ Produktionsemissionen**: Änderung der Emissionen der Kraftwerke *in* diesem Land. Das ist die physische Wirkung,
  die in der Atmosphäre ankommt. Sie entsteht dort, wo Kraftwerke weniger produzieren (Ausgleich bei den Nachbarn).
- **Δ zugeordnete Emissionen**: Änderung der Emissionen, die nach der Pool-Regel dem *Stromverbrauch* dieses Landes
  zugerechnet werden. Weil sauberere Schweizer Exporte und weniger fossile Produktion durch das ganze Netz weiterfliessen,
  sinken sie auch in Ländern, die selbst nichts anders produzieren.
- **Δ g CO₂-eq/kWh**: Änderung der Intensität des Verbrauchsmixes dieses Landes.

**Die Summe über Europa** (Kennzahl oben) ist die gesamte physische Einsparung durch das Szenario. Die zugeordneten
Änderungen verteilen genau diese Summe auf die Länder, deshalb sind beide Summen gleich gross (Kontrolle). Die
Aufteilung «Schweiz» gegenüber «übriges Europa» zeigt, welcher Teil der Einsparung dem Schweizer Verbrauch
gutgeschrieben wird und welcher über die Exporte anderen Ländern zugutekommt.""",
        "fr": """
La production hivernale suisse supplémentaire remplace de l'électricité à l'étranger. Pour chaque pays, le tableau
montre la **variation par rapport à aujourd'hui (Δ = scénario − aujourd'hui)** ; une valeur négative signifie moins
d'émissions.
- **Δ émissions de production** : variation des émissions des centrales situées *dans* ce pays. C'est l'effet physique
  qui atteint l'atmosphère. Il apparaît là où des centrales produisent moins (compensation chez les voisins).
- **Δ émissions attribuées** : variation des émissions attribuées à la *consommation* d'électricité de ce pays selon la
  règle du pool. Comme les exportations suisses plus propres et la baisse de la production fossile se propagent dans
  tout le réseau, elles baissent aussi dans des pays qui ne produisent pas différemment.
- **Δ g CO₂-éq./kWh** : variation de l'intensité du mix de consommation de ce pays.

**La somme sur l'Europe** (indicateur ci-dessus) est l'économie physique totale due au scénario. Les variations
attribuées répartissent exactement cette somme entre les pays ; les deux sommes sont donc égales (contrôle). La
répartition « Suisse » / « reste de l'Europe » montre quelle part de l'économie est créditée à la consommation suisse
et quelle part profite à d'autres pays via les exportations.""",
        "en": """
The extra Swiss winter production displaces electricity abroad. For every country the table shows the **change from
today (Δ = scenario − today)**; negative values mean fewer emissions.
- **Δ generation emissions**: change in the emissions of the power plants *in* that country. This is the physical
  effect that reaches the atmosphere. It arises where plants produce less (balancing by the neighbours).
- **Δ attributed emissions**: change in the emissions attributed to that country's *electricity consumption* under the
  pool rule. Because cleaner Swiss exports and lower fossil output propagate through the whole grid, they also fall in
  countries that produce nothing differently.
- **Δ g CO₂-eq/kWh**: change in the intensity of that country's consumption mix.

**The sum over Europe** (figure above) is the total physical saving from the scenario. The attributed changes share out
exactly this sum among the countries, so both sums are equal (check). The split "Switzerland" versus "rest of Europe"
shows which part of the saving is credited to Swiss consumption and which part benefits other countries through
exports."""},
    "sc_eu_total": {"de": "Δ Emissionen Europa (Summe, physisch)", "fr": "Δ émissions Europe (somme, physique)",
                    "en": "Δ emissions Europe (sum, physical)"},
    "src_h_method": {
        "de": "Methode 1 zur CO₂-Intensitätsberechnung des CH-Verbrauchsmixes: Rückverfolgung der Stromflüsse und Pooling",
        "fr": "Méthode 1 de calcul de l'intensité CO₂ du mix de consommation suisse : traçage des flux d'électricité et "
              "mutualisation (pool)",
        "en": "Method 1 for the CO₂ intensity of the Swiss consumption mix: tracing electricity flows and pooling"},
    "src_h_marg": {
        "de": "Methode 2 zur CO₂-Intensitätsberechnung des CH-Verbrauchsmixes: Marginale Sicht nach Merit-Order",
        "fr": "Méthode 2 de calcul de l'intensité CO₂ du mix de consommation suisse : vue marginale selon l'ordre de mérite",
        "en": "Method 2 for the CO₂ intensity of the Swiss consumption mix: marginal view by merit order"},
    "fac_readonly": {
        "de": "Nur zur Information: Die Faktoren können hier nicht geändert werden.",
        "fr": "À titre d'information : les facteurs ne peuvent pas être modifiés ici.",
        "en": "For information only: the factors cannot be changed here."},
    "sc_disp_what": {
        "de": "Bestimmt, in welchen Viertelstunden des Winters das zusätzliche Wasser turbiniert wird.",
        "fr": "Détermine à quels quarts d'heure de l'hiver l'eau supplémentaire est turbinée.",
        "en": "Decides in which winter quarter-hours the extra water is turbined."},
    "sc_rep_what": {
        "de": "Bestimmt, was die Schweiz dank der Zusatzproduktion weniger bezieht oder mehr exportiert; die Nachfrage bleibt gleich.",
        "fr": "Détermine ce que la Suisse achète en moins ou exporte en plus grâce à la production supplémentaire ; la demande reste inchangée.",
        "en": "Decides what Switzerland buys less of or exports more of thanks to the extra production; demand stays the same."},
    "sc_red_what": {
        "de": "Bestimmt, welche Kraftwerke im Ausland weniger produzieren, wenn die Schweiz weniger importiert oder mehr exportiert.",
        "fr": "Détermine quelles centrales étrangères produisent moins lorsque la Suisse importe moins ou exporte plus.",
        "en": "Decides which foreign plants produce less when Switzerland imports less or exports more."},
    "sc_opt_flat": {
        "de": "Gewählt: in jeder Viertelstunde dieselbe Leistung ({twh} TWh ≈ {mw} MW), innerhalb der freien Turbinenleistung.",
        "fr": "Choisi : la même puissance à chaque quart d'heure ({twh} TWh ≈ {mw} MW), dans la limite de la puissance libre.",
        "en": "Selected: the same power every quarter-hour ({twh} TWh ≈ {mw} MW), within the free turbine capacity."},
    "sc_opt_net_imports": {
        "de": "Gewählt: mehr Produktion, wenn die Schweiz viel netto importiert; nichts bei Nettoexport.",
        "fr": "Choisi : plus de production quand la Suisse importe beaucoup en net ; rien en cas d'exportation nette.",
        "en": "Selected: more production when Switzerland imports a lot net; nothing when it is a net exporter."},
    "sc_opt_import_co2": {
        "de": "Gewählt: mehr Produktion, wenn mit den Importen viel CO₂ ankommt (Menge × Intensität des Nachbar-Pools).",
        "fr": "Choisi : plus de production quand beaucoup de CO₂ arrive avec les importations (quantité × intensité du pool voisin).",
        "en": "Selected: more production when much CO₂ arrives with imports (amount × neighbour's pool intensity)."},
    "sc_opt_price": {
        "de": "Gewählt: volle freie Leistung in den teuersten Viertelstunden (Schweizer Day-Ahead-Preis), wie ein Speicherbetreiber; am realistischsten.",
        "fr": "Choisi : toute la puissance libre aux quarts d'heure les plus chers (prix day-ahead suisse), comme un exploitant ; le plus réaliste.",
        "en": "Selected: all free capacity in the most expensive quarter-hours (Swiss day-ahead price), as an operator would; the most realistic."},
    "sc_opt_imports": {
        "de": "Gewählt: Die Importe sinken an allen Grenzen anteilig; was darüber hinausgeht, wird zusätzlich exportiert.",
        "fr": "Choisi : les importations baissent au prorata à toutes les frontières ; le surplus est exporté en plus.",
        "en": "Selected: imports fall pro rata on all borders; anything beyond that is exported in addition."},
    "sc_opt_domestic_first": {
        "de": "Gewählt: Zuerst sinkt gemeldete fossile Produktion in der Schweiz, dann die Importe (praktisch kaum ein Unterschied, da ENTSO-E kaum solche meldet).",
        "fr": "Choisi : la production fossile suisse déclarée baisse d'abord, puis les importations (peu de différence, ENTSO-E n'en déclarant presque pas).",
        "en": "Selected: reported Swiss fossil production falls first, then imports (little difference, as ENTSO-E reports hardly any)."},
    "sc_opt_merit": {
        "de": "Gewählt: Die teuerste laufende Technologie sinkt zuerst (Öl, Gas, Kohle …), wie im Strommarkt.",
        "fr": "Choisi : la technologie en service la plus chère baisse d'abord (fioul, gaz, charbon …), comme sur le marché.",
        "en": "Selected: the most expensive running technology falls first (oil, gas, coal …), as in the power market."},
    "sc_opt_average": {
        "de": "Gewählt: Alle Technologien des Nachbarn sinken im selben Verhältnis (untere Abschätzung).",
        "fr": "Choisi : toutes les technologies du voisin baissent dans la même proportion (estimation basse).",
        "en": "Selected: all of the neighbour's technologies fall in the same proportion (lower estimate)."},
    # ------------------------------------------------------------------ tabs
    "tab_intro": {"de": "Einleitung", "fr": "Introduction", "en": "Introduction"},
    "tab_method": {"de": "Erläuterungen & Annahmen", "fr": "Explications et hypothèses",
                   "en": "Explanations & assumptions"},
    "tab_refs": {"de": "Quellen", "fr": "Sources", "en": "Sources"},
    "top_strip": {"de": "Verbrauchsmix Schweiz, {period}", "fr": "Mix de consommation suisse, {period}",
                  "en": "Swiss consumption mix, {period}"},
    "top_lc": {"de": "Lebenszyklus (CO₂-eq)", "fr": "Cycle de vie (CO₂-éq.)", "en": "Life-cycle (CO₂-eq)"},
    "top_direct": {"de": "Direkt (CO₂ am Kamin)", "fr": "Directs (CO₂ à la cheminée)", "en": "Direct (stack CO₂)"},
    "top_prod": {"de": "Schweizer Produktion: {v} g/kWh", "fr": "Production suisse : {v} g/kWh",
                 "en": "Swiss production: {v} g/kWh"},
    "both_sets_note": {
        "de": "Durchgezogen: Lebenszyklus (CO₂-eq). Gestrichelt: direkt (CO₂ am Kamin).",
        "fr": "Trait plein : cycle de vie (CO₂-éq.). Tirets : directs (CO₂ à la cheminée).",
        "en": "Solid: life-cycle (CO₂-eq). Dashed: direct (stack CO₂)."},
    "winter_only_note": {
        "de": "Das Szenario betrifft nur das Winterhalbjahr (Oktober–März); alle Werte in diesem Reiter beziehen sich darauf.",
        "fr": "Le scénario ne concerne que le semestre d'hiver (octobre–mars) ; toutes les valeurs de cet onglet s'y rapportent.",
        "en": "The scenario concerns the winter half-year only (October–March); every value in this tab refers to it."},

    # ------------------------------------------------------------------ introduction
    "intro_text": {
        "de": """
Wie viel CO₂ steckt in einer Kilowattstunde, die in der Schweiz aus der Steckdose kommt? Die Schweizer Produktion
selbst ist sehr CO₂-arm (Wasser- und Kernkraft). Die Schweiz ist aber mitten im europäischen Netz: Im Winter importiert
sie viel Strom, und ein grosser Teil davon fliesst gleich weiter nach Italien. Diese App rekonstruiert für jede
Viertelstunde der letzten zehn Jahre, **woher der in der Schweiz verbrauchte Strom physikalisch stammt** und wie viel
CO₂-eq damit verbunden ist.

Dazu werden die gemessenen Grenzflüsse und die Produktion aller rund 40 Länder des europäischen Netzes
(ENTSO-E) mit einer einfachen Regel verknüpft, der **Pool-Regel** (proportionale Mischung). Unten wird sie Schritt für
Schritt an einem vereinfachten Beispiel gezeigt.""",
        "fr": """
Combien de CO₂ contient un kilowattheure tiré d'une prise en Suisse ? La production suisse elle-même est très peu
carbonée (hydraulique et nucléaire). Mais la Suisse est au cœur du réseau européen : en hiver, elle importe beaucoup,
et une grande partie repart aussitôt vers l'Italie. Cette application reconstitue, pour chaque quart d'heure des dix
dernières années, **d'où provient physiquement l'électricité consommée en Suisse** et le CO₂-éq. qui y est associé.

Pour cela, les flux transfrontaliers mesurés et la production de la quarantaine de pays du réseau européen (ENTSO-E)
sont reliés par une règle simple, la **règle du pool** (mélange proportionnel). Elle est présentée ci-dessous pas à
pas sur un exemple simplifié.""",
        "en": """
How much CO₂ is in a kilowatt-hour drawn from a socket in Switzerland? Swiss production itself is very low-carbon
(hydro and nuclear). But Switzerland sits in the middle of the European grid: in winter it imports a lot, and much of
that flows straight on to Italy. This app rebuilds, for every quarter-hour of the last ten years, **where the
electricity consumed in Switzerland physically comes from** and how much CO₂-eq comes with it.

To do this, the measured cross-border flows and the generation of the ~40 countries of the European grid (ENTSO-E)
are linked by one simple rule, the **pool rule** (proportional mixing). Below, it is shown step by step on a
simplified example."""},
    "intro_pool_h": {"de": "Die Pool-Regel Schritt für Schritt", "fr": "La règle du pool pas à pas",
                     "en": "The pool rule, step by step"},
    "intro_step": {"de": "Schritt", "fr": "Étape", "en": "Step"},
    "intro_prev": {"de": "Zurück", "fr": "Précédent", "en": "Back"},
    "intro_next": {"de": "Weiter", "fr": "Suivant", "en": "Next"},
    "intro_example_note": {
        "de": "Vereinfachtes Beispiel für eine einzelne Stunde mit runden Zahlen (GW und g CO₂-eq/kWh). Frankreich und "
              "Deutschland importieren hier nichts, damit die Rechnung übersichtlich bleibt; in der App gilt die Regel in "
              "allen Ländern gleichzeitig.",
        "fr": "Exemple simplifié pour une seule heure, en chiffres ronds (GW et g CO₂-éq./kWh). La France et l'Allemagne "
              "n'importent rien ici, pour que le calcul reste lisible ; dans l'application, la règle s'applique dans tous "
              "les pays à la fois.",
        "en": "Simplified example for a single hour with round numbers (GW and g CO₂-eq/kWh). France and Germany import "
              "nothing here to keep the arithmetic readable; in the app the rule holds in every country at once."},
    "step_titles": {
        "de": "Eigene Produktion|Flüsse über die Grenzen|Der Schweizer Pool|Export trägt den Pool|Der Pool in Italien|Ganz Europa",
        "fr": "Production propre|Flux aux frontières|Le pool suisse|L'exportation porte le pool|Le pool en Italie|Toute l'Europe",
        "en": "Own production|Flows across borders|The Swiss pool|Exports carry the pool|The pool in Italy|All of Europe"},
    "step_text_1": {
        "de": "Jedes Land produziert mit seinem eigenen Kraftwerkspark. Die Kreisgrösse zeigt die Produktion, die Farbe "
              "die CO₂-Intensität: Frankreich (Kernkraft) 40 g/kWh, Deutschland (viel Kohle und Gas) 400, Italien (viel "
              "Gas) 330, Schweiz (Wasser und Kernkraft) 30.",
        "fr": "Chaque pays produit avec son propre parc. La taille du cercle montre la production, la couleur l'intensité "
              "carbone : France (nucléaire) 40 g/kWh, Allemagne (beaucoup de charbon et de gaz) 400, Italie (beaucoup de "
              "gaz) 330, Suisse (hydraulique et nucléaire) 30.",
        "en": "Each country produces with its own power plants. Circle size shows production, colour the carbon "
              "intensity: France (nuclear) 40 g/kWh, Germany (much coal and gas) 400, Italy (much gas) 330, Switzerland "
              "(hydro and nuclear) 30."},
    "step_text_2": {
        "de": "Gemessene physikalische Flüsse: 3 GW von Frankreich und 2 GW von Deutschland in die Schweiz, 4 GW von der "
              "Schweiz nach Italien und 2 GW von Frankreich direkt nach Italien. Flüsse in beide Richtungen über dieselbe "
              "Grenze werden je Viertelstunde saldiert.",
        "fr": "Flux physiques mesurés : 3 GW de France et 2 GW d'Allemagne vers la Suisse, 4 GW de Suisse vers l'Italie et "
              "2 GW de France directement vers l'Italie. Les flux dans les deux sens sur une même frontière sont "
              "compensés par quart d'heure.",
        "en": "Measured physical flows: 3 GW from France and 2 GW from Germany into Switzerland, 4 GW from Switzerland "
              "to Italy and 2 GW from France directly to Italy. Flows in both directions across one border are netted per "
              "quarter-hour."},
    "step_text_3": {
        "de": "Alles, was in der Schweiz ins Netz kommt, mischt sich in einem **Pool**: 6 GW eigene Produktion + 3 GW aus "
              "Frankreich + 2 GW aus Deutschland = 11 GW. Elektronen lassen sich nicht markieren; die Pool-Regel nimmt "
              "deshalb an, dass jede kWh, die den Pool verlässt, dieselbe Mischung hat.\n\n"
              "Intensität des Pools = (6 × 30 + 3 × 40 + 2 × 400) / 11 = **100 g/kWh**, also gut dreimal mehr als die "
              "Schweizer Produktion allein.",
        "fr": "Tout ce qui entre dans le réseau suisse se mélange dans un **pool** : 6 GW de production propre + 3 GW de "
              "France + 2 GW d'Allemagne = 11 GW. On ne peut pas marquer les électrons ; la règle du pool suppose donc que "
              "chaque kWh qui quitte le pool a le même mélange.\n\n"
              "Intensité du pool = (6 × 30 + 3 × 40 + 2 × 400) / 11 = **100 g/kWh**, soit plus de trois fois celle de la "
              "seule production suisse.",
        "en": "Everything entering the Swiss grid mixes in a **pool**: 6 GW own production + 3 GW from France + 2 GW from "
              "Germany = 11 GW. Electrons cannot be labelled, so the pool rule assumes that every kWh leaving the pool "
              "has the same mix.\n\n"
              "Pool intensity = (6 × 30 + 3 × 40 + 2 × 400) / 11 = **100 g/kWh**, over three times that of Swiss "
              "production alone."},
    "step_text_4": {
        "de": "Aus dem Pool fliessen 4 GW nach Italien, 7 GW werden in der Schweiz verbraucht. **Beide tragen dieselbe "
              "Mischung von 100 g/kWh**: Der Export enthält anteilig Schweizer (55 %), französischen (27 %) und "
              "deutschen (18 %) Strom. Ein Teil der Importe wird also re-exportiert (hier 4/11 = 36 %), und zwar "
              "proportional, nicht «Importe zuerst» oder «Eigenproduktion zuerst».",
        "fr": "Du pool, 4 GW partent vers l'Italie et 7 GW sont consommés en Suisse. **Les deux portent le même mélange de "
              "100 g/kWh** : l'exportation contient au prorata de l'électricité suisse (55 %), française (27 %) et "
              "allemande (18 %). Une partie des importations est donc réexportée (ici 4/11 = 36 %), de manière "
              "proportionnelle, ni « importations d'abord » ni « production propre d'abord ».",
        "en": "From the pool, 4 GW flow to Italy and 7 GW are consumed in Switzerland. **Both carry the same mix of "
              "100 g/kWh**: the export contains Swiss (55 %), French (27 %) and German (18 %) power pro rata. Part of "
              "the imports is thus re-exported (here 4/11 = 36 %), proportionally, neither \"imports first\" nor \"own "
              "production first\"."},
    "step_text_5": {
        "de": "In Italien wiederholt sich dasselbe: 30 GW eigene Produktion (330 g) + 4 GW aus der Schweiz (100 g, mit "
              "der Schweizer Mischung) + 2 GW aus Frankreich (40 g) = 36 GW.\n\n"
              "Intensität = (30 × 330 + 4 × 100 + 2 × 40) / 36 = **288 g/kWh**. Der Strom aus der Schweiz bringt seine "
              "französischen und deutschen Anteile mit; so gelangt deutscher Kohlestrom rechnerisch auch nach Italien.",
        "fr": "En Italie, le même principe s'applique : 30 GW de production propre (330 g) + 4 GW de Suisse (100 g, avec le "
              "mélange suisse) + 2 GW de France (40 g) = 36 GW.\n\n"
              "Intensité = (30 × 330 + 4 × 100 + 2 × 40) / 36 = **288 g/kWh**. L'électricité venant de Suisse apporte ses "
              "parts française et allemande ; le charbon allemand arrive ainsi aussi, en compte, en Italie.",
        "en": "Italy works the same way: 30 GW own production (330 g) + 4 GW from Switzerland (100 g, with the Swiss mix) "
              "+ 2 GW from France (40 g) = 36 GW.\n\n"
              "Intensity = (30 × 330 + 4 × 100 + 2 × 40) / 36 = **288 g/kWh**. Power from Switzerland brings its French "
              "and German shares along, so German coal power also reaches Italy in the accounts."},
    "step_text_6": {
        "de": "In Wirklichkeit importieren und exportieren alle Länder gleichzeitig, auch im Kreis (z. B. Deutschland → "
              "Schweiz → Italien → Frankreich → Deutschland). Die App löst die Pool-Regel deshalb für alle rund 40 "
              "Länder **gleichzeitig als lineares Gleichungssystem**, jede Viertelstunde, mit den gemessenen Werten "
              "von ENTSO-E. Die Gleichungen stehen im Reiter «Erläuterungen & Annahmen».",
        "fr": "En réalité, tous les pays importent et exportent en même temps, aussi en boucle (p. ex. Allemagne → Suisse "
              "→ Italie → France → Allemagne). L'application résout donc la règle du pool pour la quarantaine de pays "
              "**simultanément, comme un système d'équations linéaires**, à chaque quart d'heure, avec les valeurs "
              "mesurées d'ENTSO-E. Les équations figurent dans l'onglet « Explications et hypothèses ».",
        "en": "In reality every country imports and exports at the same time, including in loops (e.g. Germany → "
              "Switzerland → Italy → France → Germany). The app therefore solves the pool rule for all ~40 countries "
              "**at once as a system of linear equations**, every quarter-hour, with the measured ENTSO-E values. The "
              "equations are in the \"Explanations & assumptions\" tab."},
    "pool_bar_title": {"de": "Zusammensetzung des Pools nach Herkunft (GW)", "fr": "Composition du pool par origine (GW)",
                       "en": "Pool composition by origin (GW)"},
    "intensity_legend": {"de": "g CO₂-eq/kWh", "fr": "g CO₂-éq./kWh", "en": "g CO₂-eq/kWh"},
    "consumed_in": {"de": "verbraucht in {c}", "fr": "consommé en {c}", "en": "consumed in {c}"},
    "exported_to": {"de": "exportiert nach {c}", "fr": "exporté vers {c}", "en": "exported to {c}"},
    "own_prod": {"de": "Eigenproduktion", "fr": "production propre", "en": "own production"},

    "intro_merit_h": {"de": "Das Merit-Order-Prinzip (für die marginale Sicht)",
                      "fr": "Le principe de l'ordre de mérite (pour la vue marginale)",
                      "en": "The merit-order principle (for the marginal view)"},
    "intro_merit_text": {
        "de": """
Die Pool-Regel verteilt die **vorhandenen** Emissionen auf die Verbraucher (attributive Sicht). Eine andere Frage ist:
*Was passiert, wenn die Schweiz eine kWh **mehr** importiert?* Dann muss irgendwo ein Kraftwerk mehr produzieren, und
das ist meist nicht ein durchschnittliches, sondern das **marginale** Kraftwerk.

Im Strommarkt werden die Kraftwerke nach ihren Grenzkosten gereiht, vom günstigsten zum teuersten (die **Merit-Order**):
zuerst Wind, Sonne und Laufwasser (fast keine Brennstoffkosten), dann Kernkraft, Braunkohle, Steinkohle, Gas, zuletzt
Öl. Die Nachfrage schneidet diese Kurve; das letzte noch benötigte Kraftwerk bestimmt den Preis und deckt jede
zusätzliche kWh. Im Beispiel unten ist das ein Gaskraftwerk.

Im Reiter **«Marginale Sicht»** wird dieses Prinzip für die Nachbarländer der Schweiz angewendet: Für jede Viertelstunde
gilt die teuerste fossile Technologie, die im Nachbarland deutlich läuft, als marginal, und Schweizer Importe aus diesem
Land erhalten ihren Emissionsfaktor. Weil die Reihenfolge von Kohle und Gas mit den Brennstoff- und CO₂-Preisen wechselt,
wird zusätzlich ein **statistischer** marginaler Faktor aus den Daten geschätzt (Regression der Emissionsänderung auf die
Produktionsänderung). Beide zusammen ergeben eine Bandbreite.""",
        "fr": """
La règle du pool répartit les émissions **existantes** entre les consommateurs (vue attributionnelle). Une autre question
est : *que se passe-t-il si la Suisse importe un kWh **de plus** ?* Il faut alors qu'une centrale produise davantage, et
ce n'est en général pas une centrale moyenne, mais la centrale **marginale**.

Sur le marché, les centrales sont classées selon leur coût marginal, de la moins chère à la plus chère (l'**ordre de
mérite**) : d'abord l'éolien, le solaire et le fil de l'eau (presque sans coût de combustible), puis le nucléaire, le
lignite, la houille, le gaz et enfin le fioul. La demande coupe cette courbe ; la dernière centrale nécessaire fixe le
prix et couvre chaque kWh supplémentaire. Dans l'exemple ci-dessous, c'est une centrale à gaz.

L'onglet **« Vue marginale »** applique ce principe aux pays voisins de la Suisse : pour chaque quart d'heure, la
technologie fossile la plus chère qui fonctionne nettement dans le pays voisin est considérée comme marginale, et les
importations suisses en provenance de ce pays reçoivent son facteur d'émission. Comme l'ordre entre charbon et gaz change
avec les prix des combustibles et du CO₂, un facteur marginal **statistique** est aussi estimé à partir des données
(régression de la variation des émissions sur la variation de la production). Ensemble, ils donnent une fourchette.""",
        "en": """
The pool rule shares the **existing** emissions among consumers (attributional view). A different question is: *what
happens if Switzerland imports one **more** kWh?* Then some power plant has to produce more, and usually that is not an
average plant but the **marginal** one.

In the power market, plants are ranked by their marginal cost, from cheapest to most expensive (the **merit order**):
first wind, solar and run-of-river (almost no fuel cost), then nuclear, lignite, hard coal, gas and finally oil. Demand
cuts this curve; the last plant still needed sets the price and covers every additional kWh. In the example below, that
is a gas plant.

The **"Marginal view"** tab applies this principle to Switzerland's neighbours: for every quarter-hour, the most
expensive fossil technology running clearly in the neighbouring country counts as marginal, and Swiss imports from that
country get its emission factor. Because the order of coal and gas changes with fuel and CO₂ prices, a **statistical**
marginal factor is also estimated from the data (regression of the change in emissions on the change in generation).
Together they give a range."""},
    "merit_x": {"de": "Kumulierte Leistung (GW)", "fr": "Puissance cumulée (GW)", "en": "Cumulative capacity (GW)"},
    "merit_y": {"de": "Grenzkosten (€/MWh, schematisch)", "fr": "Coût marginal (€/MWh, schématique)",
                "en": "Marginal cost (€/MWh, schematic)"},
    "merit_demand": {"de": "Nachfrage", "fr": "Demande", "en": "Demand"},
    "merit_price": {"de": "Preis = Grenzkosten des marginalen Kraftwerks", "fr": "Prix = coût marginal de la centrale marginale",
                    "en": "Price = marginal cost of the marginal plant"},
    "merit_caption": {
        "de": "Schematisches Beispiel eines Nachbarlands; Leistungen und Kosten sind gerundete Richtwerte, keine Daten.",
        "fr": "Exemple schématique d'un pays voisin ; puissances et coûts sont des ordres de grandeur arrondis, pas des données.",
        "en": "Schematic example of a neighbouring country; capacities and costs are rounded orders of magnitude, not data."},
    "merit_techs": {"de": "Wind, Sonne, Laufwasser|Kernkraft|Braunkohle|Steinkohle|Erdgas|Öl",
                    "fr": "Éolien, solaire, fil de l'eau|Nucléaire|Lignite|Houille|Gaz naturel|Fioul",
                    "en": "Wind, solar, run-of-river|Nuclear|Lignite|Hard coal|Natural gas|Oil"},

    # ------------------------------------------------------------------ emission-factor tables
    "fac_h_ch": {"de": "Schweiz: verwendete Faktoren", "fr": "Suisse : facteurs utilisés", "en": "Switzerland: factors used"},
    "fac_ch_caption": {
        "de": "Für jede Technologie der Wert, mit dem die Schweizer Produktion gerechnet wird, und woher er stammt. Eigene "
              "Schweizer Werte publiziert Electricity Maps nur für einzelne Technologien; die übrigen kommen aus den "
              "EU-Werten oder den Rückfallwerten. Kohle, Gas und Öl werden für die Schweiz praktisch nie verwendet, weil "
              "ENTSO-E für die Schweiz keine solche Produktion meldet; die letzte Spalte zeigt die Schweizer Produktion je "
              "Technologie im gewählten Zeitraum.",
        "fr": "Pour chaque technologie, la valeur appliquée à la production suisse et son origine. Electricity Maps ne publie "
              "des valeurs suisses que pour quelques technologies ; les autres proviennent des valeurs UE ou des valeurs de "
              "repli. Charbon, gaz et fioul ne sont pratiquement jamais utilisés pour la Suisse, car ENTSO-E n'y déclare "
              "pas de telle production ; la dernière colonne montre la production suisse par technologie sur la période choisie.",
        "en": "For each technology, the value applied to Swiss production and where it comes from. Electricity Maps "
              "publishes Swiss values only for some technologies; the rest come from the EU values or the fallback values. "
              "Coal, gas and oil are practically never used for Switzerland, because ENTSO-E reports no such Swiss "
              "production; the last column shows Swiss production per technology in the selected period."},
    "fac_h_default": {"de": "Rückfallwerte (für Länder ohne eigenen Wert)", "fr": "Valeurs de repli (pays sans valeur propre)",
                      "en": "Fallback values (for countries without their own value)"},
    "fac_default_caption": {
        "de": "Electricity Maps «defaults». Sie gelten für jedes Land und jede Technologie ohne eigenen Wert, ausser für "
              "Speicher (Pumpspeicher, Batterien): Dort wird die mittlere Verbrauchsintensität des Landes berechnet.",
        "fr": "Valeurs « defaults » d'Electricity Maps. Elles s'appliquent à chaque pays et technologie sans valeur propre, "
              "sauf pour le stockage (pompage-turbinage, batteries) : on y calcule l'intensité moyenne de consommation du pays.",
        "en": "Electricity Maps \"defaults\". They apply to every country and technology without its own value, except "
              "storage (pumped hydro, batteries): there the country's mean consumption intensity is computed."},
    "fac_h_other": {"de": "Länderspezifische Faktoren der übrigen Länder", "fr": "Facteurs propres aux autres pays",
                    "en": "Country-specific factors of the other countries"},
    "fac_origin": {"de": "Herkunft", "fr": "Origine", "en": "Origin"},
    "fac_o_ch": {"de": "Schweiz", "fr": "Suisse", "en": "Switzerland"},
    "fac_o_eu": {"de": "EU-Wert, auf CH angewendet", "fr": "valeur UE appliquée à la CH", "en": "EU value applied to CH"},
    "fac_o_default": {"de": "Rückfallwert", "fr": "valeur de repli", "en": "fallback"},
    "fac_o_storage": {"de": "berechnet, Mittel der Jahre (unten)", "fr": "calculé, moyenne des années (ci-dessous)",
                      "en": "computed, mean of the years (below)"},
    "fac_o_edit": {"de": "eigene Eingabe", "fr": "saisie propre", "en": "own entry"},
    "fac_apply_all": {"de": "Alle Änderungen übernehmen", "fr": "Appliquer toutes les modifications", "en": "Apply all changes"},

    # ------------------------------------------------------------------ scenario options
    "sc_price": {"de": "Preisgeführt (teuerste Viertelstunden)", "fr": "Selon le prix (quarts d'heure les plus chers)",
                 "en": "Price-guided (most expensive quarter-hours)"},
    "sc_options_h": {"de": "Was die Einstellungen bewirken", "fr": "Ce que font les réglages", "en": "What the settings do"},
    "sc_options_text": {
        "de": """
**Leistungsgrenze.** Das zusätzliche Wasser (z. B. aus Staumauererhöhungen) läuft durch die bestehenden Turbinen der
Speicher- und Pumpspeicherkraftwerke. In jeder Viertelstunde steht deshalb höchstens ihre **freie Leistung** zur
Verfügung: installierte Leistung gemäss Wasserkraftstatistik WASTA des BFE (Speicher- und Pumpspeicherkraftwerke,
16 475 MW × 70,6 % ≈ 11 630 MW, Stand 1.1.2026) minus das, was diese Kraftwerke in diesem Moment bereits produzieren
(ENTSO-E). Was nicht Platz hat, wird auf andere Viertelstunden verschoben. Die Grenze ist fest und kann nicht
eingestellt werden.

**Verteilung – wann wird das zusätzliche Wasser turbiniert?** Die Energie (z. B. 2 TWh) wird auf die Viertelstunden des
Winterhalbjahrs verteilt, immer innerhalb der freien Leistung.
- *Gleichmässig*: in jeder Viertelstunde dieselbe Leistung (2 TWh / 4368 h ≈ 460 MW).
- *Nach Nettoimport*: proportional zum Schweizer Nettoimport; bei Nettoexport wird nichts zusätzlich produziert.
- *Nach importiertem CO₂*: proportional zu den Emissionen, die mit den Importen ankommen (Importmenge × Intensität des
  Nachbar-Pools); das Wasser geht in die Stunden mit den «schmutzigsten» Importen.
- *Preisgeführt*: die ganze freie Leistung in den teuersten Viertelstunden (Schweizer Day-Ahead-Preis von ENTSO-E), bis die
  Energie aufgebraucht ist. So würde ein Speicherbetreiber einsetzen, der die Preise kennt; das ist die **realistischste**
  Variante. Vereinfachung: Der Preis reagiert nicht auf die zusätzliche Produktion (in Wirklichkeit würde sie die
  Spitzenpreise etwas senken und den Einsatz breiter verteilen).

**Was wird ersetzt – was produziert bzw. bezieht die Schweiz dafür weniger?** Die Schweizer Nachfrage bleibt gleich.
- *Importe (anteilig), Überschuss exportiert*: Die zusätzliche Produktion senkt die Importe an allen Grenzen im
  Verhältnis zu den Importen dieser Viertelstunde. Importiert die Schweiz in dem Moment weniger als die Zusatzproduktion,
  wird der Rest zusätzlich exportiert (anteilig zu den Exporten).
- *Zuerst Schweizer thermische Produktion, dann Importe*: Zuerst wird gemeldete fossile Produktion in der Schweiz
  gesenkt (teuerste zuerst), erst danach die Importe. Weil ENTSO-E für die Schweiz kaum fossile Produktion meldet,
  unterscheiden sich die beiden Varianten in der Praxis kaum.

**Ausgleich bei den Nachbarn – welches Kraftwerk im Ausland produziert weniger?** Wenn die Schweiz weniger importiert
oder mehr exportiert, muss das Nachbarland entsprechend weniger produzieren (seine Nachfrage bleibt gleich).
- *Merit-Order (marginales Kraftwerk)*: Zuerst sinkt die teuerste laufende Technologie (Öl, dann Gas, Steinkohle,
  Braunkohle; danach flexible Wasserkraft und Kernkraft). Das entspricht der Logik des Strommarkts und ist ebenfalls
  **preisgeführt**.
- *Durchschnittsmix (anteilig)*: Alle Technologien des Nachbarn sinken im selben Verhältnis; die Wirkung entspricht
  seiner mittleren Intensität. Das ist eine untere Abschätzung.

Danach wird das ganze europäische Netz mit der Pool-Regel neu rückverfolgt.""",
        "fr": """
**Limite de puissance.** L'eau supplémentaire (p. ex. issue de rehaussements de barrages) passe par les turbines
existantes des centrales à accumulation et de pompage-turbinage. À chaque quart d'heure, seule leur **puissance libre**
est donc disponible : puissance installée selon la statistique des aménagements hydroélectriques WASTA de l'OFEN
(centrales à accumulation et de pompage-turbinage, 16 475 MW × 70,6 % ≈ 11 630 MW, état au 1.1.2026) moins ce que ces
centrales produisent déjà à ce moment (ENTSO-E). Ce qui ne trouve pas de place est reporté sur d'autres quarts d'heure.
La limite est fixe et ne peut pas être réglée.

**Répartition – quand l'eau supplémentaire est-elle turbinée ?** L'énergie (p. ex. 2 TWh) est répartie sur les quarts
d'heure du semestre d'hiver, toujours dans la limite de la puissance libre.
- *Uniforme* : la même puissance à chaque quart d'heure (2 TWh / 4368 h ≈ 460 MW).
- *Selon l'importation nette* : proportionnellement à l'importation nette suisse ; rien de plus en cas d'exportation nette.
- *Selon le CO₂ importé* : proportionnellement aux émissions qui arrivent avec les importations (quantité importée ×
  intensité du pool voisin) ; l'eau va aux heures où les importations sont les plus « sales ».
- *Selon le prix* : toute la puissance libre aux quarts d'heure les plus chers (prix day-ahead suisse d'ENTSO-E), jusqu'à
  épuisement de l'énergie. C'est ainsi qu'un exploitant connaissant les prix turbinerait ; c'est la variante **la plus
  réaliste**. Simplification : le prix ne réagit pas à la production supplémentaire (en réalité, elle abaisserait un peu
  les prix de pointe et étalerait l'utilisation).

**Qu'est-ce qui est remplacé – que produit ou achète la Suisse en moins ?** La demande suisse reste inchangée.
- *Importations (au prorata), excédent exporté* : la production supplémentaire réduit les importations à toutes les
  frontières, au prorata des importations de ce quart d'heure. Si la Suisse importe à ce moment moins que la production
  supplémentaire, le reste est exporté en plus (au prorata des exportations).
- *D'abord la production thermique suisse, puis les importations* : la production fossile déclarée en Suisse baisse
  d'abord (la plus chère en premier), ensuite les importations. Comme ENTSO-E ne déclare presque pas de production fossile
  suisse, les deux variantes diffèrent peu en pratique.

**Compensation chez les voisins – quelle centrale étrangère produit moins ?** Si la Suisse importe moins ou exporte
plus, le pays voisin doit produire d'autant moins (sa demande reste inchangée).
- *Ordre de mérite (centrale marginale)* : la technologie en service la plus chère baisse d'abord (fioul, puis gaz,
  houille, lignite ; ensuite hydraulique flexible et nucléaire). C'est la logique du marché ; elle est donc aussi
  **guidée par le prix**.
- *Mix moyen (au prorata)* : toutes les technologies du voisin baissent dans la même proportion ; l'effet correspond à
  son intensité moyenne. C'est une estimation basse.

Ensuite, tout le réseau européen est à nouveau tracé avec la règle du pool.""",
        "en": """
**Power limit.** The extra water (e.g. from raised dams) runs through the existing turbines of the storage and
pumped-storage plants. In every quarter-hour, at most their **free capacity** is available: installed capacity from the
BFE hydropower statistics WASTA (storage and pumped-storage plants, 16,475 MW × 70.6 % ≈ 11,630 MW, status 1 Jan 2026)
minus what these plants already produce at that moment (ENTSO-E). Whatever does not fit moves to other quarter-hours.
The limit is fixed and cannot be set.

**Dispersion – when is the extra water turbined?** The energy (e.g. 2 TWh) is spread over the quarter-hours of the
winter half-year, always within the free capacity.
- *Flat*: the same power in every quarter-hour (2 TWh / 4368 h ≈ 460 MW).
- *By net imports*: in proportion to Swiss net imports; nothing extra when Switzerland is a net exporter.
- *By imported CO₂*: in proportion to the emissions arriving with imports (imported amount × neighbour's pool
  intensity); the water goes to the hours with the "dirtiest" imports.
- *Price-guided*: all free capacity in the most expensive quarter-hours (Swiss day-ahead price from ENTSO-E) until the
  energy is used up. This is how an operator who knows the prices would dispatch; it is the **most realistic** option.
  Simplification: the price does not react to the extra production (in reality it would lower the peak prices somewhat
  and spread the dispatch).

**What is replaced – what does Switzerland produce or buy less of?** Swiss demand stays the same.
- *Imports (pro rata), surplus exported*: the extra production lowers imports on all borders in proportion to that
  quarter-hour's imports. If Switzerland imports less than the extra production at that moment, the rest is exported
  in addition (pro rata to exports).
- *Swiss thermal production first, then imports*: reported Swiss fossil production falls first (most expensive first),
  then imports. Because ENTSO-E reports hardly any Swiss fossil production, the two options barely differ in practice.

**Balancing by the neighbours – which foreign plant produces less?** When Switzerland imports less or exports more, the
neighbour has to produce that much less (its demand stays the same).
- *Merit order (marginal plant)*: the most expensive running technology falls first (oil, then gas, hard coal,
  lignite; then flexible hydro and nuclear). This follows the market logic and is therefore also **price-guided**.
- *Average mix (pro rata)*: all of the neighbour's technologies fall in the same proportion; the effect equals its
  average intensity. This is a lower estimate.

Then the whole European grid is traced again with the pool rule."""},
    "sc_cap_info": {
        "de": "Leistungsgrenze: freie Leistung der Speicher- und Pumpspeicherkraftwerke, {mw} MW installiert (WASTA, "
              "BFE) minus deren aktuelle Produktion.",
        "fr": "Limite de puissance : puissance libre des centrales à accumulation et de pompage-turbinage, {mw} MW "
              "installés (WASTA, OFEN) moins leur production du moment.",
        "en": "Power limit: free capacity of the storage and pumped-storage plants, {mw} MW installed (WASTA, BFE) "
              "minus what they currently produce."},
    "sc_stage_baseline": {"de": "Basisdaten laden", "fr": "Chargement des données de base", "en": "Loading baseline"},
    "sc_stage_dispatch": {"de": "Zusatzproduktion verteilen", "fr": "Répartition de la production supplémentaire",
                          "en": "Distributing the extra production"},
    "sc_stage_year": {"de": "Rückverfolgung {y}", "fr": "Traçage {y}", "en": "Tracing {y}"},
    "sc_intro": {
        "de": """
**Was das Szenario rechnet.** Zusätzliche Produktion aus Speicherwasserkraft im Winterhalbjahr (Oktober–März, wie in
der Elektrizitätsstatistik des BFE). Voreinstellung: 2 TWh pro Winter, das Ziel des Stromgesetzes für saisonale
Speicherproduktion bis 2040. Das Wasser ist zusätzlich (z. B. aus Staumauererhöhungen); im Sommer ändert sich nichts.
Danach wird **das europäische Netz in allen Viertelstunden mit einer Änderung neu rückverfolgt**: Der sauberere Mix der
Schweizer Exporte und die geringere Produktion der Nachbarn wirken auf die Verbrauchsmixe aller Länder, inklusive
Ringflüsse zurück in die Schweiz. Die Nachfrage bleibt in jedem Land unverändert.

**Zwei Arten, das Ergebnis zu lesen.** Die *Produktionsemissionen* zeigen, wo physisch weniger CO₂ ausgestossen wird.
Die *zugeordneten Emissionen* (Verbrauchsmix) zeigen, wie sich die Bilanz jedes Landes nach der Pool-Regel verschiebt.
Europaweit sind beide Summen gleich gross.""",
        "fr": """
**Ce que calcule le scénario.** Production supplémentaire d'hydraulique à accumulation pendant le semestre d'hiver
(octobre–mars, comme dans la statistique de l'électricité de l'OFEN). Par défaut : 2 TWh par hiver, l'objectif de la loi
sur l'électricité pour la production saisonnière par accumulation d'ici 2040. L'eau est supplémentaire (p. ex. issue de
rehaussements de barrages) ; rien ne change en été. Ensuite, **le réseau européen est retracé à chaque quart d'heure
modifié** : le mix plus propre des exportations suisses et la production réduite des voisins se répercutent sur les mix
de consommation de tous les pays, y compris les flux de bouclage vers la Suisse. La demande reste inchangée dans chaque pays.

**Deux lectures du résultat.** Les *émissions de production* montrent où l'on émet physiquement moins de CO₂. Les
*émissions attribuées* (mix de consommation) montrent comment le bilan de chaque pays se déplace selon la règle du pool.
À l'échelle européenne, les deux sommes sont égales.""",
        "en": """
**What the scenario computes.** Additional storage hydropower in the winter half-year (October–March, as in the BFE
electricity statistics). Default: 2 TWh per winter, the Stromgesetz target for seasonal storage production by 2040. The
water is additional (e.g. from raised dams); nothing changes in summer. **The European network is then traced again in
every quarter-hour with a change**: the cleaner mix of Swiss exports and the neighbours' lower generation feed into
every country's consumption mix, including loop flows back into Switzerland. Demand is unchanged in every country.

**Two ways to read the result.** *Generation emissions* show where less CO₂ is physically emitted. *Attributed
emissions* (consumption mix) show how each country's account shifts under the pool rule. Across Europe both totals are
equal."""},
    "sc_balance_winter": {"de": "Energiebilanz je Winter", "fr": "Bilan énergétique par hiver", "en": "Energy balance per winter"},

    # ------------------------------------------------------------------ references (APA 6th edition)
    "refs_intro": {
        "de": "Quellen im Format der APA (6. Auflage). Daten wurden über die Programmierschnittstelle der ENTSO-E "
              "Transparency Platform abgerufen.",
        "fr": "Sources au format APA (6e édition). Les données ont été obtenues via l'interface de programmation de la "
              "plateforme de transparence ENTSO-E.",
        "en": "References in APA style (6th edition). Data were retrieved through the ENTSO-E Transparency Platform API."},
    "refs_h_data": {"de": "Daten", "fr": "Données", "en": "Data"},
    "refs_h_factors": {"de": "Emissionsfaktoren", "fr": "Facteurs d'émission", "en": "Emission factors"},
    "refs_h_method": {"de": "Methode", "fr": "Méthode", "en": "Method"},
    "refs_h_policy": {"de": "Rahmen Schweiz", "fr": "Cadre suisse", "en": "Swiss context"},
    "refs_h_software": {"de": "Software", "fr": "Logiciels", "en": "Software"},
}

# Reference entries stay in their original language (APA 6th edition, hanging indent rendered as a list).
REFS = {
    "data": [
        "ENTSO-E. (n.d.). *Actual generation per production type [16.1.B&C]* [Data set]. Retrieved from "
        "https://transparency.entsoe.eu/",
        "ENTSO-E. (n.d.). *Cross-border physical flows [12.1.G]* [Data set]. Retrieved from https://transparency.entsoe.eu/",
        "ENTSO-E. (n.d.). *Day-ahead prices [12.1.D]* [Data set]. Retrieved from https://transparency.entsoe.eu/",
        "Swissgrid. (n.d.). *Energieübersicht Schweiz* [Data set]. Retrieved from "
        "https://www.swissgrid.ch/de/home/operation/grid-data/generation.html",
    ],
    "factors": [
        "Electricity Maps. (2024). *electricitymaps-contrib: Zone configuration and emission factors* [Data set and "
        "computer software, AGPL-3.0]. Retrieved from https://github.com/electricitymaps/electricitymaps-contrib",
        "Schlömer, S., Bruckner, T., Fulton, L., Hertwich, E., McKinnon, A., Perczyk, D., … Wiser, R. (2014). Annex III: "
        "Technology-specific cost and performance parameters. In O. Edenhofer et al. (Eds.), *Climate change 2014: "
        "Mitigation of climate change. Contribution of Working Group III to the Fifth Assessment Report of the "
        "Intergovernmental Panel on Climate Change* (pp. 1329–1356). Cambridge, UK: Cambridge University Press.",
        "United Nations Economic Commission for Europe. (2021). *Life cycle assessment of electricity generation "
        "options*. Geneva, Switzerland: Author.",
    ],
    "method": [
        "Bialek, J. (1996). Tracing the flow of electricity. *IEE Proceedings – Generation, Transmission and "
        "Distribution, 143*(4), 313–320. doi:10.1049/ip-gtd:19960461",
        "Hawkes, A. D. (2010). Estimating marginal CO₂ emissions rates for national electricity systems. *Energy Policy, "
        "38*(10), 5977–5987. doi:10.1016/j.enpol.2010.05.053",
        "Rüdisüli, M., Romano, E., Eggimann, S., & Patel, M. K. (2022). Decarbonization strategies for Switzerland "
        "considering embedded greenhouse gas emissions in electricity imports. *Energy Policy, 162*, 112794. "
        "doi:10.1016/j.enpol.2022.112794",
        "Siler-Evans, K., Azevedo, I. L., & Morgan, M. G. (2012). Marginal emissions factors for the U.S. electricity "
        "system. *Environmental Science & Technology, 46*(9), 4742–4748. doi:10.1021/es300145v",
        "Tranberg, B., Corradi, O., Lajoie, B., Gibon, T., Staffell, I., & Andresen, G. B. (2019). Real-time carbon "
        "accounting method for the European electricity markets. *Energy Strategy Reviews, 26*, 100367. "
        "doi:10.1016/j.esr.2019.100367",
    ],
    "policy": [
        "Bundesamt für Energie. (2024). *Schweizerische Elektrizitätsstatistik 2023*. Bern, Switzerland: Author.",
        "Bundesamt für Energie. (2026). *Statistik der Wasserkraftanlagen der Schweiz (WASTA), Stand 1.1.2026*. Bern, "
        "Switzerland: Author. Retrieved from https://pubdb.bfe.admin.ch/de/publication/download/12601",
        "Eidgenössisches Departement für Umwelt, Verkehr, Energie und Kommunikation. (2021). *Runder Tisch Wasserkraft: "
        "Gemeinsame Erklärung*. Retrieved from https://www.admin.ch/de/newnsb/YLT3URzz3cjJS2MgInMac",
    ],
    "software": [
        "EnergieID. (n.d.). *entsoe-py: Python client for the ENTSO-E API* [Computer software]. Retrieved from "
        "https://github.com/EnergieID/entsoe-py",
        "Plotly Technologies. (2015). *Collaborative data science* [Computer software]. Montréal, Canada: Author. "
        "Retrieved from https://plot.ly",
        "Snowflake. (n.d.). *Streamlit* [Computer software]. Retrieved from https://streamlit.io",
    ],
}

# ---------------------------------------------------------------------------------------------------------------
# Redesign (navigation by method, headings per tab, calculation boxes in the introduction, reproduction tab)
EXTRA.update({
    "brand": {"de": "CO₂-tracer", "fr": "CO₂-tracer", "en": "CO₂-tracer"},
    "nav_m1": {"de": "Methode 1 · Pooling", "fr": "Méthode 1 · Pool", "en": "Method 1 · Pooling"},
    "nav_m2": {"de": "Methode 2 · Merit-Order", "fr": "Méthode 2 · Ordre de mérite", "en": "Method 2 · Merit order"},
    "nav_sc": {"de": "Szenario", "fr": "Scénario", "en": "Scenario"},
    "nav_methods": {"de": "Methode & Daten", "fr": "Méthode et données", "en": "Method & data"},
    "tab_explorer": {"de": "Viertelstunden", "fr": "Quarts d'heure", "en": "Quarter-hours"},
    "tab_origin": {"de": "Herkunft", "fr": "Origine", "en": "Origin"},
    "tab_patterns": {"de": "Tages- & Saisonmuster", "fr": "Profils jour et saison", "en": "Daily & seasonal patterns"},
    "tab_scenario": {"de": "Winterstrom", "fr": "Électricité d'hiver", "en": "Winter power"},
    "tab_repro": {"de": "Reproduktion", "fr": "Reproduction", "en": "Reproduction"},
    "head_pool": {"de": "Verbrauchsmix Schweiz, {years} · {season} · Pooling",
                  "fr": "Mix de consommation suisse, {years} · {season} · Pool",
                  "en": "Swiss consumption mix, {years} · {season} · Pooling"},
    "head_marg": {"de": "Verbrauchsmix Schweiz, {years} · {season} · Merit Order/Marginal",
                  "fr": "Mix de consommation suisse, {years} · {season} · Ordre de mérite/marginal",
                  "en": "Swiss consumption mix, {years} · {season} · Merit order/marginal"},
    "years_btn": {"de": "Jahre", "fr": "Années", "en": "Years"},
    "years_all": {"de": "Alle", "fr": "Toutes", "en": "All"},
    "years_latest": {"de": "Nur das letzte", "fr": "Seulement la dernière", "en": "Latest only"},
    "calc_h": {"de": "Rechnung", "fr": "Calcul", "en": "Calculation"},
    "step_text_3": {
        "de": "Alles, was in der Schweiz ins Netz kommt, mischt sich in einem **Pool**. Elektronen lassen sich nicht "
              "markieren; die Pool-Regel nimmt deshalb an, dass jede kWh, die den Pool verlässt, dieselbe Mischung hat. "
              "Der Pool ist gut dreimal so CO₂-intensiv wie die Schweizer Produktion allein.",
        "fr": "Tout ce qui entre dans le réseau suisse se mélange dans un **pool**. On ne peut pas marquer les électrons ; "
              "la règle du pool suppose donc que chaque kWh qui quitte le pool a le même mélange. Le pool est plus de "
              "trois fois plus intensif en CO₂ que la seule production suisse.",
        "en": "Everything entering the Swiss grid mixes in a **pool**. Electrons cannot be labelled, so the pool rule "
              "assumes that every kWh leaving the pool has the same mix. The pool is over three times as CO₂-intensive "
              "as Swiss production alone."},
    "step_text_5": {
        "de": "In Italien wiederholt sich dasselbe: eigene Produktion, Strom aus der Schweiz (mit der Schweizer Mischung) "
              "und Strom direkt aus Frankreich mischen sich im italienischen Pool. Der Strom aus der Schweiz bringt seine "
              "französischen und deutschen Anteile mit; so gelangt deutscher Kohlestrom rechnerisch auch nach Italien.",
        "fr": "En Italie, le même principe s'applique : la production propre, l'électricité venant de Suisse (avec le "
              "mélange suisse) et celle venant directement de France se mélangent dans le pool italien. L'électricité "
              "venant de Suisse apporte ses parts française et allemande ; le charbon allemand arrive ainsi aussi, en "
              "compte, en Italie.",
        "en": "Italy works the same way: own production, power from Switzerland (with the Swiss mix) and power directly "
              "from France mix in the Italian pool. Power from Switzerland brings its French and German shares along, so "
              "German coal power also reaches Italy in the accounts."},
    "step_calc_1": {
        "de": "*Intensität eines Landes* = Σ (Produktion je Technologie × Emissionsfaktor) / Σ Produktion\n\n"
              "*Emissionen* = Produktion × Intensität (1 GW × 1 g/kWh = 1 t CO₂-eq pro Stunde):  \n"
              "Schweiz 6 × 30 = **180 t/h** · Frankreich 50 × 40 = **2000 t/h** · Deutschland 60 × 400 = **24 000 t/h** · "
              "Italien 30 × 330 = **9900 t/h**",
        "fr": "*Intensité d'un pays* = Σ (production par technologie × facteur d'émission) / Σ production\n\n"
              "*Émissions* = production × intensité (1 GW × 1 g/kWh = 1 t CO₂-éq. par heure) :  \n"
              "Suisse 6 × 30 = **180 t/h** · France 50 × 40 = **2000 t/h** · Allemagne 60 × 400 = **24 000 t/h** · "
              "Italie 30 × 330 = **9900 t/h**",
        "en": "*Intensity of a country* = Σ (production per technology × emission factor) / Σ production\n\n"
              "*Emissions* = production × intensity (1 GW × 1 g/kWh = 1 t CO₂-eq per hour):  \n"
              "Switzerland 6 × 30 = **180 t/h** · France 50 × 40 = **2000 t/h** · Germany 60 × 400 = **24 000 t/h** · "
              "Italy 30 × 330 = **9900 t/h**"},
    "step_calc_2": {
        "de": "*Netto je Grenze* = Fluss A → B − Fluss B → A, z. B. 3,5 GW Frankreich → Schweiz und 0,5 GW zurück = "
              "**3 GW** netto\n\n"
              "*Importe Schweiz* = 3 + 2 = **5 GW** · *Exporte Schweiz* = **4 GW** · *Saldo* = 5 − 4 = **+1 GW**",
        "fr": "*Net par frontière* = flux A → B − flux B → A, p. ex. 3,5 GW France → Suisse et 0,5 GW en retour = "
              "**3 GW** net\n\n"
              "*Importations Suisse* = 3 + 2 = **5 GW** · *Exportations Suisse* = **4 GW** · *Solde* = 5 − 4 = **+1 GW**",
        "en": "*Net per border* = flow A → B − flow B → A, e.g. 3.5 GW France → Switzerland and 0.5 GW back = "
              "**3 GW** net\n\n"
              "*Swiss imports* = 3 + 2 = **5 GW** · *Swiss exports* = **4 GW** · *Balance* = 5 − 4 = **+1 GW**"},
    "step_calc_3": {
        "de": "*Durchsatz* $T_{CH}$ = Produktion + Importe = 6 + 3 + 2 = **11 GW**\n\n"
              "*Emissionen im Pool* = 6 × 30 + 3 × 40 + 2 × 400 = 180 + 120 + 800 = **1100 t/h**\n\n"
              "*Intensität des Pools* = 1100 / 11 = **100 g CO₂-eq/kWh**\n\n"
              "*Anteile*: Schweiz 6/11 = 55 %, Frankreich 3/11 = 27 %, Deutschland 2/11 = 18 %",
        "fr": "*Débit* $T_{CH}$ = production + importations = 6 + 3 + 2 = **11 GW**\n\n"
              "*Émissions dans le pool* = 6 × 30 + 3 × 40 + 2 × 400 = 180 + 120 + 800 = **1100 t/h**\n\n"
              "*Intensité du pool* = 1100 / 11 = **100 g CO₂-éq./kWh**\n\n"
              "*Parts* : Suisse 6/11 = 55 %, France 3/11 = 27 %, Allemagne 2/11 = 18 %",
        "en": "*Throughput* $T_{CH}$ = production + imports = 6 + 3 + 2 = **11 GW**\n\n"
              "*Emissions in the pool* = 6 × 30 + 3 × 40 + 2 × 400 = 180 + 120 + 800 = **1100 t/h**\n\n"
              "*Pool intensity* = 1100 / 11 = **100 g CO₂-eq/kWh**\n\n"
              "*Shares*: Switzerland 6/11 = 55 %, France 3/11 = 27 %, Germany 2/11 = 18 %"},
    "step_calc_4": {
        "de": "*Export nach Italien* = 4 GW × (6/11, 3/11, 2/11) = **2,2 GW** Schweiz + **1,1 GW** Frankreich + "
              "**0,7 GW** Deutschland, zu 100 g → 400 t/h\n\n"
              "*Verbrauch Schweiz* = 11 − 4 = **7 GW** zu 100 g → **700 t/h**\n\n"
              "*Re-exportierte Importe* = 4 × 5/11 = 1,8 GW von 5 GW = **36 %**",
        "fr": "*Exportation vers l'Italie* = 4 GW × (6/11, 3/11, 2/11) = **2,2 GW** Suisse + **1,1 GW** France + "
              "**0,7 GW** Allemagne, à 100 g → 400 t/h\n\n"
              "*Consommation Suisse* = 11 − 4 = **7 GW** à 100 g → **700 t/h**\n\n"
              "*Importations réexportées* = 4 × 5/11 = 1,8 GW sur 5 GW = **36 %**",
        "en": "*Export to Italy* = 4 GW × (6/11, 3/11, 2/11) = **2.2 GW** Switzerland + **1.1 GW** France + "
              "**0.7 GW** Germany, at 100 g → 400 t/h\n\n"
              "*Swiss consumption* = 11 − 4 = **7 GW** at 100 g → **700 t/h**\n\n"
              "*Re-exported imports* = 4 × 5/11 = 1.8 GW of 5 GW = **36 %**"},
    "step_calc_5": {
        "de": "*Durchsatz* $T_{IT}$ = 30 + 4 + 2 = **36 GW**\n\n"
              "*Emissionen* = 30 × 330 + 4 × 100 + 2 × 40 = 9900 + 400 + 80 = **10 380 t/h**\n\n"
              "*Intensität* = 10 380 / 36 = **288 g CO₂-eq/kWh**",
        "fr": "*Débit* $T_{IT}$ = 30 + 4 + 2 = **36 GW**\n\n"
              "*Émissions* = 30 × 330 + 4 × 100 + 2 × 40 = 9900 + 400 + 80 = **10 380 t/h**\n\n"
              "*Intensité* = 10 380 / 36 = **288 g CO₂-éq./kWh**",
        "en": "*Throughput* $T_{IT}$ = 30 + 4 + 2 = **36 GW**\n\n"
              "*Emissions* = 30 × 330 + 4 × 100 + 2 × 40 = 9900 + 400 + 80 = **10,380 t/h**\n\n"
              "*Intensity* = 10,380 / 36 = **288 g CO₂-eq/kWh**"},
    "step_calc_6": {
        "de": "*Für jedes Land n*: Durchsatz × Intensität = eigene Emissionen + Σ Importe × Intensität des Herkunftslandes, "
              "also $T_n x_n = G_n g_n + \\sum_m F_{m \\to n} x_m$\n\n"
              "*In Matrixform*: $(I - A)\\,X = G$ mit $A_{nm} = F_{m \\to n} / T_m$, für rund 40 Länder gleichzeitig\n\n"
              "*Im Beispiel* ergibt das System wieder **100 g** für die Schweiz und **288 g** für Italien; die App löst es "
              "35 040-mal pro Jahr (jede Viertelstunde).",
        "fr": "*Pour chaque pays n* : débit × intensité = émissions propres + Σ importations × intensité du pays "
              "d'origine, soit $T_n x_n = G_n g_n + \\sum_m F_{m \\to n} x_m$\n\n"
              "*Sous forme matricielle* : $(I - A)\\,X = G$ avec $A_{nm} = F_{m \\to n} / T_m$, pour la quarantaine de "
              "pays à la fois\n\n"
              "*Dans l'exemple*, le système redonne **100 g** pour la Suisse et **288 g** pour l'Italie ; l'application "
              "le résout 35 040 fois par an (chaque quart d'heure).",
        "en": "*For every country n*: throughput × intensity = own emissions + Σ imports × intensity of the country of "
              "origin, i.e. $T_n x_n = G_n g_n + \\sum_m F_{m \\to n} x_m$\n\n"
              "*In matrix form*: $(I - A)\\,X = G$ with $A_{nm} = F_{m \\to n} / T_m$, for about 40 countries at once\n\n"
              "*In the example* the system again gives **100 g** for Switzerland and **288 g** for Italy; the app solves "
              "it 35,040 times a year (every quarter-hour)."},
    "repl_text": {
        "de": "Ein Paket mit den ENTSO-E-Rohdaten eines Monats (.rds) und einem R-Skript (englisch kommentiert; dplyr, "
              "tidyr, zoo und ggplot2), das jeden Schritt von Methode 1 und der Merit-Order-Sicht (Methode 2) nachrechnet "
              "und nach jedem Schritt mit der App vergleicht. Monat im Paket: {month}.",
        "fr": "Un paquet contenant les données brutes ENTSO-E d'un mois (.rds) et un script R (commenté en anglais ; dplyr, "
              "tidyr, zoo et ggplot2) qui refait chaque étape de la méthode 1 et de la vue selon l'ordre de mérite "
              "(méthode 2) et compare le résultat à l'application après chaque étape. Mois du paquet : {month}.",
        "en": "A package with one month of raw ENTSO-E data (.rds) and an R script (English comments; dplyr, tidyr, zoo "
              "and ggplot2) that recomputes every step of method 1 and of the merit-order view (method 2) and compares "
              "the result with the app after each step. Month in the package: {month}."},
    "repro_how_h": {"de": "So geht's", "fr": "Mode d'emploi", "en": "How to"},
    "repro_how": {
        "de": "1. Zip entpacken.\n2. `reproduction.R` in RStudio (oder R ≥ 4.1) öffnen.\n"
              "3. Arbeitsverzeichnis auf den entpackten Ordner setzen.\n"
              "4. Abschnittweise ausführen (Ctrl+Enter) oder alles auf einmal: `source(\"reproduction.R\", echo = TRUE)`.",
        "fr": "1. Décompresser le zip.\n2. Ouvrir `reproduction.R` dans RStudio (ou R ≥ 4.1).\n"
              "3. Définir le répertoire de travail sur le dossier décompressé.\n"
              "4. Exécuter section par section (Ctrl+Entrée) ou tout d'un coup : `source(\"reproduction.R\", echo = TRUE)`.",
        "en": "1. Unzip the package.\n2. Open `reproduction.R` in RStudio (or R ≥ 4.1).\n"
              "3. Set the working directory to the unzipped folder.\n"
              "4. Run it section by section (Ctrl+Enter) or all at once: `source(\"reproduction.R\", echo = TRUE)`."},
    "repro_cols": {"de": "Schritt|Was gerechnet wird|Verglichen mit", "fr": "Étape|Ce qui est calculé|Comparé à",
                   "en": "Step|What is computed|Compared with"},
    "repro_steps": {
        "de": "Erzeugung auf das 15-Minuten-Raster bringen|aufbereitete Erzeugung;"
              "Grenzflüsse saldieren (ggf. mit Swissgrid)|Netto-Flüsse;"
              "Emissionsfaktoren je Land und Technologie|–;"
              "Pool-Regel für ganz Europa je Viertelstunde|jede Viertelstunde;"
              "Marginale Sicht nach Merit-Order|jede Viertelstunde;"
              "Monatswerte|Monat",
        "fr": "Ramener la production à la grille de 15 minutes|production préparée;"
              "Compenser les flux aux frontières (avec Swissgrid si disponible)|flux nets;"
              "Facteurs d'émission par pays et technologie|–;"
              "Règle du pool pour toute l'Europe à chaque quart d'heure|chaque quart d'heure;"
              "Vue marginale selon l'ordre de mérite|chaque quart d'heure;"
              "Valeurs mensuelles|mois",
        "en": "Put generation on the 15-minute grid|prepared generation;"
              "Net the border flows (with Swissgrid if available)|net flows;"
              "Emission factors per country and technology|–;"
              "Pool rule for all of Europe in every quarter-hour|every quarter-hour;"
              "Marginal view by merit order|every quarter-hour;"
              "Monthly values|month"},
})

# ---------------------------------------------------------------------------------------------------------------
# Source line and download of every chart
EXTRA.update({
    "src_line": {"de": "Quelle: {app}, Daten von {entsoe}, {swissgrid}, {factors}. Lizenz: {lic}",
                 "fr": "Source : {app}, données de {entsoe}, {swissgrid}, {factors}. Licence : {lic}",
                 "en": "Source: {app}, data from {entsoe}, {swissgrid}, {factors}. License: {lic}"},
    "src_app": {"de": "hydrosuisse CO₂-tracer", "fr": "hydrosuisse CO₂-tracer", "en": "hydrosuisse CO₂-tracer"},
    "src_factors": {"de": "Liste der Emissionsfaktoren", "fr": "liste des facteurs d'émission",
                    "en": "list of emission factors"},
    "dl_label": {"de": "Herunterladen (16:9)", "fr": "Télécharger (16:9)", "en": "Download (16:9)"},
    "dl_busy": {"de": "wird erstellt …", "fr": "en cours …", "en": "creating …"},
})
EXTRA.update({
    "dl_unavailable": {
        "de": "Grafik-Export nicht verfügbar. Bitte 'pip install kaleido' ausführen; falls Chrome fehlt, danach "
              "'plotly_get_chrome'. Auf der Webseite funktioniert der Download ohne Installation.",
        "fr": "Export des graphiques indisponible. Exécuter 'pip install kaleido' ; si Chrome manque, ensuite "
              "'plotly_get_chrome'. Sur le site web, le téléchargement fonctionne sans installation.",
        "en": "Chart export unavailable. Run 'pip install kaleido'; if Chrome is missing, then 'plotly_get_chrome'. "
              "On the web page the download works without installing anything."},
})

# ---------------------------------------------------------------------------------------------------------------
# Winter power: reserve power plants ("what if") and the double bars
EXTRA.update({
    "sc_twh0": {"de": "0 (nur Reservekraftwerke)", "fr": "0 (centrales de réserve seules)", "en": "0 (reserve plants only)"},
    "sc_res": {"de": "Reservekraftwerke 583 MW («was wäre wenn»)", "fr": "Centrales de réserve 583 MW (« et si »)",
               "en": "Reserve power plants 583 MW (“what if”)"},
    "sc_res_what": {
        "de": "Die fünf vom UVEK 2025 gewählten Reservekraftwerke (Monthey, Sisslerfeld 1 und 2, Stein, Auhafen), angenommen "
              "für alle Winter ab 2016. **Bei fehlender Markträumung:** nur wenn der Schweizer Day-Ahead-Preis das technische "
              "Maximum erreicht (ab 3000 €/MWh), wie im geltenden Recht. **Fixe Menge:** die gewählte Energie pro Winter, mit "
              "bis zu 583 MW in den teuersten Viertelstunden; sie verdrängt dort den günstigeren Strom nach «Was wird ersetzt».",
        "fr": "Les cinq centrales de réserve retenues par le DETEC en 2025 (Monthey, Sisslerfeld 1 et 2, Stein, Auhafen), "
              "supposées disponibles pour tous les hivers depuis 2016. **En l'absence d'équilibre du marché :** seulement si le "
              "prix day-ahead suisse atteint le maximum technique (dès 3000 €/MWh), comme le prévoit le droit en vigueur. "
              "**Quantité fixe :** l'énergie choisie par hiver, jusqu'à 583 MW dans les quarts d'heure les plus chers ; elle y "
              "remplace l'électricité meilleur marché selon « Ce qui est remplacé ».",
        "en": "The five reserve power plants selected by DETEC in 2025 (Monthey, Sisslerfeld 1 and 2, Stein, Auhafen), assumed "
              "for every winter since 2016. **Missing market clearing:** only when the Swiss day-ahead price reaches the "
              "technical maximum (from 3000 €/MWh), as under current law. **Fixed amount:** the chosen energy per winter, at "
              "up to 583 MW in the most expensive quarter-hours; there it displaces cheaper power as set under “What is "
              "replaced”."},
    "sc_res_off": {"de": "aus", "fr": "non", "en": "off"},
    "sc_res_clearing": {"de": "bei fehlender Markträumung", "fr": "en l'absence d'équilibre du marché",
                        "en": "on missing market clearing"},
    "sc_res_fixed": {"de": "fixe Menge", "fr": "quantité fixe", "en": "fixed amount"},
    "sc_res_amount": {"de": "Menge pro Winter", "fr": "Quantité par hiver", "en": "Amount per winter"},
    "sc_res_never": {
        "de": "2016–2026 hat der Schweizer Day-Ahead-Preis das technische Maximum nie erreicht: Die Reservekraftwerke wären "
              "nie gelaufen und ändern nichts.",
        "fr": "De 2016 à 2026, le prix day-ahead suisse n'a jamais atteint le maximum technique : les centrales de réserve "
              "n'auraient jamais fonctionné et ne changent rien.",
        "en": "From 2016 to 2026 the Swiss day-ahead price never reached the technical maximum: the reserve plants would "
              "never have run and change nothing."},
    "sc_res_only012": {
        "de": "Mit Reservekraftwerken sind die Varianten für 0, 1 und 2 TWh Wasserkraft gerechnet. Bitte eine dieser Mengen wählen.",
        "fr": "Avec centrales de réserve, les variantes sont calculées pour 0, 1 et 2 TWh d'hydraulique. Veuillez choisir "
              "l'une de ces quantités.",
        "en": "With reserve plants, the variants are computed for 0, 1 and 2 TWh of hydropower. Please choose one of these."},
    "sc_fuel": {"de": "Brennstoff der Reservekraftwerke", "fr": "Combustible des centrales de réserve",
                "en": "Fuel of the reserve plants"},
    "sc_fuel_what": {
        "de": "Ändert nur den Emissionsfaktor der Reservekraftwerke (Electricity Maps, wie alle Schweizer Faktoren): Erdgas "
              "mit dem EU-Wert für Gas (direkt {gd}, Lebenszyklus {gl} g CO₂-eq/kWh), HVO wie Biomasse (direkt {hd}, "
              "Lebenszyklus {hl}). Offene Gasturbinen haben einen tieferen Wirkungsgrad; ihr Faktor läge eher höher.",
        "fr": "Ne change que le facteur d'émission des centrales de réserve (Electricity Maps, comme tous les facteurs "
              "suisses) : gaz naturel avec la valeur UE du gaz (direct {gd}, cycle de vie {gl} g CO₂-éq./kWh), HVO comme la "
              "biomasse (direct {hd}, cycle de vie {hl}). Les turbines à gaz à cycle ouvert ont un rendement plus faible ; "
              "leur facteur serait plutôt plus élevé.",
        "en": "Changes only the emission factor of the reserve plants (Electricity Maps, like all Swiss factors): natural "
              "gas with the EU gas value (direct {gd}, life cycle {gl} g CO₂-eq/kWh), HVO like biomass (direct {hd}, life "
              "cycle {hl}). Open-cycle gas turbines are less efficient; their factor would rather be higher."},
    "sc_fuel_gas": {"de": "Erdgas (fossil)", "fr": "gaz naturel (fossile)", "en": "natural gas (fossil)"},
    "sc_fuel_hvo": {"de": "HVO (CO₂-neutral)", "fr": "HVO (neutre en CO₂)", "en": "HVO (CO₂-neutral)"},
    "sc_none": {"de": "Kein Zubau gewählt: Wasserkraft 0 TWh und keine Reservekraftwerke.",
                "fr": "Aucun ajout choisi : 0 TWh d'hydraulique et pas de centrales de réserve.",
                "en": "Nothing added: 0 TWh of hydropower and no reserve plants."},
    "sc_k_int": {"de": "CO₂-eq-Intensität Verbrauchsmix, Winter · {set}", "fr": "Intensité CO₂-éq. du mix, hiver · {set}",
                 "en": "CO₂-eq intensity of the consumption mix, winter · {set}"},
    "sc_k_em": {"de": "Emissionen Schweizer Verbrauch, pro Winter · {set}",
                "fr": "Émissions de la consommation suisse, par hiver · {set}",
                "en": "Emissions of Swiss consumption, per winter · {set}"},
    "sc_k_eu": {"de": "Wirkung in Europa, pro Winter · {set}", "fr": "Effet en Europe, par hiver · {set}",
                "en": "Effect in Europe, per winter · {set}"},
    "sc_l_hydro": {"de": "{d} gegenüber heute ({b}) mit {twh} TWh Zubau Wasserkraft, ohne Reservekraftwerke",
                   "fr": "{d} par rapport à aujourd'hui ({b}) avec {twh} TWh d'hydraulique en plus, sans centrales de réserve",
                   "en": "{d} compared with today ({b}) with {twh} TWh more hydropower, without reserve plants"},
    "sc_l_res": {"de": "{d} gegenüber heute ({b}) mit {twh} TWh Wasserkraft und {mw} MW Reservekraftwerken ({what}, {fuel}) → {v}",
                 "fr": "{d} par rapport à aujourd'hui ({b}) avec {twh} TWh d'hydraulique et {mw} MW de centrales de réserve "
                       "({what}, {fuel}) → {v}",
                 "en": "{d} compared with today ({b}) with {twh} TWh of hydropower and {mw} MW of reserve plants ({what}, "
                       "{fuel}) → {v}"},
    "sc_l_eu_hydro": {"de": "{d} mit {twh} TWh Wasserkraft, ohne Reservekraftwerke",
                      "fr": "{d} avec {twh} TWh d'hydraulique, sans centrales de réserve",
                      "en": "{d} with {twh} TWh of hydropower, without reserve plants"},
    "sc_l_eu_res": {"de": "{d} mit {twh} TWh Wasserkraft und Reservekraftwerken ({inc} durch die Reservekraftwerke)",
                    "fr": "{d} avec {twh} TWh d'hydraulique et centrales de réserve ({inc} dus aux centrales de réserve)",
                    "en": "{d} with {twh} TWh of hydropower and reserve plants ({inc} from the reserve plants)"},
    "sc_bar_hydro": {"de": "+{twh} TWh Wasserkraft", "fr": "+{twh} TWh d'hydraulique", "en": "+{twh} TWh hydropower"},
    "sc_bar_res": {"de": "dazu Reservekraftwerke ({what}, {fuel})", "fr": "plus centrales de réserve ({what}, {fuel})",
                   "en": "plus reserve plants ({what}, {fuel})"},
    "sc_bar_both": {"de": "zusammen", "fr": "ensemble", "en": "together"},
    "sc_eu_country_h": {"de": "Wirkung in Europa nach Land", "fr": "Effet en Europe par pays", "en": "Effect in Europe by country"},
    "sc_eu_country_text": {
        "de": "Änderung der Emissionen, die jedem Land über seinen Stromverbrauch zugerechnet werden (Flussverfolgung), "
              "kt CO₂-eq pro Winter; «Europa gesamt» ist gleich wie bei der Produktion. Der zweite Balken beginnt an der "
              "Spitze des ersten und zeigt, was die Reservekraftwerke dazu beitragen: nach rechts, wo sie mehr ausstossen, "
              "als sie verdrängen. Ihre exportierten Emissionen sind dem Nachbarn zugerechnet, der den Schweizer Strom in "
              "der jeweiligen Viertelstunde abnimmt.",
        "fr": "Variation des émissions attribuées à chaque pays par sa consommation d'électricité (traçage des flux), kt "
              "CO₂-éq. par hiver ; « Europe entière » est identique à la production. La deuxième barre part de l'extrémité "
              "de la première et montre la contribution des centrales de réserve : vers la droite là où elles émettent plus "
              "qu'elles ne remplacent. Leurs émissions exportées sont attribuées au voisin qui reçoit l'électricité suisse "
              "pendant le quart d'heure concerné.",
        "en": "Change in the emissions attributed to each country through its electricity consumption (flow tracing), kt "
              "CO₂-eq per winter; “Europe in total” equals the production view. The second bar starts at the tip of the "
              "first and shows what the reserve plants add: to the right where they emit more than they displace. Their "
              "exported emissions are attributed to the neighbour that takes the Swiss power in that quarter-hour."},
    "sc_winter_h": {"de": "Änderung der CO₂-eq-Intensität je Winter", "fr": "Variation de l'intensité CO₂-éq. par hiver",
                    "en": "Change in CO₂-eq intensity per winter"},
    "sc_winter_text": {"de": "Schweizer Verbrauchsmix, g CO₂-eq/kWh gegenüber heute.",
                       "fr": "Mix de consommation suisse, g CO₂-éq./kWh par rapport à aujourd'hui.",
                       "en": "Swiss consumption mix, g CO₂-eq/kWh compared with today."},
    "sc_mean": {"de": "Mittel", "fr": "Moyenne", "en": "Mean"},
    "sc_eu_all": {"de": "Europa gesamt", "fr": "Europe entière", "en": "Europe in total"},
    "sc_res_twh": {"de": "Reservekraftwerke TWh", "fr": "Centrales de réserve TWh", "en": "Reserve plants TWh"},
})
EXTRA.update({
    "sc_res_method": {
        "de": "**Reservekraftwerke («was wäre wenn»).** Die 583 MW der fünf 2025 gewählten Reservekraftwerke werden für alle "
              "Winter ab 2016 angenommen, obwohl sie frühestens ab 2030 bereitstehen. Sie laufen entweder bei fehlender "
              "Markträumung (Schweizer Day-Ahead-Preis ab 3000 €/MWh; 2016–2026 nie erreicht) oder mit einer fixen Menge pro "
              "Winter in den teuersten Viertelstunden. Im Netz wirken sie wie zusätzliche Schweizer Produktion, nach denselben "
              "Regeln wie die Wasserkraft. Ihre Emissionen werden nach der Pool-Regel jeder Viertelstunde verteilt: der Teil im "
              "Schweizer Verbrauch der Schweiz, der exportierte Teil dem Nachbarn, der ihn über die Grenze erhält (Weiterleitungen "
              "darüber hinaus sind nicht verfolgt). Nicht berücksichtigt: ihr Einfluss auf den Faktor des Pumpspeicherstroms.",
        "fr": "**Centrales de réserve (« et si »).** Les 583 MW des cinq centrales de réserve retenues en 2025 sont supposés "
              "disponibles pour tous les hivers depuis 2016, bien qu'elles ne soient prêtes qu'à partir de 2030 au plus tôt. "
              "Elles fonctionnent soit en l'absence d'équilibre du marché (prix day-ahead suisse dès 3000 €/MWh ; jamais "
              "atteint de 2016 à 2026), soit pour une quantité fixe par hiver dans les quarts d'heure les plus chers. Sur le "
              "réseau, elles agissent comme une production suisse supplémentaire, selon les mêmes règles que l'hydraulique. "
              "Leurs émissions sont réparties selon la règle du pool à chaque quart d'heure : la part consommée en Suisse à la "
              "Suisse, la part exportée au voisin qui la reçoit à la frontière (les transits au-delà ne sont pas suivis). Non "
              "pris en compte : leur effet sur le facteur de l'électricité de pompage-turbinage.",
        "en": "**Reserve power plants (“what if”).** The 583 MW of the five reserve plants selected in 2025 are assumed for "
              "every winter since 2016, although they will be ready in 2030 at the earliest. They run either on missing market "
              "clearing (Swiss day-ahead price from 3000 €/MWh; never reached 2016–2026) or for a fixed amount per winter in "
              "the most expensive quarter-hours. On the network they act like additional Swiss production, under the same "
              "rules as the hydropower. Their emissions are allocated by the pool rule in every quarter-hour: the part in Swiss "
              "consumption to Switzerland, the exported part to the neighbour receiving it at the border (onward flows are not "
              "followed). Not included: their effect on the factor of pumped-storage power."},
})

# ---------------------------------------------------------------------------------------------------------------
# Reproduction: two scripts and the values to compare
EXTRA.update({
    "repl_text": {
        "de": "Ein Paket mit den ENTSO-E-Rohdaten eines Monats (.rds) und zwei R-Skripten (englisch kommentiert; dplyr, "
              "tidyr, zoo und ggplot2). **`reproduction.R`** rechnet Methode 1 (Pooling) und die Merit-Order-Sicht "
              "(Methode 2) Schritt für Schritt nach. **`reproduction_scenario.R`** baut darauf auf und rechnet eine "
              "Variante des Winterstrom-Szenarios nach: +2 TWh Speicherwasserkraft, preisgeführt, ersetzt Importe, "
              "Ausgleich nach Merit-Order, dazu Reservekraftwerke mit fixen 0,5 TWh. Beide vergleichen nach jedem "
              "Schritt mit der App und geben am Schluss die Werte aus, die in der Tabelle unten stehen. Monat im Paket: "
              "{month}.",
        "fr": "Un paquet contenant les données brutes ENTSO-E d'un mois (.rds) et deux scripts R (commentés en anglais ; "
              "dplyr, tidyr, zoo et ggplot2). **`reproduction.R`** refait pas à pas la méthode 1 (pool) et la vue selon "
              "l'ordre de mérite (méthode 2). **`reproduction_scenario.R`** s'appuie dessus et refait une variante du "
              "scénario d'électricité d'hiver : +2 TWh d'hydraulique à accumulation, guidée par les prix, remplaçant les "
              "importations, compensation selon l'ordre de mérite, plus centrales de réserve avec 0,5 TWh fixes. Les deux "
              "comparent chaque étape à l'application et affichent à la fin les valeurs du tableau ci-dessous. Mois du "
              "paquet : {month}.",
        "en": "A package with one month of raw ENTSO-E data (.rds) and two R scripts (English comments; dplyr, tidyr, zoo "
              "and ggplot2). **`reproduction.R`** recomputes method 1 (pooling) and the merit-order view (method 2) step by "
              "step. **`reproduction_scenario.R`** builds on it and recomputes one variant of the winter-power scenario: +2 "
              "TWh of storage hydropower, price-guided, replacing imports, merit-order balancing, plus reserve plants with "
              "a fixed 0.5 TWh. Both compare every step with the app and print at the end the values in the table below. "
              "Month in the package: {month}."},
    "repro_values_h": {"de": "Werte zum Vergleich", "fr": "Valeurs à comparer", "en": "Values to compare"},
    "repro_values_text": {
        "de": "Diese Werte hat die App für den Monat {month} berechnet. Die beiden Skripte geben am Schluss dieselbe Tabelle "
              "aus («Values to compare»); stimmen die Zahlen überein, ist die Rechnung nachvollzogen. In g CO₂-eq/kWh, "
              "Mittel über den Monat, sofern nicht anders angegeben.",
        "fr": "Ces valeurs ont été calculées par l'application pour le mois {month}. Les deux scripts affichent à la fin le "
              "même tableau (« Values to compare ») ; si les chiffres concordent, le calcul est reproduit. En g CO₂-éq./kWh, "
              "moyenne du mois, sauf indication contraire.",
        "en": "The app computed these values for the month {month}. Both scripts print the same table at the end (“Values to "
              "compare”); if the numbers agree, the calculation has been reproduced. In g CO₂-eq/kWh, mean over the month, "
              "unless stated otherwise."},
    "repro_col_script": {"de": "Skript", "fr": "Script", "en": "Script"},
    "repro_col_quantity": {"de": "Grösse", "fr": "Grandeur", "en": "Quantity"},
    "repro_col_value": {"de": "Wert in der App", "fr": "Valeur dans l'application", "en": "Value in the app"},
    "repro_rows": {
        "de": "Verbrauchsmix heute, Lebenszyklus|Verbrauchsmix heute, direkt|Marginale Sicht (Merit-Order), Lebenszyklus|"
              "Marginale Sicht (Merit-Order), direkt|Zusätzliche Wasserkraft im Winter (TWh)|Reservekraftwerke im Winter (TWh)|"
              "Verbrauchsmix mit Szenario, Erdgas, Lebenszyklus|Verbrauchsmix mit Szenario, Erdgas, direkt|"
              "Verbrauchsmix mit Szenario, HVO, Lebenszyklus|Verbrauchsmix mit Szenario, HVO, direkt",
        "fr": "Mix de consommation aujourd'hui, cycle de vie|Mix de consommation aujourd'hui, direct|Vue marginale (ordre de "
              "mérite), cycle de vie|Vue marginale (ordre de mérite), direct|Hydraulique supplémentaire en hiver (TWh)|"
              "Centrales de réserve en hiver (TWh)|Mix avec scénario, gaz naturel, cycle de vie|Mix avec scénario, gaz "
              "naturel, direct|Mix avec scénario, HVO, cycle de vie|Mix avec scénario, HVO, direct",
        "en": "Swiss consumption mix today, life cycle|Swiss consumption mix today, direct|Marginal view (merit order), "
              "life cycle|Marginal view (merit order), direct|Extra hydro in the winter (TWh)|Reserve output in the winter "
              "(TWh)|Consumption mix with scenario, natural gas, life cycle|Consumption mix with scenario, natural gas, "
              "direct|Consumption mix with scenario, HVO, life cycle|Consumption mix with scenario, HVO, direct"},
    "repro2_h": {"de": "Schritte des Szenario-Skripts", "fr": "Étapes du script de scénario", "en": "Steps of the scenario script"},
    "repro2_steps": {
        "de": "Verteilung über den Winter: in welchen Viertelstunden Wasserkraft und Reservekraftwerke laufen|Leistung je Viertelstunde;"
              "Netzänderung: weniger Importe, Nachbarn produzieren weniger (teuerste zuerst)|Änderungen je Grenze;"
              "Pool-Regel mit dem geänderten Netz|jede Viertelstunde;"
              "Emissionen der Reservekraftwerke für Erdgas und HVO|–;"
              "Monatswerte und Werte zum Vergleich|Monat",
        "fr": "Répartition sur l'hiver : quarts d'heure où fonctionnent l'hydraulique et les centrales de réserve|puissance par quart d'heure;"
              "Modification du réseau : moins d'importations, les voisins produisent moins (les plus chères d'abord)|variations par frontière;"
              "Règle du pool avec le réseau modifié|chaque quart d'heure;"
              "Émissions des centrales de réserve pour le gaz naturel et le HVO|–;"
              "Valeurs mensuelles et valeurs à comparer|mois",
        "en": "Dispatch over the winter: in which quarter-hours the hydro and the reserve plants run|output per quarter-hour;"
              "Network change: fewer imports, neighbours produce less (most expensive first)|changes per border;"
              "Pool rule with the changed network|every quarter-hour;"
              "Emissions of the reserve plants for natural gas and HVO|–;"
              "Monthly values and values to compare|month"},
    "repro_how": {
        "de": "1. Zip entpacken.\n2. `reproduction.R` in RStudio (oder R ≥ 4.1) öffnen.\n"
              "3. Arbeitsverzeichnis auf den entpackten Ordner setzen.\n"
              "4. Abschnittweise ausführen (Ctrl+Enter) oder alles auf einmal: `source(\"reproduction.R\", echo = TRUE)`.\n"
              "5. Für das Szenario: `source(\"reproduction_scenario.R\", echo = TRUE)` (führt `reproduction.R` zuerst aus).\n"
              "6. Die Tabelle «Values to compare» am Schluss mit der Tabelle «Werte zum Vergleich» hier vergleichen.",
        "fr": "1. Décompresser le zip.\n2. Ouvrir `reproduction.R` dans RStudio (ou R ≥ 4.1).\n"
              "3. Définir le répertoire de travail sur le dossier décompressé.\n"
              "4. Exécuter section par section (Ctrl+Entrée) ou tout d'un coup : `source(\"reproduction.R\", echo = TRUE)`.\n"
              "5. Pour le scénario : `source(\"reproduction_scenario.R\", echo = TRUE)` (exécute d'abord `reproduction.R`).\n"
              "6. Comparer le tableau « Values to compare » de la fin avec le tableau « Valeurs à comparer » ici.",
        "en": "1. Unzip the package.\n2. Open `reproduction.R` in RStudio (or R ≥ 4.1).\n"
              "3. Set the working directory to the unzipped folder.\n"
              "4. Run it section by section (Ctrl+Enter) or all at once: `source(\"reproduction.R\", echo = TRUE)`.\n"
              "5. For the scenario: `source(\"reproduction_scenario.R\", echo = TRUE)` (runs `reproduction.R` first).\n"
              "6. Compare the table “Values to compare” at the end with the table “Values to compare” here."},
})
