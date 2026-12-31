# Thème Authentik de la Fédération des étudiants FPMs

Première version de travail pour Authentik **2026.8.2**, disposition centrée.
Le dépôt produit le CSS de la Brand et ses logos. Les parcours, les traductions
natives, les politiques et les secrets restent gérés par l’instance.

## Développement

Python 3.10+ et Make suffisent pour construire les fichiers hors ligne.

- `make build` génère les ressources dans `dist/`, une archive ZIP et son empreinte SHA-256.
- `make test` contrôle les ressources, la séparation de la démo et la reproductibilité.
- `make preview` sert le projet sur la boucle locale. Ouvrir http://127.0.0.1:8765/preview/ puis arrêter avec Ctrl+C.
- `cd dist && sha256sum -c *.sha256` vérifie l’archive.

La démonstration utilise le CSS produit et reproduit une partie du balisage
PatternFly. Ses exemples de connexion et d’inscription ne prennent aucune
saisie. Seule la démo utilise du JavaScript. Les écrans complémentaires et
les comparaisons visuelles de référence relèvent de la phase 4.

Pour les essais de navigation, dans un environnement virtuel Python après construction :

```sh
python -m pip install playwright==1.56.0
python -m playwright install --with-deps chromium firefox webkit
CAPTURE=1 python tests/browser.py
```

La CI exécute ces essais sur quatre largeurs et conserve les captures.
Elle ne contacte aucune instance Authentik et ne déploie rien.

## Personnalisation

Modifier la palette dans `styles/tokens.css` et les règles Authentik dans
`styles/theme.css`. Le bleu #1E3A8A vient du Site Fédé.
Le [blason](https://github.com/Commission-Web-FPMs/site-fede/blob/main/public/favicon.svg)
est celui de la Fédération. Poppins Latin 400, 500 et 600 proviennent de
@fontsource/poppins 5.2.6 sous licence SIL OFL, jointe dans assets/fonts.
Le script incorpore les fontes aux fichiers pour éviter les requêtes tierces.
La version de l’archive est définie dans build.py.

## Essai sur une instance isolée

1. Dans la Brand de test, importer favicon.svg, logo.svg et logo-dark.svg
   dans les champs correspondants. Choisir un fond uni, le titre
   « Fédération des étudiants FPMs » et la langue française par défaut.
2. Copier le contenu de dist/theme.css dans Custom CSS. Utiliser un parcours
   centré. Conserver les liens et actions fournis par les stages.
3. Vérifier les règles de contenu de l’instance pour les polices intégrées.
   Si elles sont bloquées, conserver la police système ou servir les fontes
   sur la même origine. Ne pas assouplir la CSP.
4. Vérifier les deux thèmes, le clavier, les messages d’erreur et le rendu
   mobile sur la version cible avant toute proposition de déploiement.

L’intégration réelle reste à valider en phase 5. Le Shadow DOM peut limiter
les règles PatternFly et Authentik contrôle la position du logo. Les liens
d’aide et d’inscription dépendent de la configuration du parcours.
Les composants internes peuvent changer à chaque mise à jour. Revoir les
[variables de connexion](https://github.com/goauthentik/authentik/blob/version/2026.8.2/web/src/styles/authentik/components/Login/login-tokens.css)
et les [parties exposées](https://github.com/goauthentik/authentik/blob/version/2026.8.2/web/src/flow/FlowExecutor.ts)
avant de changer de version. La sélection de l’archive et le retour à une
version précédente resteront du ressort de k8s-cluster en phase 6.
