# Déploiement du package `faker-reviews`

## Prérequis

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"   # tests, ruff, mypy, build et twine
```

## Première mise en ligne (une seule fois)

1. Vérifier que le nom est libre : <https://pypi.org/project/faker-reviews/> doit répondre 404.
2. Créer le dépôt :

   ```bash
   git init -b main
   git add .
   git status                 # relire la liste des fichiers avant de valider
   git commit -m "Première version de faker-reviews"
   gh repo create arribo44/faker-reviews --public --source . --push
   ```

3. Déclarer le dépôt comme *Trusted Publisher* sur PyPI et TestPyPI (aucun token à stocker) : propriétaire `arribo44`, dépôt `faker-reviews`, workflow `release.yml`, environnement `pypi` ou `testpypi`.

## Vérifier avant de publier

```bash
ruff check . && mypy && pytest
rm -rf dist/ build/ faker_reviews.egg-info/
python -m build
twine check --strict dist/*
```

## Publier une version

1. Mettre à jour `__version__` dans `faker_reviews/__init__.py` (seul endroit où figure la version).
2. Dans `CHANGELOG.md`, renommer `## [Non publié]` en `## [X.Y.Z] - AAAA-MM-JJ`.
3. Essai facultatif sur TestPyPI : *Actions → Release → Run workflow*.
4. Pousser le tag :

   ```bash
   git tag -a vX.Y.Z -m "faker-reviews X.Y.Z"
   git push origin vX.Y.Z
   ```

Le workflow `Release` vérifie que le tag correspond à la version et au changelog, lance les tests, publie sur PyPI, puis crée la release GitHub.

Sans Trusted Publishing, publier à la main avec un token PyPI : `twine upload dist/*`. Ne jamais ajouter ce token au dépôt.
