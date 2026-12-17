"""Interface texts in German, French and English. German follows Swiss spelling (ss, not ß)."""
from __future__ import annotations

LANGS = {"de": "Deutsch", "fr": "Français", "en": "English"}

S: dict[str, dict[str, str]] = {
    # ------------------------------------------------------------------ sidebar
    "app_title": {"de": "CO₂-eq im Schweizer Stromkonsummix", "fr": "CO₂-éq. dans le mix de consommation électrique suisse",
                  "en": "CO₂-eq in the Swiss electricity consumption mix"},
    "language": {"de": "Sprache", "fr": "Langue", "en": "Language"},
    "data_folder": {"de": "Datenordner", "fr": "Dossier de données", "en": "Data folder"},
    "token": {"de": "ENTSO-E-Sicherheitstoken", "fr": "Jeton de sécurité ENTSO-E", "en": "ENTSO-E security token"},
    "token_help": {
        "de": "Kostenlos erhältlich auf transparency.entsoe.eu (Kontoeinstellungen → Web API Security Token).",
        "fr": "Gratuit sur transparency.entsoe.eu (paramètres du compte → Web API Security Token).",
        "en": "Free at transparency.entsoe.eu (account settings → Web API Security Token)."},
    "get_data": {"de": "Daten laden oder aktualisieren", "fr": "Télécharger ou mettre à jour les données",
                 "en": "Get or update data"},
    "years": {"de": "Jahre", "fr": "Années", "en": "Years"},
    "use_sg": {"de": "Swissgrid-Viertelstundendateien in <Daten>/swissgrid verwenden, falls vorhanden",
               "fr": "Utiliser les fichiers Swissgrid au quart d'heure dans <données>/swissgrid s'ils existent",
               "en": "Use Swissgrid 15-min files in <data>/swissgrid if present"},
    "refresh": {"de": "Laufendes Jahr neu herunterladen", "fr": "Retélécharger l'année en cours",
                "en": "Re-download the current year"},
    "btn_fetch": {"de": "1 · Herunterladen", "fr": "1 · Télécharger", "en": "1 · Fetch"},
    "btn_trace": {"de": "2 · Rückverfolgen", "fr": "2 · Tracer", "en": "2 · Trace"},
    "fetch_result": {"de": "{ok} heruntergeladen, {empty} nicht publiziert, {failed} fehlgeschlagen",
                     "fr": "{ok} téléchargés, {empty} non publiés, {failed} en échec",
                     "en": "{ok} downloaded, {empty} not published, {failed} failed"},
    "starting": {"de": "Start …", "fr": "Démarrage …", "en": "starting …"},
    "tracing_year": {"de": "Rückverfolgung {y}", "fr": "Traçage {y}", "en": "tracing {y}"},
    "cli_hint": {
        "de": "Der erste Download von zehn Jahren dauert 1–3 Stunden. Dafür ist die Kommandozeile robuster: "
              "`python -m tracer.pipeline all --years 2016-2025`.",
        "fr": "Le premier téléchargement de dix ans prend 1 à 3 heures. La ligne de commande est plus robuste pour cela : "
              "`python -m tracer.pipeline all --years 2016-2025`.",
        "en": "The first download of ten years takes 1–3 h. For that, the command line is more robust: "
              "`python -m tracer.pipeline all --years 2016-2025`."},
    "no_data_info": {
        "de": "Noch keine rückverfolgten Daten. Token in der Seitenleiste eingeben, dann **Herunterladen** und "
              "**Rückverfolgen**. Zum Ausprobieren ohne Token `python -m tracer.demo` ausführen und als Datenordner "
              "`data_demo` wählen.",
        "fr": "Aucune donnée tracée pour l'instant. Saisissez votre jeton dans la barre latérale, puis **Télécharger** "
              "et **Tracer**. Pour essayer sans jeton, lancez `python -m tracer.demo` et choisissez le dossier `data_demo`.",
        "en": "No traced data yet. Enter your ENTSO-E token in the sidebar, then **Fetch** and **Trace**. To try the app "
              "without a token, run `python -m tracer.demo` and set the data folder to `data_demo`."},
    "years_analyse": {"de": "Auszuwertende Jahre", "fr": "Années à analyser", "en": "Years to analyse"},
    "ef_label": {"de": "Emissionsfaktoren", "fr": "Facteurs d'émission", "en": "Emission factors"},
    "ef_lifecycle": {"de": "Lebenszyklus", "fr": "Cycle de vie", "en": "Life-cycle"},
    "ef_direct": {"de": "Direkt", "fr": "Directs", "en": "Direct"},
    "ef_both": {"de": "Beide", "fr": "Les deux", "en": "Both"},
    "season": {"de": "Jahreszeit", "fr": "Saison", "en": "Season"},
    "season_all": {"de": "Ganzes Jahr", "fr": "Toute l'année", "en": "All year"},
    "season_winter": {"de": "Winter (Okt.–März)", "fr": "Hiver (oct.–mars)", "en": "Winter (Oct–Mar)"},
    "season_summer": {"de": "Sommer (Apr.–Sept.)", "fr": "Été (avr.–sept.)", "en": "Summer (Apr–Sep)"},
    "loading": {"de": "Rückverfolgte Daten werden geladen …", "fr": "Chargement des données tracées …",
                "en": "Loading traced data…"},
    "applying": {"de": "Emissionsfaktoren werden angewendet …", "fr": "Application des facteurs d'émission …",
                 "en": "Applying emission factors…"},
    "no_data_sel": {"de": "Keine Daten für diese Auswahl.", "fr": "Aucune donnée pour cette sélection.",
                    "en": "No data for this selection."},
    # ------------------------------------------------------------------ header and tabs
    "title": {"de": "CO₂-eq im Schweizer Stromkonsummix", "fr": "CO₂-éq. dans le mix de consommation électrique suisse",
              "en": "CO₂-eq in the Swiss electricity consumption mix"},
    "subtitle": {
        "de": "{a} – {b} · {season} · europaweite Flussverfolgung, proportionale (gepoolte) Zuordnung der Importe · Viertelstundenauflösung",
        "fr": "{a} – {b} · {season} · traçage des flux à l'échelle européenne, attribution proportionnelle (mutualisée) des importations · résolution au quart d'heure",
        "en": "{a} – {b} · {season} · full European flow tracing, pooled (proportional) allocation of imports · 15-minute resolution"},
    "tab_overview": {"de": "Übersicht", "fr": "Aperçu", "en": "Overview"},
    "tab_explorer": {"de": "Viertelstunden-Ansicht", "fr": "Vue au quart d'heure", "en": "15-minute explorer"},
    "tab_imports": {"de": "Importe & Re-Exporte", "fr": "Importations et réexportations", "en": "Imports & re-exports"},
    "tab_origin": {"de": "Herkunft der Emissionen", "fr": "Origine des émissions", "en": "Origin of emissions"},
    "tab_patterns": {"de": "Tages- und Jahresmuster", "fr": "Profils journaliers et saisonniers",
                     "en": "Daily & seasonal patterns"},
    "tab_marginal": {"de": "Marginale Sicht", "fr": "Vue marginale", "en": "Marginal view"},
    "tab_method": {"de": "Methode & Faktoren", "fr": "Méthode et facteurs", "en": "Method & factors"},
    # ------------------------------------------------------------------ measures
    "set_direct": {"de": "Direkt (CO₂ am Kamin)", "fr": "Directs (CO₂ à la cheminée)", "en": "Direct (stack CO₂)"},
    "set_lifecycle": {"de": "Lebenszyklus (CO₂-eq)", "fr": "Cycle de vie (CO₂-éq.)", "en": "Life-cycle (CO₂-eq)"},
    "m_cons": {"de": "Verbrauch (rückverfolgt, gepoolt)", "fr": "Consommation (tracée, mutualisée)",
               "en": "Consumption (traced, pooled)"},
    "m_prod": {"de": "Schweizer Produktion", "fr": "Production suisse", "en": "Swiss production"},
    "m_marg": {"de": "Marginale Importe (Merit-Order)", "fr": "Importations marginales (ordre de mérite)",
               "en": "Marginal imports (merit order)"},
    "m_stat": {"de": "Marginale Importe (statistisch)", "fr": "Importations marginales (statistique)",
               "en": "Marginal imports (statistical)"},
    # ------------------------------------------------------------------ overview
    "kpi_cons": {"de": "Verbrauchsmix · {set}", "fr": "Mix de consommation · {set}", "en": "Consumption mix · {set}"},
    "kpi_prod": {"de": "Produktionsmix {v} g/kWh", "fr": "mix de production {v} g/kWh", "en": "production mix {v} g/kWh"},
    "kpi_imp": {"de": "Importanteil am Schweizer Verbrauch", "fr": "Part importée de la consommation suisse",
                "en": "Imports in Swiss consumption"},
    "kpi_of": {"de": "{a} TWh von {b} TWh", "fr": "{a} TWh sur {b} TWh", "en": "{a} TWh of {b} TWh"},
    "kpi_reexp": {"de": "Re-exportierte Importe (gepoolt)", "fr": "Importations réexportées (mutualisées)",
                  "en": "Imports re-exported (pooled)"},
    "kpi_of_imported": {"de": "{a} TWh von {b} TWh importiert", "fr": "{a} TWh sur {b} TWh importés",
                        "en": "{a} TWh of {b} TWh imported"},
    "monthly_int": {"de": "Monatliche CO₂-Intensität", "fr": "Intensité carbone mensuelle",
                    "en": "Monthly carbon intensity"},
    "g_per_kwh": {"de": "g pro kWh", "fr": "g par kWh", "en": "g per kWh"},
    "overview_caption": {
        "de": "Monatswerte = Gesamtemissionen ÷ Gesamtenergie. Die beiden marginalen Linien sind Schätzungen dafür, "
              "welche Kraftwerke zusätzliche Importe liefern (Register «Marginale Sicht»), keine Zuordnung des Verbrauchs.",
        "fr": "Valeurs mensuelles = émissions totales ÷ énergie totale. Les deux lignes marginales estiment quelles "
              "centrales fournissent des importations supplémentaires (onglet « Vue marginale ») ; ce n'est pas une "
              "attribution de la consommation.",
        "en": "Monthly values are total emissions ÷ total energy. The two marginal lines estimate which plants supply "
              "additional imports (see the Marginal view tab); they are not an attribution of consumption."},
    "col_year": {"de": "Jahr", "fr": "Année", "en": "Year"},
    "col_winter": {"de": "Winter", "fr": "Hiver", "en": "Winter"},
    "col_cons_twh": {"de": "Verbrauch TWh", "fr": "Consommation TWh", "en": "Consumption TWh"},
    "col_prod_twh": {"de": "Produktion TWh", "fr": "Production TWh", "en": "Production TWh"},
    "col_imp_twh": {"de": "Importe TWh", "fr": "Importations TWh", "en": "Imports TWh"},
    "col_impcons_twh": {"de": "Importe verbraucht TWh", "fr": "Importations consommées TWh", "en": "Imports consumed TWh"},
    "col_impreexp_twh": {"de": "Importe re-exportiert TWh", "fr": "Importations réexportées TWh",
                         "en": "Imports re-exported TWh"},
    "col_exp_twh": {"de": "Exporte TWh", "fr": "Exportations TWh", "en": "Exports TWh"},
    "col_cons_int": {"de": "Verbrauch g/kWh ({s})", "fr": "Consommation g/kWh ({s})", "en": "Consumption g/kWh ({s})"},
    "col_prod_int": {"de": "Produktion g/kWh ({s})", "fr": "Production g/kWh ({s})", "en": "Production g/kWh ({s})"},
    "col_em_kt": {"de": "Emissionen kt ({s})", "fr": "Émissions kt ({s})", "en": "Emissions kt ({s})"},
    "short_direct": {"de": "direkt", "fr": "directs", "en": "direct"},
    "short_lifecycle": {"de": "Lebenszyklus", "fr": "cycle de vie", "en": "life-cycle"},
    # ------------------------------------------------------------------ explorer
    "period": {"de": "Zeitraum (bis 31 Tage)", "fr": "Période (31 jours max.)", "en": "Period (up to 31 days)"},
    "split_by": {"de": "Verbrauch aufteilen nach", "fr": "Répartir la consommation par", "en": "Split consumption by"},
    "by_origin": {"de": "Herkunft", "fr": "Origine", "en": "Origin"},
    "by_tech": {"de": "Technologie", "fr": "Technologie", "en": "Technology"},
    "factors_for_int": {"de": "Faktoren für die Intensität", "fr": "Facteurs pour l'intensité",
                        "en": "Factors for intensity"},
    "no_data_period": {"de": "Keine Daten in diesem Zeitraum.", "fr": "Aucune donnée sur cette période.",
                       "en": "No data in this period."},
    "mw_consumed": {"de": "MW Verbrauch in der Schweiz", "fr": "MW consommés en Suisse", "en": "MW consumed in Switzerland"},
    "imports": {"de": "Importe", "fr": "Importations", "en": "Imports"},
    "exports_neg": {"de": "Exporte (negativ)", "fr": "Exportations (négatives)", "en": "Exports (negative)"},
    "reexp_pooled": {"de": "Re-exportierte Importe (gepoolt)", "fr": "Importations réexportées (mutualisées)",
                     "en": "Imports re-exported (pooled)"},
    "table_download": {"de": "Tabelle und Download", "fr": "Tableau et téléchargement", "en": "Table and download"},
    "download_period": {"de": "Diesen Zeitraum herunterladen (CSV)", "fr": "Télécharger cette période (CSV)",
                        "en": "Download this period (CSV)"},
    # ------------------------------------------------------------------ imports
    "imports_intro": {
        "de": "Nach der **Pooling-Regel** mischen sich Importe und Schweizer Produktion in jeder Viertelstunde in einem "
              "Pool; Exporte verlassen die Schweiz mit dem Durchschnittsmix dieses Pools. Der in der Schweiz verbrauchte "
              "Anteil jedes Imports ist Verbrauch ÷ (Produktion + Importe) in dieser Viertelstunde.",
        "fr": "Selon la **règle de mutualisation**, les importations et la production suisse se mélangent dans un pool à "
              "chaque quart d'heure ; les exportations quittent la Suisse avec le mix moyen de ce pool. La part de chaque "
              "importation consommée en Suisse vaut consommation ÷ (production + importations) pendant ce quart d'heure.",
        "en": "Under the **pooled rule**, imports and Swiss production mix in one pool in each 15-minute interval; exports "
              "leave with the pool's average mix. The share of each import consumed in Switzerland equals Swiss "
              "consumption ÷ (production + imports) in that interval."},
    "consumed": {"de": "verbraucht", "fr": "consommé", "en": "consumed"},
    "all_borders_reexp": {"de": "Alle Grenzen · re-exportiert", "fr": "Toutes frontières · réexporté",
                          "en": "All borders · re-exported"},
    "twh_month": {"de": "TWh pro Monat", "fr": "TWh par mois", "en": "TWh per month"},
    "share_cons_imports": {"de": "Anteil der Importe am Verbrauch", "fr": "Part des importations dans la consommation",
                           "en": "Share of consumption from imports"},
    "share_imp_reexp": {"de": "Anteil re-exportierter Importe", "fr": "Part des importations réexportées",
                        "en": "Share of imports re-exported"},
    "ref_swissgrid": {"de": "Referenz: Transit nach Swissgrid-Konvention", "fr": "Référence : transit selon Swissgrid",
                      "en": "Reference: Swissgrid transit convention"},
    "share": {"de": "Anteil", "fr": "Part", "en": "share"},
    "imports_caption": {
        "de": "Swissgrid behandelt Importe als zuerst durchgeleitet (min(Import, Export) je Viertelstunde). Das ist nur "
              "zum Vergleich gezeigt; alle CO₂-Ergebnisse folgen der Pooling-Regel.",
        "fr": "Swissgrid considère que les importations transitent en premier (min(import, export) par quart d'heure). "
              "Cette ligne n'est montrée qu'à titre de comparaison ; tous les résultats CO₂ suivent la règle de mutualisation.",
        "en": "Swissgrid's transit treats imports as passing straight through first (min(import, export) per 15 min). "
              "It is shown only for comparison; all CO₂ results use the pooled rule."},
    "col_border": {"de": "Grenze", "fr": "Frontière", "en": "Border"},
    "col_cons_ch_twh": {"de": "In der Schweiz verbraucht TWh", "fr": "Consommé en Suisse TWh",
                        "en": "Consumed in CH TWh"},
    "col_reexp_twh": {"de": "Re-exportiert TWh", "fr": "Réexporté TWh", "en": "Re-exported TWh"},
    # ------------------------------------------------------------------ origin
    "factors": {"de": "Faktoren", "fr": "Facteurs", "en": "Factors"},
    "origin_intro": {
        "de": "Woher die Emissionen des **in der Schweiz verbrauchten** Stroms physisch stammen, nach Rückverfolgung "
              "durch das gesamte europäische Netz (z. B. polnischer Kohlestrom, der über Deutschland ankommt).",
        "fr": "D'où proviennent physiquement les émissions de l'électricité **consommée en Suisse**, après traçage à "
              "travers tout le réseau européen (p. ex. du courant de charbon polonais arrivant via l'Allemagne).",
        "en": "Where the emissions of electricity **consumed in Switzerland** physically originate, after tracing "
              "through the whole European grid (e.g. Polish coal reaching Switzerland via Germany)."},
    "kt_year": {"de": "kt pro Jahr · {s}", "fr": "kt par an · {s}", "en": "kt per year · {s}"},
    "origin_caption": {
        "de": "Die Schweiz und ihre vier Nachbarn behalten überall dieselbe Farbe; andere Länder sind grau und in "
              "Legende und Tabellen benannt.",
        "fr": "La Suisse et ses quatre voisins gardent partout la même couleur ; les autres pays sont en gris et "
              "nommés dans la légende et les tableaux.",
        "en": "Switzerland and its four neighbours keep their colours throughout the app; other countries are greys, "
              "named in the legend and tables."},
    "origin_by_tech": {"de": "Emissionen nach Herkunft und Technologie (kt, gesamte Auswahl)",
                       "fr": "Émissions par origine et technologie (kt, sélection entière)",
                       "en": "Emissions by origin and technology (kt, whole selection)"},
    "origin_energy": {"de": "Energie und Intensität nach Herkunft", "fr": "Énergie et intensité par origine",
                      "en": "Energy and intensity by origin"},
    "col_origin": {"de": "Herkunft", "fr": "Origine", "en": "Origin"},
    "other": {"de": "Übrige", "fr": "Autres", "en": "Other"},
    # ------------------------------------------------------------------ patterns
    "hour_local": {"de": "Tagesstunde (Schweizer Ortszeit)", "fr": "Heure (heure locale suisse)",
                   "en": "Hour of day (Swiss local time)"},
    "pct_intervals": {"de": "% der Viertelstunden", "fr": "% des quarts d'heure", "en": "% of 15-minute intervals"},
    "sorted_int": {"de": "g/kWh (sortiert, Verbrauchsmix)", "fr": "g/kWh (trié, mix de consommation)",
                   "en": "g/kWh (sorted, consumption mix)"},
    "months": {"de": "Jan,Feb,Mär,Apr,Mai,Jun,Jul,Aug,Sep,Okt,Nov,Dez",
               "fr": "janv,févr,mars,avr,mai,juin,juil,août,sept,oct,nov,déc",
               "en": "Jan,Feb,Mar,Apr,May,Jun,Jul,Aug,Sep,Oct,Nov,Dec"},
    # ------------------------------------------------------------------ marginal
    "marginal_intro": {
        "de": """
**Was diese Sicht zeigt.** Die gepoolte Rückverfolgung ist *attributiv*: Jede verbrauchte kWh trägt den
Durchschnittsmix ihrer Herkunft. Die marginale Sicht fragt etwas anderes: *Wenn die Schweiz eine kWh mehr
importiert, welches Kraftwerk im Ausland produziert sie?* Das ist für Entscheide wichtig, die zusätzliche Nachfrage
schaffen oder verschieben (Wärmepumpen, Elektroautos, Winterimporte), kaum aber für einen jährlichen Fussabdruck.
Zwei Schätzmethoden werden verglichen:

**1 · Merit-Order-Näherung.** Für jedes Nachbarland und jede Viertelstunde gilt die teuerste fossile Technologie als
marginal, die deutlich läuft (Merit-Order: Braunkohle < Steinkohle < Erdgas < übrige fossile < Öl). Läuft keine,
gilt flexible Wasserkraft, danach Kernkraft.

**2 · Statistische marginale Emissionsfaktoren.** Für jedes Nachbarland wird die stündliche Veränderung der
Emissionen auf die stündliche Veränderung der regelbaren Produktion regressiert (ΔCO₂ = MEF × ΔProduktion), getrennt
nach Jahr, Winter/Sommer und Lastniveau (tief/mittel/hoch). Wind, Sonne und Laufwasser sind ausgeschlossen, weil sie
dem Wetter folgen, nicht der Nachfrage. So zeigt sich aus den Daten selbst, welche Kraftwerke tatsächlich hoch- und
herunterfahren, auch wenn sich die Brennstoffpreise und damit die Merit-Order ändern.

Bei beiden Methoden erhalten Schweizer Importe aus einem Nachbarland dessen marginalen Faktor; die Schweizer
Produktion behält ihren Durchschnittsfaktor. Beide betrachten nur das Nachbarland selbst und ignorieren
Engpässe auf den Grenzleitungen. Sie sind als Bandbreite zu lesen, nicht als Messung.""",
        "fr": """
**Ce que montre cette vue.** Le traçage mutualisé est *attributionnel* : chaque kWh consommé porte le mix moyen de
sa provenance. La vue marginale pose une autre question : *si la Suisse importe un kWh de plus, quelle centrale le
produit à l'étranger ?* C'est pertinent pour les décisions qui ajoutent ou déplacent de la demande (pompes à chaleur,
voitures électriques, importations hivernales), beaucoup moins pour une empreinte annuelle. Deux méthodes
d'estimation sont comparées :

**1 · Approximation par l'ordre de mérite.** Pour chaque pays voisin et chaque quart d'heure, la technologie
marginale est la technologie fossile la plus chère qui fonctionne nettement (ordre de mérite : lignite < houille <
gaz naturel < autres fossiles < fioul). Si aucune ne fonctionne, on retient l'hydraulique flexible, puis le nucléaire.

**2 · Facteurs d'émission marginaux statistiques.** Pour chaque pays voisin, la variation horaire des émissions est
régressée sur la variation horaire de la production pilotable (ΔCO₂ = FEM × Δproduction), séparément par année,
hiver/été et niveau de charge (bas/moyen/haut). L'éolien, le solaire et l'hydraulique au fil de l'eau sont exclus,
car ils suivent la météo et non la demande. Les données montrent ainsi elles-mêmes quelles centrales montent et
descendent réellement, même quand les prix des combustibles, et donc l'ordre de mérite, changent.

Dans les deux méthodes, les importations suisses depuis un voisin reçoivent son facteur marginal ; la production
suisse garde son facteur moyen. Les deux ne considèrent que le pays voisin lui-même et ignorent les congestions aux
frontières. Il faut les lire comme une fourchette, pas comme une mesure.""",
        "en": """
**What this view adds.** The pooled tracing is *attributional*: every kWh consumed carries the average mix of where
it came from. The marginal view asks a different question: *if Switzerland imports one kWh more, which plant abroad
produces it?* This matters for decisions that add or shift demand (heat pumps, electric vehicles, winter imports),
and much less for an annual footprint. Two estimates are compared:

**1 · Merit-order proxy.** For each neighbour and 15-minute interval, the marginal technology is the most expensive
fossil technology that is clearly running (merit order: lignite < hard coal < gas < other fossil < oil). If none is,
flexible hydro, then nuclear.

**2 · Statistical marginal emission factors.** For each neighbour, the hourly change in emissions is regressed on the
hourly change in dispatchable generation (ΔCO₂ = MEF × Δgeneration), separately by year, winter/summer and load level
(low/mid/high). Wind, solar and run-of-river are excluded because they follow the weather, not demand. The data
itself then shows which plants actually ramp, even when fuel prices, and with them the merit order, change.

With both methods, Swiss imports from a neighbour get its marginal factor; Swiss production keeps its average factor.
Both look only at the neighbour itself and ignore interconnector congestion. Read them as a range, not a measurement."""},
    "marg_axis": {"de": "g/kWh des Schweizer Pools · {s}", "fr": "g/kWh du pool suisse · {s}",
                  "en": "g/kWh of the Swiss pool · {s}"},
    "marg_caption": {
        "de": "Der Abstand zwischen der gepoolten Linie und den marginalen Linien zeigt den Effekt der Annahme, dass "
              "Importe vom marginalen statt vom durchschnittlichen Kraftwerk stammen. Ohne klare marginale Technologie "
              "wird der gepoolte Mix des Nachbarlands verwendet.",
        "fr": "L'écart entre la ligne mutualisée et les lignes marginales montre l'effet de l'hypothèse selon laquelle "
              "les importations proviennent de la centrale marginale plutôt que de la centrale moyenne. Sans technologie "
              "marginale claire, le mix mutualisé du voisin est utilisé.",
        "en": "The gap between the pooled line and the marginal lines shows the effect of assuming that imports come "
              "from the marginal plant instead of the average one. Where no marginal technology is clear, the "
              "neighbour's pooled mix is used."},
    "mef_table": {"de": "Statistische marginale Emissionsfaktoren der Nachbarländer (g/kWh)",
                  "fr": "Facteurs d'émission marginaux statistiques des pays voisins (g/kWh)",
                  "en": "Statistical marginal emission factors of the neighbours (g/kWh)"},
    "mef_table_caption": {
        "de": "Steigung der Regression je Jahr, Jahreszeit und Lastniveau. R² zeigt, wie gut die Produktionsänderung die "
              "Emissionsänderung erklärt; tiefe Werte bedeuten, dass mehrere Technologien gleichzeitig reagieren.",
        "fr": "Pente de la régression par année, saison et niveau de charge. Le R² indique dans quelle mesure la "
              "variation de production explique celle des émissions ; des valeurs basses signifient que plusieurs "
              "technologies réagissent en même temps.",
        "en": "Regression slope per year, season and load level. R² shows how well the change in generation explains "
              "the change in emissions; low values mean several technologies respond at once."},
    "level": {"de": "Lastniveau", "fr": "Niveau de charge", "en": "Load level"},
    "low": {"de": "tief", "fr": "bas", "en": "low"},
    "mid": {"de": "mittel", "fr": "moyen", "en": "mid"},
    "high": {"de": "hoch", "fr": "haut", "en": "high"},
    "winter": {"de": "Winter", "fr": "hiver", "en": "winter"},
    "summer": {"de": "Sommer", "fr": "été", "en": "summer"},
    "neighbour": {"de": "Nachbarland", "fr": "Pays voisin", "en": "Neighbour"},
    "merit_share": {"de": "Marginale Technologie (Merit-Order) je Nachbarland, gewichtet mit den Importen in die Schweiz",
                    "fr": "Technologie marginale (ordre de mérite) par voisin, pondérée par les importations en Suisse",
                    "en": "Marginal technology (merit order) of each neighbour, weighted by imports into Switzerland"},
    "avg_mix_fallback": {"de": "Durchschnittsmix (keine klare marginale Technologie)",
                         "fr": "Mix moyen (pas de technologie marginale claire)",
                         "en": "Average mix (no clear marginal technology)"},
    # ------------------------------------------------------------------ navigation, links, sources tab
    "tab_factors": {"de": "Emissionsfaktoren", "fr": "Facteurs d'émission", "en": "Emission factors"},
    "tab_sources": {"de": "Erläuterungen, Quellen & Annahmen", "fr": "Explications, sources et hypothèses",
                    "en": "Explanations, sources & assumptions"},
    "ef_source_link": {"de": "Quelle und Geltungsbereich", "fr": "Source et périmètre", "en": "Source and scope"},
    "ef_help": {
        "de": "Direkt: nur CO₂ aus dem Kamin der Kraftwerke. Lebenszyklus: CO₂-eq über die ganze Kette (Brennstoffe, "
              "Methanverluste, Bau und Rückbau). Quelle: Electricity Maps, länderspezifisch wo vorhanden.",
        "fr": "Directs : seulement le CO₂ sortant de la cheminée des centrales. Cycle de vie : CO₂-éq. sur toute la chaîne "
              "(combustibles, fuites de méthane, construction et démantèlement). Source : Electricity Maps, par pays si disponible.",
        "en": "Direct: only the CO₂ leaving power-plant stacks. Life-cycle: CO₂-eq over the whole chain (fuels, methane "
              "leaks, construction and dismantling). Source: Electricity Maps, country-specific where available."},
    "more_in_sources": {"de": "Erläuterungen und Annahmen", "fr": "Explications et hypothèses",
                        "en": "Explanations and assumptions"},
    "marg_short": {
        "de": "Wie viel CO₂ verursacht eine zusätzlich importierte kWh? Zwei Schätzungen: Merit-Order und statistisch "
              "(Regression). Sie zeigen eine Bandbreite, keine Messung.",
        "fr": "Combien de CO₂ cause un kWh importé en plus ? Deux estimations : ordre de mérite et statistique "
              "(régression). Elles donnent une fourchette, pas une mesure.",
        "en": "How much CO₂ does one more imported kWh cause? Two estimates: merit order and statistical (regression). "
              "They give a range, not a measurement."},
    "sc_short": {
        "de": "Zusätzliche Winterproduktion aus Speicherwasserkraft (Standard 2 TWh, Oktober–März) und ihre Wirkung auf den "
              "Schweizer und den europäischen Verbrauchsmix, mit neuer Rückverfolgung des ganzen Netzes.",
        "fr": "Production hivernale supplémentaire d'hydraulique à accumulation (par défaut 2 TWh, octobre–mars) et son "
              "effet sur les mix de consommation suisse et européens, avec un nouveau traçage de tout le réseau.",
        "en": "Additional winter storage hydropower (default 2 TWh, October–March) and its effect on the Swiss and European "
              "consumption mixes, with the whole network traced again."},
    "factors_short": {
        "de": "Werte in g pro kWh, Mittelwerte über alle publizierten Jahre und Teilzonen von Electricity Maps; "
              "länderspezifisch, wo vorhanden. Herleitung und Geltungsbereich:",
        "fr": "Valeurs en g par kWh, moyennes sur toutes les années et sous-zones publiées par Electricity Maps ; par pays "
              "si disponible. Origine et périmètre :",
        "en": "Values in g per kWh, means over all years and sub-zones published by Electricity Maps; country-specific where "
              "available. Derivation and scope:"},
    "src_h_ef": {"de": "Emissionsfaktoren: Quelle und Geltungsbereich", "fr": "Facteurs d'émission : source et périmètre",
                 "en": "Emission factors: source and scope"},
    "src_h_method": {"de": "Methode: Rückverfolgung der Stromflüsse", "fr": "Méthode : traçage des flux d'électricité",
                     "en": "Method: tracing electricity flows"},
    "src_h_marg": {"de": "Marginale Sicht", "fr": "Vue marginale", "en": "Marginal view"},
    "src_h_sc": {"de": "Szenario Winterstrom", "fr": "Scénario électricité d'hiver", "en": "Winter power scenario"},
    "src_h_assumptions": {"de": "Annahmen und Einschränkungen", "fr": "Hypothèses et limites", "en": "Assumptions and limitations"},
    "src_h_sources": {"de": "Quellen", "fr": "Sources", "en": "Sources"},
    "method_math": {
        "de": r"""
**Gleichungen (je Viertelstunde).** Für jedes Land $n$ und jede Technologie $c$, mit Produktion $G_{n,c}$ und
saldiertem physikalischem Fluss $F_{m\to n}$ von Land $m$ nach $n$:

- Pool (alles, was zufliesst): $T_n = \sum_c G_{n,c} + \sum_m F_{m\to n}$
- Inhalt des Pools: $X_{n,c} = G_{n,c} + \sum_m \frac{F_{m\to n}}{T_m}\,X_{m,c}$, in Matrixform $(I - A)\,X = G$ mit $A_{n,m} = F_{m\to n}/T_m$
- Verbrauch: $D_n = T_n - \sum_k F_{n\to k}$; Verbrauchsmix $= X_n / T_n$, angewendet auf $D_n$

Das Gleichungssystem wird für alle rund 40 Länder exakt gelöst; damit sind alle Weiter- und Rückexporte über
Drittländer enthalten (die Reihe $G + AG + A^2G + \dots$ konvergiert, weil jedes Land einen Teil selbst verbraucht).
Flüsse werden je Grenze und Viertelstunde saldiert. Die Regel wird in jedem Land und jeder Viertelstunde geprüft.""",
        "fr": r"""
**Équations (par quart d'heure).** Pour chaque pays $n$ et chaque technologie $c$, avec la production $G_{n,c}$ et le
flux physique net $F_{m\to n}$ du pays $m$ vers $n$ :

- Pool (tout ce qui entre) : $T_n = \sum_c G_{n,c} + \sum_m F_{m\to n}$
- Contenu du pool : $X_{n,c} = G_{n,c} + \sum_m \frac{F_{m\to n}}{T_m}\,X_{m,c}$, sous forme matricielle $(I - A)\,X = G$ avec $A_{n,m} = F_{m\to n}/T_m$
- Consommation : $D_n = T_n - \sum_k F_{n\to k}$ ; mix de consommation $= X_n / T_n$, appliqué à $D_n$

Le système est résolu exactement pour les quelque 40 pays ; toutes les réexportations et tous les retours via des
pays tiers sont donc inclus (la série $G + AG + A^2G + \dots$ converge, car chaque pays consomme une partie lui-même).
Les flux sont nets par frontière et par quart d'heure. La règle est vérifiée dans chaque pays et à chaque quart d'heure.""",
        "en": r"""
**Equations (per quarter-hour).** For every country $n$ and technology $c$, with generation $G_{n,c}$ and net physical
flow $F_{m\to n}$ from country $m$ to $n$:

- Pool (everything flowing in): $T_n = \sum_c G_{n,c} + \sum_m F_{m\to n}$
- Pool content: $X_{n,c} = G_{n,c} + \sum_m \frac{F_{m\to n}}{T_m}\,X_{m,c}$, in matrix form $(I - A)\,X = G$ with $A_{n,m} = F_{m\to n}/T_m$
- Consumption: $D_n = T_n - \sum_k F_{n\to k}$; consumption mix $= X_n / T_n$, applied to $D_n$

The system is solved exactly for all ~40 countries, so every re-export and return loop via third countries is
included (the series $G + AG + A^2G + \dots$ converges because every country consumes part itself). Flows are netted
per border and quarter-hour. The rule is checked in every country and quarter-hour."""},
    "sources_list": {
        "de": """
- **ENTSO-E Transparency Platform**: tatsächliche Produktion je Technologie [16.1.B&C], physikalische Grenzflüsse
  [12.1.G]. [transparency.entsoe.eu](https://transparency.entsoe.eu), abgerufen mit
  [entsoe-py](https://github.com/EnergieID/entsoe-py).
- **Swissgrid**, Energieübersicht Schweiz (Viertelstundenwerte, optional).
  [swissgrid.ch](https://www.swissgrid.ch/de/home/operation/grid-data/generation.html)
- **Electricity Maps**, Emissionsfaktoren (Open-Source-Datensatz, AGPL-3.0) und Methodenbericht «Emission factors
  methodology» (2024). [github.com/electricitymaps/electricitymaps-contrib](https://github.com/electricitymaps/electricitymaps-contrib)
- Von Electricity Maps verwendet: **IPCC** (2014), AR5 WG III, Annex III; **UNECE** (2022), *Life Cycle Assessment of
  Electricity Generation Options*; verifizierte Emissionen des **EU-Emissionshandels**.
- **BFE**, Schweizerische Elektrizitätsstatistik (Winterhalbjahr Oktober–März).
- **UVEK/BFE**, Runder Tisch Wasserkraft, Ziel von 2 TWh saisonaler Speicherproduktion bis 2040.
  [admin.ch](https://www.admin.ch/de/newnsb/YLT3URzz3cjJS2MgInMac)
- Methode: J. Bialek (1996), *Tracing the flow of electricity*, IEE Proceedings; B. Tranberg et al. (2019),
  *Real-time carbon accounting method for the European electricity markets*, Energy Strategy Reviews.
- Marginale Faktoren: A. Hawkes (2010), *Estimating marginal CO₂ emissions rates for national electricity systems*,
  Energy Policy; K. Siler-Evans et al. (2012), *Marginal emissions factors for the U.S. electricity system*,
  Environmental Science & Technology.""",
        "fr": """
- **Plateforme de transparence ENTSO-E** : production effective par technologie [16.1.B&C], flux physiques
  transfrontaliers [12.1.G]. [transparency.entsoe.eu](https://transparency.entsoe.eu), récupérés avec
  [entsoe-py](https://github.com/EnergieID/entsoe-py).
- **Swissgrid**, aperçu énergétique de la Suisse (valeurs au quart d'heure, optionnel).
  [swissgrid.ch](https://www.swissgrid.ch/fr/home/operation/grid-data/generation.html)
- **Electricity Maps**, facteurs d'émission (jeu de données open source, AGPL-3.0) et rapport de méthode « Emission
  factors methodology » (2024). [github.com/electricitymaps/electricitymaps-contrib](https://github.com/electricitymaps/electricitymaps-contrib)
- Utilisés par Electricity Maps : **GIEC** (2014), AR5 GT III, annexe III ; **CEE-ONU** (2022), *Life Cycle Assessment
  of Electricity Generation Options* ; émissions vérifiées du **système d'échange de quotas de l'UE**.
- **OFEN**, Statistique suisse de l'électricité (semestre d'hiver octobre–mars).
- **DETEC/OFEN**, Table ronde sur l'énergie hydraulique, objectif de 2 TWh de production saisonnière par accumulation
  d'ici 2040. [admin.ch](https://www.admin.ch/de/newnsb/YLT3URzz3cjJS2MgInMac)
- Méthode : J. Bialek (1996), *Tracing the flow of electricity*, IEE Proceedings ; B. Tranberg et al. (2019),
  *Real-time carbon accounting method for the European electricity markets*, Energy Strategy Reviews.
- Facteurs marginaux : A. Hawkes (2010), *Estimating marginal CO₂ emissions rates for national electricity systems*,
  Energy Policy ; K. Siler-Evans et al. (2012), *Marginal emissions factors for the U.S. electricity system*,
  Environmental Science & Technology.""",
        "en": """
- **ENTSO-E Transparency Platform**: actual generation per production type [16.1.B&C], cross-border physical flows
  [12.1.G]. [transparency.entsoe.eu](https://transparency.entsoe.eu), retrieved with
  [entsoe-py](https://github.com/EnergieID/entsoe-py).
- **Swissgrid**, Energy Statistic Switzerland (15-minute values, optional).
  [swissgrid.ch](https://www.swissgrid.ch/en/home/operation/grid-data/generation.html)
- **Electricity Maps**, emission factors (open-source dataset, AGPL-3.0) and methodology report "Emission factors
  methodology" (2024). [github.com/electricitymaps/electricitymaps-contrib](https://github.com/electricitymaps/electricitymaps-contrib)
- Used by Electricity Maps: **IPCC** (2014), AR5 WG III, Annex III; **UNECE** (2022), *Life Cycle Assessment of
  Electricity Generation Options*; verified **EU ETS** emissions.
- **SFOE (BFE)**, Swiss electricity statistics (winter half-year October–March).
- **DETEC/SFOE**, Hydropower round table, target of 2 TWh seasonal storage production by 2040.
  [admin.ch](https://www.admin.ch/de/newnsb/YLT3URzz3cjJS2MgInMac)
- Method: J. Bialek (1996), *Tracing the flow of electricity*, IEE Proceedings; B. Tranberg et al. (2019),
  *Real-time carbon accounting method for the European electricity markets*, Energy Strategy Reviews.
- Marginal factors: A. Hawkes (2010), *Estimating marginal CO₂ emissions rates for national electricity systems*,
  Energy Policy; K. Siler-Evans et al. (2012), *Marginal emissions factors for the U.S. electricity system*,
  Environmental Science & Technology."""},
    # ------------------------------------------------------------------ scenario
    "tab_scenario": {"de": "Szenario Winterstrom", "fr": "Scénario électricité d'hiver", "en": "Winter power scenario"},
    "sc_intro": {
        "de": """
**Was das Szenario rechnet.** Zusätzliche Produktion aus Speicherwasserkraft im Winterhalbjahr (Oktober–März, wie in
der Elektrizitätsstatistik des BFE). Voreinstellung: 2 TWh pro Winter, das Ziel des Stromgesetzes für saisonale
Speicherproduktion bis 2040. Danach wird **das ganze europäische Netz neu rückverfolgt**: Der sauberere Mix der Schweizer
Exporte und die geringere Produktion der Nachbarn wirken auf die Verbrauchsmixe aller Länder, inklusive Ringflüsse
zurück in die Schweiz. Die Nachfrage bleibt in jedem Land unverändert.

**Verteilung – Vorschläge.**
- *Gleichmässig*: dieselbe Leistung in jeder Winter-Viertelstunde (2 TWh ≈ 460 MW). Einfach und neutral.
- *Nach Nettoimport*: proportional zum Schweizer Nettoimport – so würde man die Winterlücke schliessen.
- *Nach importiertem CO₂*: proportional zu den Emissionen, die mit den Importen ankommen – das Maximum für den Schweizer Mix.
Bei den gewichteten Varianten begrenzt die Turbinenleistung die Spitzen.

**Was ersetzt wird.**
- *In der Schweiz*: zuerst optional thermische Produktion (teuerste zuerst), dann Importe an allen Grenzen anteilig;
  Überschuss wird exportiert. Optional stammt ein Teil des Wassers aus dem vorangehenden Sommer: Dort sinken zuerst
  die Exporte, dann steigen die Importe.
- *Bei den Nachbarn*: Jede Änderung an einer Schweizer Grenze gleicht das Nachbarland mit seiner eigenen Produktion
  aus, damit seine Nachfrage gleich bleibt. *Merit-Order*: die teuerste laufende fossile Technologie zuerst (dann
  flexible Wasserkraft, dann Kernkraft). *Durchschnitt*: anteilig über den ganzen Produktionsmix.

**Zwei Arten, das Ergebnis zu lesen.** Die *Produktionsemissionen* zeigen, wo physisch weniger CO₂ ausgestossen wird.
Die *zugeordneten Emissionen* (Verbrauchsmix) zeigen, wie sich die Bilanz jedes Landes nach der Pooling-Regel
verschiebt. Europaweit sind beide Summen gleich gross.""",
        "fr": """
**Ce que calcule le scénario.** Production supplémentaire d'hydraulique à accumulation pendant le semestre d'hiver
(octobre–mars, comme dans la statistique de l'électricité de l'OFEN). Par défaut : 2 TWh par hiver, l'objectif de la
loi sur l'électricité pour la production saisonnière par accumulation d'ici 2040. Ensuite, **tout le réseau européen est
retracé** : le mix plus propre des exportations suisses et la production réduite des voisins se répercutent sur les mix
de consommation de tous les pays, y compris les flux de bouclage vers la Suisse. La demande reste inchangée dans chaque pays.

**Répartition – propositions.**
- *Uniforme* : la même puissance à chaque quart d'heure d'hiver (2 TWh ≈ 460 MW). Simple et neutre.
- *Selon l'importation nette* : proportionnelle à l'importation nette suisse – c'est ainsi qu'on comblerait le déficit hivernal.
- *Selon le CO₂ importé* : proportionnelle aux émissions arrivant avec les importations – l'effet maximal sur le mix suisse.
Dans les variantes pondérées, la puissance des turbines plafonne les pointes.

**Ce qui est remplacé.**
- *En Suisse* : d'abord, en option, la production thermique (la plus chère d'abord), puis les importations au prorata
  sur toutes les frontières ; l'excédent est exporté. En option, une partie de l'eau provient de l'été précédent : les
  exportations y baissent d'abord, puis les importations augmentent.
- *Chez les voisins* : chaque changement à une frontière suisse est compensé par la propre production du pays voisin,
  pour que sa demande reste la même. *Ordre de mérite* : la technologie fossile la plus chère en service d'abord (puis
  l'hydraulique flexible, puis le nucléaire). *Moyenne* : au prorata sur tout le mix de production.

**Deux lectures du résultat.** Les *émissions de production* montrent où l'on émet physiquement moins de CO₂. Les
*émissions attribuées* (mix de consommation) montrent comment le bilan de chaque pays se déplace selon la règle de
mutualisation. À l'échelle européenne, les deux sommes sont égales.""",
        "en": """
**What the scenario computes.** Additional storage hydropower in the winter half-year (October–March, as in the BFE
electricity statistics). Default: 2 TWh per winter, the Stromgesetz target for seasonal storage production by 2040.
**The whole European network is then traced again**: the cleaner mix of Swiss exports and the neighbours' lower
generation feed into every country's consumption mix, including loop flows back into Switzerland. Demand is unchanged
in every country.

**Dispersion – suggestions.**
- *Flat*: the same power in every winter quarter-hour (2 TWh ≈ 460 MW). Simple and neutral.
- *By net imports*: in proportion to Swiss net imports – how one would close the winter gap.
- *By imported CO₂*: in proportion to the emissions arriving with imports – the most it can do for the Swiss mix.
In the weighted variants the turbine capacity caps the peaks.

**What is replaced.**
- *In Switzerland*: optionally thermal production first (most expensive first), then imports on all borders pro
  rata; any surplus is exported. Optionally part of the water comes from the preceding summer: there exports fall
  first, then imports rise.
- *In the neighbouring countries*: every change on a Swiss border is balanced by the neighbour's own generation, so
  its demand stays the same. *Merit order*: the most expensive fossil technology running first (then flexible hydro,
  then nuclear). *Average*: pro rata across its whole generation mix.

**Two ways to read the result.** *Generation emissions* show where less CO₂ is physically emitted. *Attributed
emissions* (consumption mix) show how each country's account shifts under the pooled rule. Across Europe both totals
are equal."""},
    "sc_redispatch": {"de": "Ausgleich bei den Nachbarn", "fr": "Compensation chez les voisins",
                      "en": "Balancing in neighbouring countries"},
    "sc_red_merit": {"de": "Merit-Order (marginales Kraftwerk)", "fr": "Ordre de mérite (centrale marginale)",
                     "en": "Merit order (marginal plant)"},
    "sc_red_average": {"de": "Durchschnittsmix (anteilig)", "fr": "Mix moyen (au prorata)", "en": "Average mix (pro rata)"},
    "sc_need_raw": {"de": "Für das Szenario werden die ENTSO-E-Rohdaten benötigt (zuerst «Herunterladen»).",
                    "fr": "Le scénario a besoin des données brutes ENTSO-E (d'abord « Télécharger »).",
                    "en": "The scenario needs the raw ENTSO-E data (Fetch first)."},
    "sc_need_baseline_zones": {
        "de": "Für den Europavergleich fehlen die Länderwerte der heutigen Rückverfolgung. Bitte einmal «Rückverfolgen» ausführen.",
        "fr": "Les valeurs par pays du traçage actuel manquent pour la comparaison européenne. Lancez une fois « Tracer ».",
        "en": "Country results of today's tracing are missing for the European comparison. Please run Trace once."},
    "sc_gen_abroad": {"de": "Δ Produktion Nachbarn TWh", "fr": "Δ production des voisins TWh", "en": "Δ neighbours' generation TWh"},
    "sc_europe": {"de": "Wirkung in ganz Europa", "fr": "Effet dans toute l'Europe", "en": "Effect across Europe"},
    "sc_eu_total": {"de": "Δ Emissionen Europa (Produktion)", "fr": "Δ émissions Europe (production)",
                    "en": "Δ emissions Europe (generation)"},
    "sc_eu_check": {"de": "Summe der zugeordneten Änderungen: {c} kt", "fr": "Somme des changements attribués : {c} kt",
                    "en": "Sum of attributed changes: {c} kt"},
    "sc_ch_attr": {"de": "Δ zugeordnet Schweiz", "fr": "Δ attribué Suisse", "en": "Δ attributed Switzerland"},
    "sc_rest_attr": {"de": "Δ zugeordnet übriges Europa", "fr": "Δ attribué reste de l'Europe",
                     "en": "Δ attributed rest of Europe"},
    "sc_d_attr": {"de": "Δ zugeordnete Emissionen kt", "fr": "Δ émissions attribuées kt", "en": "Δ attributed emissions kt"},
    "sc_d_gen": {"de": "Δ Produktionsemissionen kt", "fr": "Δ émissions de production kt", "en": "Δ generation emissions kt"},
    "sc_int_today": {"de": "Verbrauchsmix heute g/kWh", "fr": "Mix de consommation aujourd'hui g/kWh",
                     "en": "Consumption mix today g/kWh"},
    "sc_int_scen": {"de": "Verbrauchsmix Szenario g/kWh", "fr": "Mix de consommation scénario g/kWh",
                    "en": "Consumption mix scenario g/kWh"},
    "sc_d_int": {"de": "Δ g/kWh", "fr": "Δ g/kWh", "en": "Δ g/kWh"},
    "sc_europe_caption": {
        "de": "Zugeordnete und physische Änderung können auseinanderlaufen. Beispiel: Reduziert ein kohlelastiges Land "
              "sein marginales Gaskraftwerk, sinken seine Produktionsemissionen; weil es aber weniger von seinem "
              "(schmutzigeren) Durchschnittsmix exportiert, kann sein zugeordneter Verbrauchsmix leicht steigen. Europaweit "
              "sind beide Summen gleich. Länderwerte mit den Faktoren aus der Faktortabelle zum Zeitpunkt der Berechnung.",
        "fr": "Les changements attribués et physiques peuvent diverger. Exemple : si un pays très charbonné réduit sa "
              "centrale marginale à gaz, ses émissions de production baissent ; mais comme il exporte moins de son mix "
              "moyen (plus sale), son mix de consommation attribué peut légèrement augmenter. À l'échelle européenne, les "
              "deux sommes sont égales. Valeurs par pays avec les facteurs de la table au moment du calcul.",
        "en": "Attributed and physical changes can diverge. Example: if a coal-heavy country turns down its marginal gas "
              "plant, its generation emissions fall; but because it exports less of its (dirtier) average mix, its "
              "attributed consumption mix can rise slightly. Across Europe both totals are equal. Country values use the "
              "factor table as it was when the scenario was computed."},
    "sc_explain": {"de": "Erläuterung und Vorschläge", "fr": "Explications et propositions", "en": "Explanation and suggestions"},
    "sc_twh": {"de": "Zusätzliche Winterproduktion (TWh pro Winter)", "fr": "Production hivernale supplémentaire (TWh par hiver)",
               "en": "Additional winter production (TWh per winter)"},
    "sc_disp": {"de": "Verteilung", "fr": "Répartition", "en": "Dispersion"},
    "sc_flat": {"de": "Gleichmässig", "fr": "Uniforme", "en": "Flat"},
    "sc_net_imports": {"de": "Nach Nettoimport", "fr": "Selon l'importation nette", "en": "By net imports"},
    "sc_import_co2": {"de": "Nach importiertem CO₂", "fr": "Selon le CO₂ importé", "en": "By imported CO₂"},
    "sc_cap": {"de": "Maximale Turbinenleistung (MW)", "fr": "Puissance maximale des turbines (MW)",
               "en": "Maximum turbine power (MW)"},
    "sc_replace": {"de": "Was wird ersetzt?", "fr": "Qu'est-ce qui est remplacé ?", "en": "What is replaced?"},
    "sc_rep_imports": {"de": "Importe (anteilig), Überschuss exportiert", "fr": "Importations (au prorata), excédent exporté",
                       "en": "Imports (pro rata), surplus exported"},
    "sc_rep_domestic": {"de": "Zuerst Schweizer thermische Produktion, dann Importe",
                        "fr": "D'abord la production thermique suisse, puis les importations",
                        "en": "Swiss thermal production first, then imports"},
    "sc_shift": {"de": "Anteil aus dem vorangehenden Sommer verschoben", "fr": "Part déplacée de l'été précédent",
                 "en": "Share shifted from the preceding summer"},
    "sc_run": {"de": "Szenario berechnen", "fr": "Calculer le scénario", "en": "Run scenario"},
    "sc_running": {"de": "Szenario wird berechnet …", "fr": "Calcul du scénario …", "en": "Computing scenario…"},
    "sc_press_run": {"de": "Einstellungen wählen und «Szenario berechnen» drücken.",
                     "fr": "Choisissez les paramètres et cliquez sur « Calculer le scénario ».",
                     "en": "Choose the settings and press Run scenario."},
    "sc_selected": {"de": "Gewählter Zeitraum", "fr": "Période choisie", "en": "Selected period"},
    "sc_winter_only": {"de": "Nur Winterhalbjahr", "fr": "Semestre d'hiver seulement", "en": "Winter half-year only"},
    "sc_kpi": {"de": "Verbrauchsmix {set}", "fr": "Mix de consommation {set}", "en": "Consumption mix {set}"},
    "sc_kpi_delta": {"de": "{d} g/kWh gegenüber heute ({b})", "fr": "{d} g/kWh par rapport à aujourd'hui ({b})",
                     "en": "{d} g/kWh vs today ({b})"},
    "sc_balance": {"de": "Energiebilanz und vermiedene Emissionen pro Saison",
                   "fr": "Bilan énergétique et émissions évitées par saison",
                   "en": "Energy balance and avoided emissions per season"},
    "sc_season": {"de": "Saison", "fr": "Saison", "en": "Season"},
    "sc_added": {"de": "Zusätzliche Produktion TWh", "fr": "Production supplémentaire TWh", "en": "Added production TWh"},
    "sc_unplaced": {"de": "Nicht platzierbar TWh", "fr": "Non placé TWh", "en": "Not placeable TWh"},
    "sc_imp_avoided": {"de": "Vermiedene Importe TWh", "fr": "Importations évitées TWh", "en": "Imports avoided TWh"},
    "sc_exp_added": {"de": "Zusätzliche Exporte TWh", "fr": "Exportations supplémentaires TWh", "en": "Extra exports TWh"},
    "sc_dom_displaced": {"de": "Ersetzte CH-Thermik TWh", "fr": "Thermique suisse remplacée TWh",
                         "en": "Swiss thermal displaced TWh"},
    "sc_ch_kt": {"de": "Δ Emissionen CH-Verbrauch kt ({s})", "fr": "Δ émissions consommation CH kt ({s})",
                 "en": "Δ emissions Swiss consumption kt ({s})"},
    "sc_abroad_merit": {"de": "Vermieden im Ausland kt, Merit-Order ({s})", "fr": "Évité à l'étranger kt, ordre de mérite ({s})",
                        "en": "Avoided abroad kt, merit order ({s})"},
    "sc_abroad_stat": {"de": "Vermieden im Ausland kt, statistisch ({s})", "fr": "Évité à l'étranger kt, statistique ({s})",
                       "en": "Avoided abroad kt, statistical ({s})"},
    "sc_per_kwh": {"de": "Vermieden pro kWh Zusatzproduktion: {m} g (Merit-Order) bzw. {st} g (statistisch), {s}",
                   "fr": "Évité par kWh supplémentaire : {m} g (ordre de mérite) ou {st} g (statistique), {s}",
                   "en": "Avoided per added kWh: {m} g (merit order) or {st} g (statistical), {s}"},
    "sc_monthly": {"de": "Monatliche Intensität des Verbrauchsmix: heute und Szenario",
                   "fr": "Intensité mensuelle du mix de consommation : aujourd'hui et scénario",
                   "en": "Monthly consumption-mix intensity: today and scenario"},
    "sc_today": {"de": "Heute (rückverfolgt)", "fr": "Aujourd'hui (tracé)", "en": "Today (traced)"},
    "sc_scen": {"de": "Szenario", "fr": "Scénario", "en": "Scenario"},
    "sc_energy_chart": {"de": "Monatliche Energie: Zusatzproduktion und Importe", "fr": "Énergie mensuelle : production supplémentaire et importations",
                        "en": "Monthly energy: added production and imports"},
    "sc_added_short": {"de": "Zusätzliche Speicherproduktion", "fr": "Production supplémentaire par accumulation",
                       "en": "Added storage production"},
    "sc_imp_today": {"de": "Importe heute", "fr": "Importations aujourd'hui", "en": "Imports today"},
    "sc_imp_scen": {"de": "Importe im Szenario", "fr": "Importations dans le scénario", "en": "Imports in scenario"},
    "sc_caveat": {
        "de": "Annahmen: Die Grenzflüsse zwischen Drittländern bleiben wie gemessen; Änderungen werden an den Schweizer "
              "Grenzen und durch die Produktion der Nachbarn ausgeglichen. Leitungsengpässe, Speicherfüllstände und "
              "Preisreaktionen werden nicht modelliert.",
        "fr": "Hypothèses : les flux entre pays tiers restent tels que mesurés ; les changements sont compensés aux "
              "frontières suisses et par la production des voisins. Congestions, niveaux des réservoirs et réactions de "
              "prix ne sont pas modélisés.",
        "en": "Assumptions: flows between third countries stay as measured; changes are balanced on the Swiss borders and "
              "by the neighbours' generation. Line congestion, reservoir levels and price responses are not modelled."},
    # ------------------------------------------------------------------ method
    "method_text": {
        "de": """
### Was berechnet wird
1. **Daten.** ENTSO-E Transparency Platform: tatsächliche Produktion je Technologie für rund 34 europäische Länder,
   physikalische Flüsse über rund 90 Grenzen. Jede Zeitreihe wird auf ein Viertelstundenraster (UTC) gebracht:
   Stundenwerte gelten für ihre vier Viertelstunden, Lücken bis 2 h werden interpoliert, längere bleiben leer.
   Optional ersetzen die gemessenen Viertelstundenwerte von Swissgrid (Grenzflüsse, Produktion) die ENTSO-E-Werte.
2. **Flussverfolgung (gepoolt / proportional).** In jeder Viertelstunde ist jedes Land ein durchmischter Pool:
   Eigenproduktion und Importe fliessen hinein, Exporte und Verbrauch verlassen ihn mit demselben Mix. Ein Export trägt
   also immer die CO₂-Intensität des Pools des Senderlands. Wird er weiterexportiert, mischt er sich zuerst proportional
   mit Produktion und übrigen Importen des Transitlands. Im Drittland ist der Verbrauchsmix proportional zu
   Eigenproduktion und Importen, jeder Import mit dem Poolmix seines Senders. Das ganze Netz wird gleichzeitig gelöst
   (lineares Gleichungssystem). Die Regel wird in jedem Land und jeder Viertelstunde geprüft (siehe Datenqualität).
3. **Schweizer Verbrauch** = Produktion + Importe − Exporte (inkl. Pumpen und Netzverluste). Der in der Schweiz
   verbrauchte Anteil der Importe = Verbrauch ÷ (Produktion + Importe); der Rest wird re-exportiert.
4. **Intensität** = Σ (Energie je Technologie und Herkunftsland × Emissionsfaktor) ÷ Energie. Zeiträume werden als
   Gesamtemissionen ÷ Gesamtenergie zusammengefasst.

### Die zwei Faktorsätze
**Direkt (g CO₂/kWh)** zählt nur das CO₂, das bei der Verbrennung aus dem Kamin des Kraftwerks austritt – so wie
nationale Inventare und das Emissionshandelssystem. Biogenes CO₂ zählt gemäss Konvention null; Abfall wird wie bei
Electricity Maps der Biomasse zugeordnet; Kernkraft, Wasser, Wind und Sonne sind null. Geeignet für den Vergleich mit Inventaren.

**Lebenszyklus (g CO₂-eq/kWh)** zählt die ganze Kette: Abbau und Transport der Brennstoffe, Methanlecks bei Gas und
Kohle, Bau und Rückbau der Anlagen, und weitere Treibhausgase in CO₂-Äquivalenten. Erneuerbare und Kernkraft werden
klein, aber nicht null; fossile Werte steigen um rund 5–30 % (Gas am stärksten, wegen Methanverlusten). Geeignet für Fussabdrücke und Ökobilanzen (Wärmepumpen,
Elektroautos) und für einen fairen Technologievergleich.

### Quelle der Emissionsfaktoren: eine einzige, Electricity Maps
Alle Faktoren stammen aus derselben Quelle und Methode: dem offenen Datensatz von Electricity Maps
(github.com/electricitymaps/electricitymaps-contrib, AGPL-3.0), Methodenbericht «Emission factors methodology» (2024).
- **Länderspezifisch**, wo Electricity Maps Werte publiziert: für die EU-Länder jährliche direkte Faktoren für Kohle,
  Gas und Öl aus den verifizierten Emissionen des EU-Emissionshandels und der ENTSO-E-Produktion je Kraftwerksblock
  (Wärmeanteil von WKK-Anlagen abgezogen); Lebenszyklus = direkt + Vorkette. Weitere Länderwerte z. B. für
  Photovoltaik (Lebenszyklus nach Einstrahlung) und Speicher.
- **Sonst Standardwerte** von Electricity Maps (IPCC 2014; Lebenszyklus bei Kernkraft, Wasser und Wind nach UNECE 2022).
- **Schweiz**: Für Kernkraft, Wasserkraft und Wind gelten die EU-Lebenszykluswerte von Electricity Maps (UNECE 2022:
  5.1, 10.7 und 12.6 g/kWh), damit gleiche Technologien gleich bewertet werden wie in den Nachbarländern.
- **Mittelwerte**: Gibt es mehrere Werte für dasselbe Land und dieselbe Technologie (ein Wert pro Jahr, oder pro
  Teilzone wie in Italien und Skandinavien), wird das arithmetische Mittel verwendet. Die Spalten «Anzahl Werte» und
  «Jahre» zeigen das.
- **Zuordnung der Technologien** wie im ENTSO-E-Parser von Electricity Maps: Braunkohle, Steinkohle, Ölschiefer und Torf
  → Kohle; Kohlegase → Gas; Abfall → Biomasse; Meeresenergie, übrige erneuerbare und übrige → unbekannt.
- **Speicher** (Pumpspeicher, Batterien) tragen die Intensität des gespeicherten Stroms. Fehlt ein Schweizer Wert,
  wird er nach derselben Methode aus dem Modell berechnet (siehe unten).
Aktualisieren: `python tools/build_factors.py`.""",
        "fr": """
### Ce qui est calculé
1. **Données.** Plateforme de transparence ENTSO-E : production effective par technologie pour environ 34 pays
   européens, flux physiques sur environ 90 frontières. Chaque série est placée sur une grille au quart d'heure (UTC) :
   les valeurs horaires valent pour leurs quatre quarts d'heure, les lacunes jusqu'à 2 h sont interpolées, les plus
   longues restent vides. En option, les mesures au quart d'heure de Swissgrid (flux frontaliers, production)
   remplacent les valeurs ENTSO-E.
2. **Traçage des flux (mutualisé / proportionnel).** À chaque quart d'heure, chaque pays est un pool bien mélangé :
   la production propre et les importations y entrent, les exportations et la consommation en sortent avec le même
   mix. Une exportation porte donc toujours l'intensité carbone du pool du pays expéditeur. Si elle est réexportée,
   elle se mélange d'abord proportionnellement à la production et aux autres importations du pays de transit. Dans le
   pays tiers, le mix de consommation est proportionnel à la production propre et aux importations, chacune avec le
   mix mutualisé de son expéditeur. Tout le réseau est résolu en même temps (système linéaire). La règle est vérifiée
   dans chaque pays et à chaque quart d'heure (voir qualité des données).
3. **Consommation suisse** = production + importations − exportations (y c. pompage et pertes). La part des
   importations consommée en Suisse = consommation ÷ (production + importations) ; le reste est réexporté.
4. **Intensité** = Σ (énergie par technologie et pays d'origine × facteur d'émission) ÷ énergie. Les périodes sont
   agrégées comme émissions totales ÷ énergie totale.

### Les deux jeux de facteurs
**Directs (g CO₂/kWh)** : seul le CO₂ qui sort de la cheminée lors de la combustion est compté, comme dans les
inventaires nationaux et le système d'échange de quotas. Le CO₂ biogène vaut zéro par convention ; les déchets sont
rattachés à la biomasse, comme chez Electricity Maps ; nucléaire, hydraulique, éolien et solaire valent zéro. Adapté à la comparaison avec les
inventaires.

**Cycle de vie (g CO₂-éq./kWh)** : toute la chaîne est comptée : extraction et transport des combustibles, fuites de
méthane du gaz et du charbon, construction et démantèlement des installations, autres gaz à effet de serre en
équivalents CO₂. Renouvelables et nucléaire deviennent faibles mais non nuls ; les valeurs fossiles augmentent
d'environ 5 à 30 % (le gaz le plus, à cause des fuites de méthane). Adapté aux empreintes et aux écobilans (pompes à chaleur, voitures électriques) et à une comparaison
équitable des technologies.

### Source des facteurs d'émission : une seule, Electricity Maps
Tous les facteurs proviennent de la même source et de la même méthode : le jeu de données ouvert d'Electricity Maps
(github.com/electricitymaps/electricitymaps-contrib, AGPL-3.0), rapport de méthode « Emission factors methodology » (2024).
- **Par pays**, là où Electricity Maps publie des valeurs : pour les pays de l'UE, facteurs directs annuels pour le
  charbon, le gaz et le fioul, issus des émissions vérifiées du système d'échange de quotas de l'UE et de la production
  ENTSO-E par tranche (part chaleur des centrales de cogénération déduite) ; cycle de vie = direct + amont. D'autres
  valeurs par pays existent, p. ex. pour le photovoltaïque (cycle de vie selon l'ensoleillement) et le stockage.
- **Sinon valeurs par défaut** d'Electricity Maps (GIEC 2014 ; cycle de vie du nucléaire, de l'hydraulique et de
  l'éolien selon la CEE-ONU 2022).
- **Suisse** : pour le nucléaire, l'hydraulique et l'éolien, les valeurs de cycle de vie UE d'Electricity Maps
  s'appliquent (CEE-ONU 2022 : 5,1, 10,7 et 12,6 g/kWh), afin que les mêmes technologies soient évaluées comme chez les voisins.
- **Moyennes** : s'il existe plusieurs valeurs pour un même pays et une même technologie (une par année, ou par
  sous-zone comme en Italie et en Scandinavie), la moyenne arithmétique est utilisée. Les colonnes « Nombre de
  valeurs » et « Années » l'indiquent.
- **Correspondance des technologies** comme dans le parseur ENTSO-E d'Electricity Maps : lignite, houille, schiste
  bitumineux et tourbe → charbon ; gaz dérivés du charbon → gaz ; déchets → biomasse ; énergie marine, autres
  renouvelables et autres → inconnu.
- **Stockage** (pompage-turbinage, batteries) : intensité de l'électricité stockée. Sans valeur suisse, elle est
  calculée selon la même méthode à partir du modèle (voir plus bas).
Mise à jour : `python tools/build_factors.py`.""",
        "en": """
### What is computed
1. **Data.** ENTSO-E Transparency Platform: actual generation per production type for ~34 European countries,
   physical cross-border flows on ~90 borders. Each series is put on a 15-minute UTC grid: hourly values are held
   for their four quarter-hours, gaps up to 2 h are interpolated, longer gaps stay missing. Optionally, Swissgrid's
   metered 15-minute border flows and production total replace the ENTSO-E values for Switzerland.
2. **Flow tracing (pooled / proportional).** In every 15-minute interval each country is a well-mixed pool: own
   production + imports flow in; exports and consumption leave with the same mix. So an export always carries the
   CO₂ intensity of the sending country's pool. If it is re-exported, it is first mixed proportionally with the
   re-exporting country's production and other imports. In a third country, the consumption mix is proportional to
   its own production and its imports, each import carrying its sender's pooled mix. The whole network is solved at
   once (a linear system). The rule is checked in every country and interval (see data quality).
3. **Swiss consumption** = production + imports − exports (includes pumping and grid losses). Share of imports
   consumed in Switzerland = consumption ÷ (production + imports); the rest is re-exported.
4. **Intensity** = Σ (energy by technology and country of origin × emission factor) ÷ energy. Periods are aggregated
   as total emissions ÷ total energy.

### The two emission-factor sets
**Direct (g CO₂/kWh)** counts only the CO₂ that leaves the power-plant stack when fuel is burned, as national
inventories and the EU ETS do. Biogenic CO₂ counts as zero by convention; waste is grouped with biomass, as in Electricity Maps; nuclear,
hydro, wind and solar are zero. Use it to compare with inventories.

**Life-cycle (g CO₂-eq/kWh)** counts the whole chain: fuel extraction and transport, methane leaks from gas and coal
supply, building and dismantling plants, and other greenhouse gases as CO₂-equivalents. Renewables and nuclear
become small but non-zero; fossil values rise by roughly 5–30 % (gas most, because of methane leaks). Use it for footprints and LCAs (heat pumps, EVs) and to
compare technologies fairly.

### Emission-factor source: one, Electricity Maps
All factors come from the same source and method: Electricity Maps' open dataset
(github.com/electricitymaps/electricitymaps-contrib, AGPL-3.0), methodology report "Emission factors methodology" (2024).
- **Country-specific** where Electricity Maps publishes values: for EU countries, yearly direct factors for coal, gas
  and oil from verified EU ETS emissions and ENTSO-E generation per unit (heat share of CHP plants removed);
  life-cycle = direct + upstream. Other country values exist, e.g. for PV (life-cycle by irradiance) and storage.
- **Otherwise Electricity Maps defaults** (IPCC 2014; life-cycle for nuclear, hydro and wind from UNECE 2022).
- **Switzerland** uses Electricity Maps' EU life-cycle values for nuclear, hydro and wind (UNECE 2022: 5.1, 10.7
  and 12.6 g/kWh), so the same technologies are valued as in the neighbouring countries.
- **Means**: where several values exist for the same country and technology (one per year, or per sub-zone as in
  Italy and Scandinavia), the arithmetic mean is used. The "Data points" and "Years" columns show this.
- **Technology mapping** as in Electricity Maps' ENTSO-E parser: lignite, hard coal, oil shale and peat → coal;
  coal-derived gas → gas; waste → biomass; marine, other renewable and other → unknown.
- **Storage** (pumped storage, batteries) carries the intensity of the electricity that was stored. Without a Swiss
  value it is computed by the same method from this model (see below).
Update: `python tools/build_factors.py`."""},
    "edit_factors": {"de": "Faktoren bearbeiten", "fr": "Modifier les facteurs", "en": "Edit the factors"},
    "edit_caption": {
        "de": "Änderungen für die Schweiz, Deutschland, Frankreich, Österreich, Italien und die Standardwerte wirken "
              "sofort auf alle Grafiken. Für übrige Länder werden sie in der Tabelle «Herkunft der Emissionen» sofort "
              "wirksam, in den Viertelstundenreihen erst nach erneutem «Rückverfolgen».",
        "fr": "Les modifications pour la Suisse, l'Allemagne, la France, l'Autriche, l'Italie et les valeurs par défaut "
              "s'appliquent immédiatement à tous les graphiques. Pour les autres pays, elles s'appliquent tout de suite "
              "dans l'onglet « Origine des émissions », et dans les séries au quart d'heure après un nouveau « Tracer ».",
        "en": "Changes for Switzerland, Germany, France, Austria, Italy and the defaults apply immediately to every "
              "chart. For other countries they apply at once in the Origin of emissions tab, and in the 15-minute "
              "series after re-running Trace."},
    "default_factors": {"de": "Europäische Standardwerte", "fr": "Valeurs européennes par défaut",
                        "en": "European default values"},
    "country_overrides": {"de": "Länderspezifische Werte (ersetzen den Standardwert für dieses Land)",
                          "fr": "Valeurs par pays (remplacent la valeur par défaut pour ce pays)",
                          "en": "Country-specific values (replace the default for that country)"},
    "col_tech": {"de": "Technologie", "fr": "Technologie", "en": "Technology"},
    "col_country": {"de": "Land (Code)", "fr": "Pays (code)", "en": "Country (code)"},
    "col_source": {"de": "Quelle", "fr": "Source", "en": "Source"},
    "col_direct": {"de": "Direkt g CO₂/kWh", "fr": "Directs g CO₂/kWh", "en": "Direct g CO₂/kWh"},
    "col_lifecycle": {"de": "Lebenszyklus g CO₂-eq/kWh", "fr": "Cycle de vie g CO₂-éq./kWh",
                      "en": "Life-cycle g CO₂-eq/kWh"},
    "col_n": {"de": "Anzahl Werte", "fr": "Nombre de valeurs", "en": "Data points"},
    "col_years": {"de": "Jahre", "fr": "Années", "en": "Years"},
    "blank_means_default": {
        "de": "Leere Zelle = Standardwert von Electricity Maps (Zeile DEFAULT). Werte sind Mittelwerte über alle "
              "publizierten Jahre und Teilzonen. Neue Zeilen (Land, Technologie) können unten hinzugefügt werden.",
        "fr": "Cellule vide = valeur par défaut d'Electricity Maps (ligne DEFAULT). Les valeurs sont des moyennes sur "
              "toutes les années et sous-zones publiées. De nouvelles lignes (pays, technologie) peuvent être ajoutées en bas.",
        "en": "Empty cell = Electricity Maps default (DEFAULT row). Values are means over all published years and "
              "sub-zones. New rows (country, technology) can be added at the bottom."},
    "storage_endo": {"de": "Speicherfaktor Schweiz (Pumpspeicher), berechnet",
                     "fr": "Facteur de stockage suisse (pompage-turbinage), calculé",
                     "en": "Swiss storage factor (pumped storage), computed"},
    "storage_endo_caption": {
        "de": "Electricity Maps gibt Speicherstrom die CO₂-Intensität des gespeicherten Stroms, publiziert aber keinen Wert "
              "für die Schweiz (sein Ersatzwert 320/380 g/kWh ist ein europaweiter Durchschnitt und wird hier nicht "
              "verwendet). Nach derselben Methode wird der Wert aus diesem Modell berechnet: mittlere jährliche "
              "Intensität des Schweizer Verbrauchs, je Jahr. Gleich behandelt werden in der Rückverfolgung alle Länder "
              "ohne eigenen Wert (z. B. NL, SE, HU, RO).",
        "fr": "Electricity Maps attribue à l'électricité stockée l'intensité carbone de l'électricité qui a été stockée, "
              "mais ne publie pas de valeur pour la Suisse (sa valeur de repli de 320/380 g/kWh est une moyenne "
              "européenne et n'est pas utilisée ici). Selon la même méthode, elle est calculée à partir de ce modèle : "
              "intensité annuelle moyenne de la consommation suisse, par année. Dans le traçage, tous les pays sans "
              "valeur propre (p. ex. NL, SE, HU, RO) sont traités de la même façon.",
        "en": "Electricity Maps gives stored electricity the carbon intensity of the power that was stored, but publishes "
              "no Swiss value (its fallback of 320/380 g/kWh is a Europe-wide average and is not used here). Following "
              "the same method, it is computed from this model: the annual mean intensity of Swiss consumption, per "
              "year. In the tracing, every country without its own value (e.g. NL, SE, HU, RO) is treated the same way."},
    "apply": {"de": "Geänderte Faktoren anwenden", "fr": "Appliquer les facteurs modifiés", "en": "Apply edited factors"},
    "reset": {"de": "Auf Standardwerte zurücksetzen", "fr": "Rétablir les valeurs par défaut", "en": "Reset to defaults"},
    "limitations": {"de": "Einschränkungen", "fr": "Limites", "en": "Limitations"},
    "limitations_text": {
        "de": """
- **Schweizer Produktion je Technologie ist bei ENTSO-E stündlich.** Innerhalb der Stunde wird sie konstant gehalten.
  Viele Nachbarn publizieren Viertelstundenwerte, ältere Jahre und einige Länder aber nur Stundenwerte.
- **Schweizer Produktion ausserhalb ENTSO-E.** ENTSO-E erfasst für die Schweiz Kernkraft, Wasserkraft, Wind und
  Solar, aber nicht die thermische Produktion (Kehrichtverbrennung, Gas-WKK, Biomasse) und nicht alle Kleinanlagen.
  Darum gibt es für die Schweiz keine eigenen direkten Faktoren für Kohle, Gas und Öl. Liegen die Swissgrid-Dateien
  vor, wird die Differenz zum Swissgrid-Produktionstotal als *Unbekannt* ergänzt und erhält den Schweizer Faktor von
  Electricity Maps für genau diesen Rest (SFOE-basiert, Mittel 2017–2022: direkt 146, Lebenszyklus 234 g/kWh).
  Ohne Swissgrid-Dateien fehlt dieser Teil.
  Eigenverbrauch hinter dem Zähler ist in den Netzdaten unsichtbar; das Resultat beschreibt Netzstrom.
- **Pumpspeicher**: die Produktion erhält den Pumpspeicherfaktor; die Pumpenergie ist Teil des Verbrauchs.
- **Ländernoten**: Italien, Skandinavien und Dänemark werden als je ein Knoten verfolgt, nicht als Gebotszonen.
- **Länder ohne Daten** (Ukraine, Moldau, Türkei, Marokko … und ENTSO-E-Länder während Datenlücken) folgen derselben
  Pooling-Regel; ihre unbekannte Eigenproduktion wird auf das Minimum max(0, Exporte − Importe) gesetzt und als
  *Unbekannt* gezählt. Ihr Anteil steht in der Tabelle Datenqualität.
- **Ein Faktor je Land und Technologie** (Mittelwert über die Jahre): Jahresunterschiede, etwa beim Wechsel zwischen
  Gas- und Kohlekraftwerken, gehen in den Durchschnittsfaktoren verloren. Die Jahreswerte liegen in
  `tracer/data/emission_factors_by_year.csv`.
- **Speicherdoppelzählung**: Pumpenergie ist Teil des Verbrauchs und der Speicherstrom trägt erneut deren Intensität
  (Methode Electricity Maps); das kann die Emissionen leicht überschätzen.""",
        "fr": """
- **La production suisse par technologie est horaire sur ENTSO-E.** Elle est maintenue constante dans l'heure.
  De nombreux voisins publient des valeurs au quart d'heure, mais les années anciennes et certains pays seulement des
  valeurs horaires.
- **Production suisse hors ENTSO-E.** Pour la Suisse, ENTSO-E couvre le nucléaire, l'hydraulique, l'éolien et le
  solaire, mais pas la production thermique (incinération des déchets, couplage chaleur-force au gaz, biomasse) ni
  toutes les petites installations. C'est pourquoi la Suisse n'a pas de facteurs directs propres pour le charbon, le
  gaz et le pétrole. Si les fichiers Swissgrid sont fournis, l'écart avec le total de production Swissgrid est ajouté
  comme *Inconnu* et reçoit le facteur suisse d'Electricity Maps pour exactement ce reste (basé sur l'OFEN, moyenne
  2017–2022 : directs 146, cycle de vie 234 g/kWh). Sans fichiers Swissgrid, cette part manque.
  L'autoconsommation derrière le compteur est invisible dans les données du réseau ; le résultat décrit
  l'électricité du réseau.
- **Pompage-turbinage** : la production reçoit le facteur du pompage-turbinage ; l'énergie de pompage fait partie de
  la consommation.
- **Nœuds par pays** : l'Italie, la Scandinavie et le Danemark sont tracés comme un seul nœud chacun, pas par zone
  de prix.
- **Pays sans données** (Ukraine, Moldavie, Turquie, Maroc … et pays ENTSO-E pendant des lacunes) suivent la même
  règle de mutualisation ; leur production propre inconnue est fixée au minimum max(0, exportations − importations)
  et comptée comme *Inconnu*. Sa part figure dans le tableau de qualité des données.
- **Un facteur par pays et technologie** (moyenne sur les années) : les écarts annuels, p. ex. lors des bascules entre
  centrales à gaz et à charbon, se perdent dans les facteurs moyens. Les valeurs annuelles figurent dans
  `tracer/data/emission_factors_by_year.csv`.
- **Double comptage du stockage** : l'énergie de pompage fait partie de la consommation et l'électricité restituée
  porte à nouveau son intensité (méthode Electricity Maps), ce qui peut légèrement surestimer les émissions.""",
        "en": """
- **Swiss generation by technology is hourly on ENTSO-E.** Within the hour it is held constant. Many
  neighbours publish 15-minute values, but older years and some countries are hourly.
- **Swiss production outside ENTSO-E.** For Switzerland, ENTSO-E covers nuclear, hydro, wind and solar, but not
  thermal production (waste incineration, gas CHP, biomass) nor all small plants. That is why Switzerland has no
  direct factors of its own for coal, gas and oil. If the Swissgrid files are provided, the gap to Swissgrid's
  production total is added as *Unknown* and gets Electricity Maps' Swiss factor for exactly this residual
  (SFOE-based, mean 2017–2022: direct 146, life-cycle 234 g/kWh). Without the Swissgrid files this part is missing.
  Behind-the-meter
  self-consumption is invisible in grid data; the result describes grid electricity.
- **Pumped storage** output gets the pumped-storage factor; pumping energy is part of consumption.
- **Country nodes.** Italy, Scandinavia and Denmark are traced as single nodes, not bidding zones.
- **Countries without data** (Ukraine, Moldova, Türkiye, Morocco, … and ENTSO-E countries during data gaps) follow
  the same pooling rule; their unknown own production is set to the minimum max(0, exports − imports) and counted as
  *Unknown*. Its share is shown in the data-quality table.
- **One factor per country and technology** (mean over the years): year-to-year changes, e.g. when gas and coal
  plants swap places, are averaged out. The yearly values are in `tracer/data/emission_factors_by_year.csv`.
- **Storage double counting**: pumping energy is part of consumption and the stored power carries its intensity again
  (Electricity Maps method), which can slightly overstate emissions."""},
    "data_quality": {"de": "Datenqualität", "fr": "Qualité des données", "en": "Data quality"},
    "q_ch_gen": {"de": "Schweizer Produktion fehlt", "fr": "Production suisse manquante", "en": "Swiss generation missing"},
    "q_ch_flow": {"de": "Schweizer Grenzfluss mit 0 ergänzt", "fr": "Flux frontalier suisse complété par 0",
                  "en": "Swiss border flow filled with 0"},
    "q_deficit": {"de": "Unbekannte Produktion zum Ausgleich ergänzt", "fr": "Production inconnue ajoutée pour l'équilibre",
                  "en": "Unknown supply added for balance"},
    "q_unknown": {"de": "Anteil «Unbekannt» am Verbrauch", "fr": "Part « Inconnu » dans la consommation",
                  "en": "Share of consumption from Unknown"},
    "q_zones": {"de": "Länder ohne Daten (Mittel)", "fr": "Pays sans données (moyenne)",
                "en": "Countries without data (avg)"},
}

