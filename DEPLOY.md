# 📦 Déploiement du package `faker-reviews`

*Construire, tester et publier sur GitHub, TestPyPI et PyPI. C'est GitHub Actions qui publie : aucun token n'est stocké, ni dans le dépôt ni sur la machine.*

| Action | Ce qu'elle déclenche |
|--------|----------------------|
| Pousser sur `main` | Workflow `CI` : style, types, tests (Python 3.10 à 3.14, Linux et Windows), construction du package |
| Lancer `Release` à la main | Tests, puis publication sur **TestPyPI** (essai) |
| Pousser un tag `vX.Y.Z` | Tests, puis publication **définitive** sur **PyPI** et release GitHub |

> ⚠️ Une version publiée sur PyPI ne peut être ni remplacée ni renvoyée, même après suppression. Toujours passer par TestPyPI avant de pousser le tag.

---

## 📝 Résumé d'une publication

Une fois la mise en place faite (section suivante), et après avoir changé la version et le changelog :

```bash
# 1. Vérifier
ruff check . && ruff format --check . && mypy && pytest

# 2. Commiter et pousser
git add CHANGELOG.md faker_reviews/__init__.py
git commit -m "chore: prépare la version X.Y.Z"
git push origin main

# 3. Essayer sur TestPyPI
gh workflow run release.yml --ref main
gh run list --workflow release.yml -L 1    # donne l'identifiant
gh run watch <identifiant> --exit-status

# 4. Publier sur PyPI, seulement si l'essai a réussi
git tag -a vX.Y.Z -m "faker-reviews X.Y.Z"
git push origin vX.Y.Z
```

---

## ⚙️ Mise en place (une seule fois)

### 1. Installer les outils

```bash
python -m venv .venv
source .venv/bin/activate      # Windows : .\.venv\Scripts\activate
pip install -e ".[dev]"        # tests, ruff, mypy, build et twine
gh auth login                  # GitHub CLI, pour suivre les workflows
```

Vérifier l'installation :

```bash
faker-reviews --version
faker-reviews -n 3
```

### 2. Déclarer le dépôt sur PyPI et TestPyPI

Le *Trusted Publishing* permet à GitHub de publier sans token. Les deux sites ont des **comptes séparés**, il faut donc une déclaration sur chacun (adresse e-mail vérifiée et double authentification activées).

