# Changelog

Toutes les évolutions notables de `faker-reviews` sont documentées dans ce fichier.

Le format s'inspire de [Keep a Changelog](https://keepachangelog.com/fr-FR/1.1.0/) et les versions suivent [Semantic Versioning](https://semver.org/lang/fr/).

## [0.1.0] - 2026-12-29

### Ajouté

- **Avis de jeux vidéo, de films et de livres, en `fr_FR` et `en_US`** : `review()`, `game_review()`, `movie_review()` et `book_review()` renvoient un avis dont la note, le titre et le texte se correspondent, avec le nom du jeu, l'auteur, la date, l'achat vérifié et les votes utiles. Options : `rating`, `length`, `subject` et `genre` (six genres par thème).
- **Avis de séries, en `fr_FR` et `en_US`** : `series_review()`, avec huit genres (policier, sitcom, drame, fantasy, science-fiction, historique, téléréalité, animation) et toutes les longueurs. Thèmes propres aux séries : saisons, épisodes, attente de la suite, soirées marathon, publicités.
- **Avis d'habits et de chaussures, en `fr_FR` et `en_US`** : `clothing_review()`, avec six genres (haut, robe ou jupe, pantalon, manteau ou veste, chaussures, accessoires) et toutes les longueurs.
- **Avis de produits de beauté, en `fr_FR` et `en_US`** : `beauty_review()`, avec six genres (soin de la peau, maquillage, soin des cheveux, parfum, ongles, appareil) et toutes les longueurs.
- **Avis de meubles, en `fr_FR` et `en_US`** : `furniture_review()`, avec six genres (canapé ou fauteuil, chaise, lit, table ou bureau, rangement, matelas) et toutes les longueurs.
- **Avis d'épicerie, en `fr_FR` et `en_US`** : `grocery_review()`, avec six genres (café en grains ou moulu, thé et infusions, à grignoter, douceurs, placard, épices) et toutes les longueurs.
- **Avis d'applications mobiles, en `fr_FR` et `en_US`** : `app_review()`, avec six genres (petit jeu, organisation, photo, santé, messagerie, apprentissage) et toutes les longueurs.
- **Avis de jouets, en `fr_FR` et `en_US`** : `toy_review()`, avec six genres (peluche, construction, jeu de société, figurine ou poupée, véhicule, plein air) et toutes les longueurs.
- **Avis de matériel de sport, en `fr_FR` et `en_US`** : `sport_review()`, avec six genres (musculation et yoga, camping, vélo, sports de raquette, sports nautiques, sports collectifs) et toutes les longueurs.
- **Avis d'accessoires auto, en `fr_FR` et `en_US`** : `car_review()`, avec six genres (pneus et roues, éclairage, entretien, habitacle, pièce détachée, gadget) et toutes les longueurs.
- **Avis de fournitures de bureau, en `fr_FR` et `en_US`** : `office_review()`, avec six genres (stylos et feutres, papier et carnets, imprimante, classement, sac et trousse, colle et étiquettes) et toutes les longueurs.
- **Avis d'outils, en `fr_FR` et `en_US`** : `tool_review()`, avec six genres (outil à main, outil électrique, mesure, jardin, quincaillerie, lampe) et toutes les longueurs.
- **Avis de logiciels, en `fr_FR` et `en_US`** : `software_review()`, avec six genres (sécurité, comptabilité, création, bureautique, système, éducatif) et toutes les longueurs.
- **Avis de compagnies aériennes, en `fr_FR` et `en_US`** : `airline_review()`, avec six genres (à bas prix, nationale, régionale, long-courrier, vacances et charters, haut de gamme) et toutes les longueurs.
- **Avis de cours en ligne, en `fr_FR` et `en_US`** : `course_review()`, avec six genres (programmation, données et statistiques, gestion et commerce, langues, arts et création, bien-être) et toutes les longueurs.
- **Avis d'employés par leur manager, en `fr_FR` et `en_US`** : `employee_review()`, avec six genres (commercial, développement, service client, comptabilité et finances, logistique, marketing) et toutes les longueurs. L'auteur est un manager au nom complet, sans achat vérifié ni vote utile, et les phrases ne supposent pas le genre de l'employé.
- **Avis de services publics, en `fr_FR` et `en_US`** : `public_service_review()`, avec six genres (papiers d'identité, retraite, impôts, allocations, santé, consulat) et toutes les longueurs. Jamais d'achat vérifié, puisque rien n'est acheté.
- **Avis de support téléphonique, en `fr_FR` et `en_US`** : `phone_support_review()`, avec six genres (télécom, banque, assurance, énergie, livraison, informatique) et toutes les longueurs.
- **Avis d'électronique, en `fr_FR` et `en_US`** : `electronics_review()`, avec six genres (casque, enceinte, ordinateur portable, appareil photo, écran, accessoires) et toutes les longueurs.
- **Avis d'instruments de musique, en `fr_FR` et `en_US`** : `instrument_review()`, avec huit genres (guitare, ukulélé, clavier, batterie, vent, violon, audio, accessoires) et toutes les longueurs. Thèmes : son, fabrication, prix, accord, réglages, solidité, livraison, voisins.
- **Avis de musique, en `fr_FR` et `en_US`** : `music_review()` donne des avis d'albums, avec huit genres (rock, metal, pop, hip-hop, électro, jazz, classique, folk) et toutes les longueurs. Thèmes : voix, paroles, mélodies, production, souvenirs, concerts, pochette, livraison.
- **Avis de restaurants, en `fr_FR` et `en_US`** : `restaurant_review()`, avec huit genres (italien, indien, japonais, français, bistrot, burgers, café, bar), plus de 2 000 noms inventés par langue et toutes les longueurs, avis détaillés compris.
- **Avis de whiskies, en `fr_FR` et `en_US`** : `whisky_review()`, avec six genres (tourbé, fût de sherry, léger, bourbon, japonais, blend) et toutes les longueurs.
- **Avis d'hôtels, en `fr_FR` et `en_US`** : `hotel_review()`, avec six genres (en ville, bord de mer, montagne, maison d'hôtes, petit budget, palace) et toutes les longueurs.
- **Avis de vins, en `fr_FR` et `en_US`** : `wine_review()`, avec cinq genres (rouge, blanc, rosé, effervescent, liquoreux) et toutes les longueurs.
- **Avis de jeux plus proches des vrais** : multijoueur, enfants et cadeaux, livraison et occasion, serveurs et installation, extensions, assistance et remboursement, avec des titres et des avis courts plus ordinaires.
- **Livres : quatre genres de plus**, livres pour enfants, livres de cuisine, développement personnel et biographies, chacun avec ses propres thèmes. Pour tous les livres : séries, version audio et liseuse, livraison et occasion, cours et études.
- **Films : quatre genres de plus**, action, romance, historique et documentaire, chacun avec ses propres thèmes. Pour tous les films : soirée à la maison et lecture vidéo, prix de la location, enfants, son et sous-titres, suites et remakes, adaptations de livres.
- **Textes variés** : plusieurs structures d'avis (avec ou sans accroche, listes « les plus / les moins »…) et des variantes à l'intérieur des phrases. Sur un lot de 50 avis d'un même thème, aucune phrase identique en moyenne.
- **Lots d'avis** : `reviews(n)` renvoie des avis aux textes tous différents, en tirant d'abord les phrases les moins utilisées.
- **Avis détaillés** : `length="detailed"` donne des avis de 100 à 200 mots en plusieurs paragraphes (contexte, histoire, points forts et faibles, conclusion), pour tous les thèmes, en `en_US` comme en `fr_FR`. Phrases plus variées : questions, parenthèses, notes chiffrées, nuances ; de nouveaux sujets (comparaisons, souvenirs, attentes, crédibilité, ambiance…).
- `tools/check_originality.py` vérifie qu'aucune phrase anglaise ne partage 8 mots de suite avec de vrais avis gardés en local (`.txt`, `.csv`, `.tsv`, `.json`, `.jsonl`), et `tools/analyze_reviews.py` en donne les statistiques avant d'écrire un nouveau thème.
- **Gros volumes** : `iter_reviews(n)` donne les avis un par un, et `faker_reviews.export.write_file()` les écrit au fur et à mesure en CSV, JSON ou JSON Lines.
- **Plusieurs locales** : `ReviewProvider.register(fake)`. Les variantes régionales prennent les textes de leur langue, les autres locales sont refusées.
- **Valeurs possibles** : `all_topics()`, `all_genres()`, `all_lengths()` et `all_subjects()`.
- **Ligne de commande** : `python -m faker_reviews` (ou `faker-reviews`) affiche des avis en texte, JSON, JSON Lines ou CSV (`--format`), les écrit dans un fichier (`-o avis.csv`), et `--list` donne les valeurs possibles.
- **Playground** (`playground/app.py`) : page web locale qui montre les avis en cartes, en JSON, en CSV et le code Python équivalent. Un onglet « Export de données » produit des fichiers CSV, JSON ou JSON Lines jusqu'à un million d'avis, avec aperçu et estimation de la taille et de la durée. L'interface est en français ou en anglais (bouton FR / EN en haut à droite), indépendamment de la langue des avis.
- `examples/make_samples.py` génère 50 avis de chaque thème à relire.
