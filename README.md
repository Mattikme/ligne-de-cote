# [Ligne de cote](https://mattikme.github.io/ligne-de-cote/)

Laboratoire de paris simulés en France. Cotes 1N2 Betclic.fr et Unibet.fr, simple gagnant et placé PMU.fr. Aucun compte de jeu, mise réelle ou lien affilié. Tous les rendements sont hors frais externes.

[Football](https://mattikme.github.io/ligne-de-cote/#foot) · [Mi-temps](https://mattikme.github.io/ligne-de-cote/#pause) · [Turf](https://mattikme.github.io/ligne-de-cote/#turf) · [Suivi](https://mattikme.github.io/ligne-de-cote/#suivi) · [Méthode](https://mattikme.github.io/ligne-de-cote/#modele)

## Premier relevé du 15 décembre 2026 à 00 h 53, heure de Paris

- 18 matchs communs aux deux opérateurs, 108 cotes, aucune couverture bénéficiaire. Le filtre de valeur a retenu trois simulations. Le prix proposé sur un site public peut changer. Le rendement ne sera mesurable que lorsque les scores seront connus.
- 1 804 scores de Ligue 1. Sur 738 matchs chronologiquement postérieurs au 1er juillet 2024, le modèle de Poisson obtient un Brier de 0,596. Le score à la pause améliore la prédiction du résultat final (0,479). Pour la seconde période seule, le Brier passe de 0,6465 à 0,6502 avec l’identité du leader, une légère dégradation. Aucune cote en direct n’a servi à estimer un gain.
- Parmi les 198 rencontres à 0–0 à la pause, 153 ont ensuite compté un but ou plus. La cote moyenne sur les succès aurait dû dépasser 198 / 153, soit 1,2941, pour dégager un bénéfice à mise constante. Fréquence descriptive, sans garantie future.
- 359 courses R1C1 et R1C2 exploitables entre janvier et juin 2026, puis 306 autres entre juillet et novembre. Parmi 14 règles, 12 sont déficitaires en validation, une inactive et une positive. Le deuxième favori dont le rapport ne dépasse pas 125 % de celui du premier rapporte 1,20 € sur 68 € fictifs. L’intervalle bootstrap à 95 % du rendement va de −39,4 % à +45,4 %. Rien ne démontre une rentabilité durable.

## Reproduire et contrôler

Python 3.11+ avec base de fuseaux horaires. Depuis la racine du dépôt, exécuter `python3 analyse.py` pour reconstruire `index.html` à partir des données versionnées. La page est autonome. Toute modification d’interface doit être faite dans `dashboard.html`. La version initiale est conservée dans `journal.html` avec le stockage navigateur existant. Ne pas inscrire d’informations sensibles dans ce stockage partagé par origine.

- `python3 football.py` lit les pages publiques de [Betclic](https://www.betclic.fr/football-sfootball/ligue-1-mcdonald-s-c4) et [Unibet](https://www.unibet.fr/paris-football/france/ligue-1-mcdonalds). Il enregistre les cotes, identifiants, heures UTC et empreintes des pages dans releves/. Le rapprochement exige les deux clubs et le même coup d’envoi. Les scores de [Football-Data](https://www.football-data.co.uk/francem.php) sont réduits à la date, aux clubs et aux scores finaux et à la pause. Aucune cote de ce fournisseur n’est importée.
- `python3 analyse.py` après chaque collecte ajoute une archive de prévisions dans previsions/. Conserver les fichiers antérieurs. Le premier relevé de chaque identifiant Betclic fait foi, même si la règle n’a rien retenu. Un score est rapproché par jour français et noms des clubs. Un report ou une correction d’identité demande un contrôle. Les relevés sont ponctuels et les données de l’opérateur peuvent être mises en cache.
- `python3 pmu.py` et `python3 pmu.py --validation` retéléchargent les archives publiques [PMU](https://online.turfinfo.api.pmu.fr/rest/client/7/programme/01072026/R1/C1/rapports-definitifs) et remplacent les fichiers JSONL. Les trois premiers rangs gagnants de référence sont sauvegardés avec heure en millisecondes et paiement définitif en centimes par euro. Les non-partants sont connus après coup. Un rapport placé absent ne compte pas comme un échec.
- `python3 -m http.server 3000 --bind 127.0.0.1`, puis dans un autre terminal `python3 test_ui.py` et `python3 test_journal.py`. Ces tests nécessitent Playwright Python et Chromium dans /usr/bin. Ajouter `--pages` pour vérifier que les octets publics correspondent à la copie testée.
- `historique.py` et `build.py` concernent uniquement l’ancien simulateur de 2025. Les 90 courses de ce simulateur ne font pas partie des deux échantillons de 2026.

## Protocole

Le site détaille les équations et sources. Les matchs du jour de prévision sont exclus de l’apprentissage. Les seuils de 5 points et 5 % sont des hypothèses à éprouver, sans calibration de confiance. Les intervalles de Wilson et de bootstrap sont marginaux. Ni les comparaisons multiples ni les variations temporelles du marché ne sont neutralisées. Le classement des stratégies est exploratoire. Les résultats passés ne justifient pas de miser de l’argent réel.

- [Dixon et Coles, 1997](https://doi.org/10.1111/1467-9876.00065) — Modélisation des scores et prix de marché.
- [Klemp et al., 2021](https://doi.org/10.1038/s41598-021-03157-3) — Valeur prédictive des informations en cours de match.
- [Snowberg et Wolfers, 2010](https://doi.org/10.1086/655844) — Biais favori–outsider.

[Opérateurs agréés par l’ANJ](https://anj.fr/offre-de-jeu-et-marche/operateurs-agrees) · 18+ · [Joueurs Info Service](https://www.joueurs-info-service.fr/) au 09 74 75 13 13.

## Sensibilité au choix du modèle

Le module `modeles.py` compare cinq prévisions sur 738 matchs, à information strictement antérieure à la journée étudiée. Sur le premier relevé, Elo–Davidson (Brier 0,5871) ne confirme aucune des trois sélections de Poisson (0,5960). Le mélange à poids égaux en conserve une. Les résultats du registre initial restent inchangés. Consulter l’onglet Méthode pour les hypothèses. En turf, retirer le meilleur résultat de la seule règle positive fait passer le solde de +1,20 € à −4,50 €.