| Champ | [TestPyPI](https://test.pypi.org/manage/account/publishing/) | [PyPI](https://pypi.org/manage/account/publishing/) |
|-------|----------|------|
| Nom du projet | `faker-reviews` | `faker-reviews` |
| Propriétaire | `arribo44` | `arribo44` |
| Dépôt | `faker-reviews` | `faker-reviews` |
| Workflow | `release.yml` | `release.yml` |
| Environnement | `testpypi` | `pypi` |

Tant que le projet n'existe pas sur le site, c'est un « pending publisher » : la première publication crée le projet.

---

## 🧪 Tests

```bash
pytest                                              # tout (plusieurs minutes)
pytest tests/test_content.py tests/test_playground.py   # quelques secondes
pytest -k "public_service"                          # un seul thème
pytest --cov=faker_reviews --cov-report=term        # avec la couverture
```

Style et types, comme dans la CI :

```bash
ruff check .
ruff format --check .
mypy
```

Le plus long est `tests/test_reviews.py`, qui essaie toutes les combinaisons de thème, genre, note et longueur. Après avoir ajouté un thème, le lancer en entier avant de pousser.

---

## 🏗️ Construire le package en local

Facultatif, car le workflow le fait aussi, mais utile pour voir une erreur plus tôt :

```bash
rm -rf dist/ build/ faker_reviews.egg-info/
python -m build
twine check --strict dist/*
ls -l dist/
# → faker_reviews-X.Y.Z.tar.gz (source)
# → faker_reviews-X.Y.Z-py3-none-any.whl (wheel)
```

---

## 🚀 Publier une version

### 1. Choisir le numéro

| Changement | Exemple |
|------------|---------|
| Correction | `0.1.0` → `0.1.1` |
| Nouveau thème, nouvelle option ou nouvelle langue | `0.1.0` → `0.2.0` |
| API stable, ou rupture de compatibilité ensuite | `0.9.0` → `1.0.0` |

### 2. Préparer les fichiers

1. `faker_reviews/__init__.py` : mettre à jour `__version__`, seul endroit où figure la version.
2. `CHANGELOG.md` : renommer `## [Non publié]` en `## [X.Y.Z] - AAAA-MM-JJ`. Cette section devient le texte de la release GitHub.
3. `README.md` : le relire, car il devient la page du projet sur PyPI.

Puis commiter, pousser, et attendre que la CI soit verte :

```bash
git status                     # relire la liste avant d'ajouter
git add CHANGELOG.md README.md faker_reviews/__init__.py
git commit -m "chore: prépare la version X.Y.Z"
git push origin main
gh run list -L 3
```

### 3. Essayer sur TestPyPI

```bash
gh workflow run release.yml --ref main
gh run list --workflow release.yml -L 1
gh run watch <identifiant> --exit-status
```

Ou sur GitHub : *Actions → Release → Run workflow*.

Installer ensuite le package publié dans un environnement neuf, hors du dépôt. Faker vient du vrai PyPI, et `--no-deps` évite de prendre d'autres packages sur TestPyPI :

```bash
cd "$(mktemp -d)"
python -m venv venv
venv/bin/pip install "faker>=20.0.0"
venv/bin/pip install --no-deps --index-url https://test.pypi.org/simple/ faker-reviews==X.Y.Z
venv/bin/faker-reviews -n 3
```

Un second essai avec le même numéro ne remplace pas les fichiers déjà envoyés : TestPyPI garde les premiers.

### 4. Pousser le tag

```bash
git tag -a vX.Y.Z -m "faker-reviews X.Y.Z"
git push origin vX.Y.Z
```

Le workflow `Release` vérifie que le tag correspond à la version et au changelog, relance les tests, publie sur PyPI, puis crée la release GitHub avec les fichiers.

### 5. Ouvrir la version suivante

Remettre une section vide en haut de `CHANGELOG.md` :

```markdown
## [Non publié]
```

---

## ✅ Vérifications après la publication

- [Page PyPI](https://pypi.org/project/faker-reviews/) : numéro de version et README bien affichés.
- [Releases GitHub](https://github.com/arribo44/faker-reviews/releases) : notes et deux fichiers joints.

Puis dans un environnement neuf :

```bash
cd "$(mktemp -d)"
python -m venv venv
venv/bin/pip install faker-reviews==X.Y.Z
venv/bin/python - <<'EOF'
from faker import Faker
from faker_reviews import ReviewProvider

for locale in ReviewProvider.SUPPORTED_LOCALES:
    fake = Faker(locale)
    fake.add_provider(ReviewProvider)
    review = fake.review()
    print(f"{locale} : {len(fake.all_topics())} thèmes")
    print(f"  {review['subject']} ({review['rating']}/5) : {review['title']}")
EOF
```

---

## ❌ Dépannage

### `invalid-publisher` pendant la publication

Le site ne trouve pas de déclaration correspondant au dépôt. Vérifier le [tableau](#2-déclarer-le-dépôt-sur-pypi-et-testpypi) champ par champ : le plus souvent, la déclaration a été faite sur l'autre site, ou l'environnement est vide ou inversé (`pypi` au lieu de `testpypi`). Une fois corrigé, relancer seulement l'étape en échec :

```bash
gh run rerun <identifiant> --failed
```

### `Tag … does not match the package version` ou `CHANGELOG.md has no … section`

Rien n'a été publié. Corriger `__version__` ou le changelog, commiter, pousser, puis replacer le tag :

```bash
git tag -d vX.Y.Z
git push origin --delete vX.Y.Z
git tag -a vX.Y.Z -m "faker-reviews X.Y.Z"
git push origin vX.Y.Z
```

Ne jamais déplacer le tag d'une version déjà publiée sur PyPI.

### `File already exists` sur PyPI

Ce numéro est déjà publié : en prendre un nouveau.

### Une version publiée est défectueuse

La retirer avec *Manage → Releases → Options → Yank* sur PyPI : `pip` ne la choisira plus, sauf si on demande ce numéro exact. Publier ensuite une correction.

### `pip` ne trouve pas la nouvelle version

Attendre quelques minutes, puis réessayer avec `pip install --no-cache-dir faker-reviews==X.Y.Z`.

### GitHub Actions est indisponible

Publier à la main, avec un token [PyPI](https://pypi.org/manage/account/token/) limité au projet :

```bash
twine upload --repository testpypi dist/*   # essai
twine upload dist/*                         # définitif
```

`twine` demande le token, ou le lit dans `~/.pypirc`. Ne jamais ajouter ce token au dépôt.

---

## 📌 Commandes utiles

| Action | Commande |
|--------|----------|
| Suivre les workflows | `gh run list -L 5` |
| Lire l'erreur d'un workflow | `gh run view <identifiant> --log-failed` |
| Voir une release | `gh release view vX.Y.Z` |
| Lister les tags | `git tag -n` |
| Version installée | `faker-reviews --version` |
| Versions publiées | `pip index versions faker-reviews` |
| Vérifier les dépendances | `pip check` |