CAT = {
    "nuclear": ("Kernkraft", "Nucléaire", "Nuclear"),
    "lignite": ("Braunkohle", "Lignite", "Lignite"),
    "hard_coal": ("Steinkohle", "Houille", "Hard coal"),
    "coal_gas": ("Kohlegase (Hüttengas)", "Gaz dérivés du charbon", "Coal-derived gas"),
    "gas": ("Erdgas", "Gaz naturel", "Natural gas"),
    "oil": ("Öl", "Fioul", "Oil"),
    "oil_shale": ("Ölschiefer", "Schiste bitumineux", "Oil shale"),
    "peat": ("Torf", "Tourbe", "Peat"),
    "biomass": ("Biomasse", "Biomasse", "Biomass"),
    "waste": ("Abfall", "Déchets", "Waste"),
    "geothermal": ("Geothermie", "Géothermie", "Geothermal"),
    "hydro_ror": ("Laufwasser", "Hydraulique au fil de l'eau", "Hydro run-of-river"),
    "hydro_reservoir": ("Speicherwasser", "Hydraulique à accumulation", "Hydro reservoir"),
    "hydro_pumped": ("Pumpspeicher", "Pompage-turbinage", "Pumped storage"),
    "wind_onshore": ("Wind an Land", "Éolien terrestre", "Wind onshore"),
    "wind_offshore": ("Wind auf See", "Éolien en mer", "Wind offshore"),
    "solar": ("Photovoltaik", "Photovoltaïque", "Solar"),
    "marine": ("Meeresenergie", "Énergie marine", "Marine"),
    "other_renewable": ("Übrige erneuerbare", "Autres renouvelables", "Other renewable"),
    "storage": ("Batterie-/übrige Speicher", "Batteries / autres stockages", "Battery/other storage"),
    "other": ("Übrige (meist fossil)", "Autres (surtout fossiles)", "Other (mostly fossil)"),
    "unknown": ("Unbekannt (ausserhalb der ENTSO-E-Daten)", "Inconnu (hors données ENTSO-E)",
                "Unknown (outside ENTSO-E data)"),
}
MODE = {
    "nuclear": ("Kernkraft", "Nucléaire", "Nuclear"), "coal": ("Kohle (inkl. Braunkohle)", "Charbon (y c. lignite)", "Coal (incl. lignite)"),
    "gas": ("Gas", "Gaz", "Gas"), "oil": ("Öl", "Fioul", "Oil"),
    "biomass": ("Biomasse & Abfall", "Biomasse et déchets", "Biomass & waste"),
    "geothermal": ("Geothermie", "Géothermie", "Geothermal"), "hydro": ("Wasserkraft", "Hydraulique", "Hydro"),
    "hydro discharge": ("Pumpspeicher (Abgabe)", "Pompage-turbinage (restitution)", "Pumped storage (discharge)"),
    "battery discharge": ("Batterie (Abgabe)", "Batterie (restitution)", "Battery (discharge)"),
    "wind": ("Wind", "Éolien", "Wind"), "solar": ("Photovoltaik", "Photovoltaïque", "Solar"),
    "unknown": ("Unbekannt / übrige", "Inconnu / autres", "Unknown / other"),
}
GROUP = {
    "nuclear": ("Kernkraft", "Nucléaire", "Nuclear"),
    "hydro": ("Wasserkraft", "Hydraulique", "Hydro"),
    "solar": ("Photovoltaik", "Photovoltaïque", "Solar"),
    "wind": ("Wind", "Éolien", "Wind"),
    "gas": ("Erdgas", "Gaz naturel", "Natural gas"),
    "coal": ("Kohle & Braunkohle", "Charbon et lignite", "Coal & lignite"),
    "oil_other": ("Öl, übrige fossile & unbekannt", "Fioul, autres fossiles et inconnu", "Oil, other fossil & unknown"),
    "bio_other": ("Biomasse, Abfall & übrige erneuerbare", "Biomasse, déchets et autres renouvelables",
                  "Biomass, waste & other RE"),
}
COUNTRY = {
    "CH": ("Schweiz", "Suisse", "Switzerland"), "DE": ("Deutschland", "Allemagne", "Germany"),
    "FR": ("Frankreich", "France", "France"), "AT": ("Österreich", "Autriche", "Austria"),
    "IT": ("Italien", "Italie", "Italy"), "OTHER": ("Übriges Europa", "Reste de l'Europe", "Rest of Europe"),
    "AL": ("Albanien", "Albanie", "Albania"), "BA": ("Bosnien-Herzegowina", "Bosnie-Herzégovine", "Bosnia-Herzegovina"),
    "BE": ("Belgien", "Belgique", "Belgium"), "BG": ("Bulgarien", "Bulgarie", "Bulgaria"),
    "CZ": ("Tschechien", "Tchéquie", "Czechia"), "DK": ("Dänemark", "Danemark", "Denmark"),
    "EE": ("Estland", "Estonie", "Estonia"), "ES": ("Spanien", "Espagne", "Spain"),
    "FI": ("Finnland", "Finlande", "Finland"), "GB": ("Grossbritannien", "Grande-Bretagne", "Great Britain"),
    "GR": ("Griechenland", "Grèce", "Greece"), "HR": ("Kroatien", "Croatie", "Croatia"),
    "HU": ("Ungarn", "Hongrie", "Hungary"), "IE": ("Irland", "Irlande", "Ireland"),
    "LT": ("Litauen", "Lituanie", "Lithuania"), "LU": ("Luxemburg", "Luxembourg", "Luxembourg"),
    "LV": ("Lettland", "Lettonie", "Latvia"), "ME": ("Montenegro", "Monténégro", "Montenegro"),
    "MK": ("Nordmazedonien", "Macédoine du Nord", "North Macedonia"), "NL": ("Niederlande", "Pays-Bas", "Netherlands"),
    "NO": ("Norwegen", "Norvège", "Norway"), "PL": ("Polen", "Pologne", "Poland"),
    "PT": ("Portugal", "Portugal", "Portugal"), "RO": ("Rumänien", "Roumanie", "Romania"),
    "RS": ("Serbien", "Serbie", "Serbia"), "SE": ("Schweden", "Suède", "Sweden"),
    "SI": ("Slowenien", "Slovénie", "Slovenia"), "SK": ("Slowakei", "Slovaquie", "Slovakia"),
    "XK": ("Kosovo", "Kosovo", "Kosovo"), "UA": ("Ukraine", "Ukraine", "Ukraine"),
    "MD": ("Moldau", "Moldavie", "Moldova"), "TR": ("Türkei", "Turquie", "Türkiye"),
    "BY": ("Belarus", "Biélorussie", "Belarus"), "RU": ("Russland", "Russie", "Russia"),
    "MT": ("Malta", "Malte", "Malta"), "MA": ("Marokko", "Maroc", "Morocco"),
}
_IDX = {"de": 0, "fr": 1, "en": 2}


