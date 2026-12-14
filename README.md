# Ligne de cote

Application autonome en français pour comparer les résultats de simulations sportives et hippiques. Ouvrir `index.html` dans un navigateur. Aucun compte de jeu, aucun dépôt d’argent, aucun ordre de pari.

## Résultats

| Étude | Échantillon | Résultat pour 1 € fictif par épreuve |
|---|---:|---|
| PMU en ligne, favori de référence R1C1 | 90 courses, 26 succès | 74,90 € récupérés sur 90 €, soit −16,78 % |
| Ligue 1, victoire à domicile | 306 matchs, 143 victoires | Seuil de rentabilité de 306 / 143 ≈ 2,13986 sur les paris gagnants |

**La règle turf est déficitaire sur les deux moitiés de la période** (−5,80 € puis −9,30 €). Le recul maximal atteint 22,50 €. En football, la cote affichée est une hypothèse uniforme. Les scores seuls ne permettent pas d’établir le rendement réel.

## Méthodes

- Du 1er avril au 29 juin 2025 inclus, sélectionner en R1C1 le partant ayant le rapport de référence le plus bas avant l’heure prévue, puis le plus petit numéro en cas d’égalité. Régler au dividende en centimes par euro du simple gagnant. Le 1er avril, les numéros 13 et 14 sont ex æquo. La sélection est le 6. Les statuts définitifs des partants introduisent un risque de biais rétrospectif. La mise de 1 € sert d’unité comptable.
- [PMU en ligne](https://online.turfinfo.api.pmu.fr/rest/client/7/programme/01042025/R1/C1/rapports-definitifs) fournit le programme, les participants et les rapports. Les colonnes turf indiquent la date, le numéro sélectionné, le rapport de référence, le ou les gagnants et le retour en centimes.
- [OpenFootball](https://github.com/openfootball/football.json/blob/master/2024-25/fr.1.json) fournit les dates, les équipes et les scores de Ligue 1. Nul ou victoire à l’extérieur valent une perte.
- Résultat net hors frais externes = somme des retours moins les mises. Aucune de ces observations ne démontre un avantage futur.

## Tester de nouvelles hypothèses

Choisir une règle avant les épreuves, noter aussi les pertes et conserver un échantillon ultérieur sans modifier la règle. Exemple à tester en simulation uniquement : enregistrer chaque sélection dont la probabilité estimée indépendamment, multipliée par la cote, dépasse 1,05. Ce seuil est arbitraire. Au turf, le rapport probable fluctue et seul le rapport définitif règle la simulation.

Le journal conserve les entrées dans le stockage local du navigateur. Sur GitHub Pages, les autres applications de la même origine peuvent partager ce stockage. Ne pas saisir de données sensibles. Exporter le CSV avant de vider le navigateur. Les annulations sortent du calcul. Les opérateurs proviennent d’une sélection de la [liste ANJ](https://anj.fr/offre-de-jeu-et-marche/operateurs-agrees), à revérifier régulièrement.

## Reproduire

Depuis la racine, avec Python 3.10+ sans dépendance, lancer `python3 historique.py` pour actualiser `etude.json` depuis les archives. Examiner les exclusions et les écarts éventuels avant `python3 build.py` qui intègre les données dans la page autonome. Les sources distantes peuvent évoluer. Les tests de navigateur nécessitent Playwright Python et Chromium dans /usr/bin. Lancer `python3 -m http.server 3000 --bind 127.0.0.1` puis `python3 test_ui.py` dans un autre terminal.

18+ · Jouer comporte des risques. [Joueurs Info Service](https://www.joueurs-info-service.fr/) au 09 74 75 13 13.

Pour contrôler la publication, lancer `python3 test_ui.py --pages`. Le test télécharge le HTML public via HTTPS, compare les octets au fichier local et teste cette copie dans Chromium en session isolée.
