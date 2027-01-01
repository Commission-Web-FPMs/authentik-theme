# Thème Authentik de la Fédération des étudiants FPMs

Cible **Authentik 2026.8.2**, disposition centrée. Le ZIP contient le CSS de la
Brand, deux variantes du logo, le favicon, la licence de la police et deux
modèles HTML pour le stage Email. Aucun JavaScript, formulaire ou flux
d’authentification n’est livré.

## Construire le thème

Avec Python 3.10+ et Make, sans téléchargement :

```sh
make test
cd dist
sha256sum -c authentik-theme-0.2.1.zip.sha256
```

`make build` reconstruit uniquement les fichiers. Le numéro de version se
trouve dans `build.py`. L’archive est reproductible. Elle ne s’importe pas
directement comme une configuration Authentik.

## Installer dans une Brand de test

1. Dans **Personnalisation → Fichiers**, placer les trois SVG dans le dossier
   `fpms/` en conservant leurs noms.
2. Dans **Système → Marques**, modifier la Brand de test avec les valeurs
   ci-dessous. Coller le contenu de `theme.css` dans **Custom CSS**.
3. Pour le français par défaut, définir `settings.locale` à `fr` dans les
   attributs sans écraser les autres préférences. Laisser le thème automatique.
4. Vérifier le formulaire de connexion puis le portail en clair et sombre.
   Authentik résout le marqueur de thème du logo selon la préférence active.

| Paramètre | Valeur |
| --- | --- |
| Titre | Fédération des étudiants FPMs |
| Logo | `fpms/logo-%(theme)s.svg` |
| Favicon | `fpms/favicon.svg` |

Les parcours déterminent les boutons visibles, les méthodes autorisées,
les textes et les liens d’aide. Le CSS conserve les validations natives.
Certaines zones internes des composants restent isolées par le Shadow DOM.
Le thème ne configure aucune nouvelle méthode de connexion.

## Emails

Le fichier `emails/fr.json` fournit les textes et `emails/message.html` la
structure. Après construction, monter le dossier `dist/email` en lecture seule
sous `/templates/email/fpms` sur le serveur et le worker. Sélectionner dans
chaque stage Email le modèle correspondant.

- `email/fpms/fpms_account_confirmation.html` pour la confirmation d'adresse.
- `email/fpms/fpms_password_reset.html` pour la réinitialisation.

Le lien provient uniquement de la variable Django `{{ url }}` fournie par
Authentik. L’objet et la durée de validité se configurent dans le stage.
Les modèles sont en français et utilisent des polices système en messagerie.

## Tester sur le véritable formulaire

Prérequis supplémentaires pour les essais locaux : Docker Compose v2,
OpenSSL, Python et Playwright dans un environnement virtuel. Utiliser une
base jetable, sans donnée ni identifiant de production.

```sh
python -m pip install playwright==1.56.0
python -m playwright install --with-deps chromium firefox webkit
tests/authentik/local.sh start
tests/authentik/local.sh apply
python tests/browser.py
tests/authentik/local.sh stop
```

Le projet Docker Compose `fpms-theme-test` est isolé. Le formulaire est
accessible sur http://127.0.0.1:19000/if/flow/default-authentication-flow/
entre `apply` et `stop`. La base PostgreSQL réside en mémoire. L’arrêt efface
ses données. La configuration de test ne doit jamais être utilisée en production.
Les captures dans `dist/` sont exclues du ZIP. Le script ne soumet aucun
identifiant. Les tests de parcours authentifiés restent à effectuer.

## Maintenance

La palette et les espacements se trouvent dans `styles/tokens.css`, les
règles natives dans `styles/theme.css`. Le bleu #1E3A8A et le
[blason](https://github.com/Commission-Web-FPMs/site-fede/blob/main/public/favicon.svg)
viennent du Site Fédé. Poppins Latin 400, 500 et 600 proviennent de
@fontsource/poppins 5.2.6 sous SIL OFL. Les fontes sont intégrées localement.
Si la CSP refuse ces fontes, privilégier un hébergement de même origine
sans assouplir la politique.

Avant toute montée de version, actualiser la cible dans le fichier Compose et
`tests/upstream.py`, puis exécuter `python tests/upstream.py` pour vérifier
les points de personnalisation dans les sources officielles. Refaire les
essais navigateur et vérifier les captures. La CI dépose les archives
et les captures dans GitHub Actions sans modifier de cluster. La sélection
d’une version ou le retour à l’archive précédente relève de k8s-cluster.

## Résultat attendu et limites

La [configuration de connexion](https://github.com/Commission-Web-FPMs/k8s-cluster/blob/main/docs/authentik/connexion.md)
définit le titre français, l’aide commune et les méthodes de connexion.
Les tests CSS conservent le titre natif et utilisent une destination d’aide
fictive. Avec un lien et la signature Authentik, la version 0.2.1 empile
les deux éléments et réserve toute la largeur au lien sur téléphone.
Les autres configurations du pied de page conservent leur disposition.
La variable de couleur primaire reste bleu foncé dans les deux modes car
le composant de soumission natif impose un texte clair.

Si la variable AXE pointe vers axe-core 4.10.3, les tests navigateur
contrôlent les contrastes, les noms de boutons et les libellés de champs.
Trois champs auxiliaires sans libellé créés par
[IdentificationStage](https://github.com/goauthentik/authentik/blob/version/2026.8.2/web/src/flow/stages/identification/IdentificationStage.ts)
pour la saisie automatique sont signalés en sortie sans bloquer la CI.
Le thème CSS ne peut pas ajouter leurs libellés accessibles.
Ces vérifications ne constituent pas une certification WCAG.