class Translator:
    def __init__(self, lang: str):
        self.lang = lang if lang in LANGS else "de"
        self.i = _IDX[self.lang]

    def __call__(self, key: str, **kw) -> str:
        txt = S[key][self.lang]
        return txt.format(**kw) if kw else txt

    def cat(self, c: str) -> str:
        return CAT[c][self.i]

    def mode(self, m: str) -> str:
        return MODE.get(m, (m, m, m))[self.i]

    def group(self, g: str) -> str:
        return GROUP[g][self.i]

    def country(self, z: str) -> str:
        return COUNTRY.get(z, (z, z, z))[self.i]

    def note(self, line: str) -> str:
        """Translate the data-quality notes written by the pipeline (English) into the interface language."""
        import re
        pats = [
            (r"Re-export rule verified in every zone and interval \(max deviation (.+)\)",
             {"de": "Re-Export-Regel in jedem Land und jeder Viertelstunde bestätigt (max. Abweichung {0})",
              "fr": "Règle de réexportation vérifiée dans chaque pays et à chaque quart d'heure (écart max. {0})"}),
            (r"WARNING: re-export rule violated by up to (.+) \(relative\)",
             {"de": "WARNUNG: Re-Export-Regel um bis zu {0} (relativ) verletzt",
              "fr": "ATTENTION : règle de réexportation violée jusqu'à {0} (relatif)"}),
            (r"(\w+): generation missing in (.+) of intervals",
             {"de": "{0}: Produktion fehlt in {1} der Viertelstunden",
              "fr": "{0} : production manquante dans {1} des quarts d'heure"}),
            (r"Swiss border flows missing \(set to 0\) in (.+) of intervals",
             {"de": "Schweizer Grenzflüsse fehlen (auf 0 gesetzt) in {0} der Viertelstunden",
              "fr": "Flux frontaliers suisses manquants (mis à 0) dans {0} des quarts d'heure"}),
            (r"Swiss storage factor \(annual mean consumption intensity\): direct (.+) g/kWh, lifecycle (.+) g/kWh",
             {"de": "Speicherfaktor Schweiz (mittlere Verbrauchsintensität): direkt {0} g/kWh, Lebenszyklus {1} g/kWh",
              "fr": "Facteur de stockage suisse (intensité moyenne de consommation) : directs {0} g/kWh, cycle de vie {1} g/kWh"}),
            (r"Swiss production not in ENTSO-E added from Swissgrid: (.+) TWh \((.+) of production\)",
             {"de": "Schweizer Produktion ausserhalb ENTSO-E aus Swissgrid ergänzt: {0} TWh ({1} der Produktion)",
              "fr": "Production suisse hors ENTSO-E complétée par Swissgrid : {0} TWh ({1} de la production)"}),
            (r"Swissgrid 15-min metering used for (.+) of intervals",
             {"de": "Swissgrid-Viertelstundenmessung für {0} der Viertelstunden verwendet",
              "fr": "Mesures Swissgrid au quart d'heure utilisées pour {0} des quarts d'heure"}),
        ]
        if self.lang == "en":
            return line
        for rx, tr in pats:
            m = re.fullmatch(rx, line.strip())
            if m:
                return tr[self.lang].format(*m.groups())
        return line

    def months(self) -> list[str]:
        return S["months"][self.lang].split(",")


from .i18n_extra import EXTRA as _EXTRA  # noqa: E402

S.update(_EXTRA)

# Units: every intensity and every emission figure carries CO₂-eq.
import re as _re  # noqa: E402

_UNIT = {"de": ("g CO₂-eq/kWh", "kt CO₂-eq", "t CO₂-eq"), "fr": ("g CO₂-éq./kWh", "kt CO₂-éq.", "t CO₂-éq."),
         "en": ("g CO₂-eq/kWh", "kt CO₂-eq", "t CO₂-eq")}
for _k, _v in S.items():
    for _lang, _txt in list(_v.items()):
        g, kt, _ = _UNIT[_lang]
        _txt = _re.sub(r"(?<![/\w-])g/kWh", g, _txt).replace("g CO₂/kWh", g)
        _txt = (_txt.replace("CO₂ am Kamin", "CO₂-eq am Kamin").replace("CO₂ à la cheminée", "CO₂-éq. à la cheminée")
                .replace("stack CO₂)", "stack CO₂-eq)"))
        _txt = _re.sub(r"\bkt\b(?! CO₂)", kt, _txt)
        _v[_lang] = _txt
