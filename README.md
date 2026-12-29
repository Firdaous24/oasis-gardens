# Oasis Gardens

Site vitrine responsive que j'ai conçu et développé pour **Oasis Gardens**, une entreprise d'aménagement de jardins à Dubaï… qui n'existe pas. C'est un projet de démonstration : le nom, les avis clients, les chiffres et les coordonnées sont fictifs, les boutons d'appel et WhatsApp ouvrent un aperçu, et les formulaires n'envoient rien.

Site en ligne : https://firdaous24.github.io/oasis-gardens/

![Page d'accueil sur ordinateur et sur mobile](docs/capture-accueil.jpg)

## Pages

Le site compte 22 pages :

- **Accueil** : vidéo en arrière-plan, présentation, services, galerie de projets, avis, zones desservies, aperçu de la FAQ
- **À propos**
- **Services** et une page par service : conception de jardin, plantation, irrigation goutte-à-goutte, entretien, jardins de terrasse, éclairage extérieur
- **FAQ**
- **Blog** et 6 articles de conseils
- **Demande de devis** et **Contact**
- **Confidentialité**, **Conditions** et une page **404**

## Fonctionnalités

- Mise en page responsive (mobile, tablette, ordinateur), menu mobile et barre d'actions en bas de l'écran sur téléphone
- En-tête fixe, barre de progression du défilement, bouton de retour en haut
- Vidéo d'accueil chargée seulement sur grand écran, jamais quand le visiteur a demandé à réduire les animations
- Apparitions au défilement, compteurs animés, carrousel d'avis, FAQ en accordéon, galerie avec agrandissement des images
- Formulaires de devis et de contact avec vérification de chaque champ et messages d'erreur accessibles (en mode aperçu, rien n'est envoyé)
- Images responsives en WebP (de 480 à 1600 px, `srcset`, chargement différé)
- Bases du référencement : balises Open Graph, données structurées JSON-LD, `sitemap.xml`, `robots.txt` (le site reste en `noindex` tant que c'est une démo)
- Aucun cookie, aucun outil de suivi, aucune ressource externe : les polices, icônes, photos et la vidéo sont servies depuis le dépôt

## Technologies

- HTML5, CSS3 (variables CSS, Grid, Flexbox, media queries) et JavaScript natif, sans framework ni bibliothèque
- Python 3, bibliothèque standard uniquement, pour générer les pages avec `build.py`
- Polices auto-hébergées (Space Grotesk et Inter) et icônes Font Awesome Free intégrées en SVG

## Ouvrir le site en local

Il n'y a rien à installer. Après avoir cloné ou téléchargé le dépôt, depuis le dossier du projet, avec Python :

```bash
python -m http.server 8000 --bind 127.0.0.1
```

Puis ouvrir <http://127.0.0.1:8000/>. On peut aussi ouvrir `index.html` directement dans le navigateur, mais un petit serveur local est préférable pour voir la vidéo et tester la page 404.

## Modifier le contenu

Les fichiers `.html` sont générés par `build.py`, je ne les modifie donc pas à la main. Les textes (services, articles, FAQ, avis) et les réglages se trouvent dans ce script :

```bash
python build.py
```

Je le relance après chaque modification de `build.py`, `style.css` ou `app.js` : les pages appellent la feuille de style et le script avec une empreinte de leur contenu, ce qui évite qu'un navigateur garde une ancienne version en cache.

Les principaux réglages sont en haut de `build.py` :

| Réglage | Rôle |
|---|---|
| `PHONE`, `WHATSAPP`, `EMAIL` | Coordonnées. À `None`, les boutons ouvrent un aperçu sur la page Contact |
| `FORMS` | `None` : formulaires en aperçu. `'netlify'` : envoi via Netlify Forms |
| `DEMO` | Garde le `noindex` et les mentions « concept project » |
| `SITE_URL`, `SITE_ROOT` | Adresse publique du site (liens absolus, sitemap) et dossier de publication |

## Structure du projet

| Chemin | Contenu |
|---|---|
| `build.py` | Contenu et gabarits de toutes les pages |
| `style.css` | Variables de design en tête de fichier, puis composants, animations et points de rupture |
| `app.js` | Menu, animations, carrousel, FAQ, formulaires, galerie, chargement de la vidéo |
| `assets/media/`, `assets/video/` | Photos et vidéo |
| `assets/fonts/`, `assets/icons/` | Polices (avec leurs licences) et icônes SVG |
| `netlify.toml`, `vercel.json`, `.nojekyll` | Configuration pour Netlify, Vercel et GitHub Pages |

## Mise en ligne

Le site est statique et tous les liens internes sont relatifs : il peut être publié tel quel sur GitHub Pages, Netlify ou Vercel.

Il est publié avec GitHub Pages depuis la branche `main`. Comme l'adresse est dans un sous-dossier (`/oasis-gardens/`), je génère les pages avec ces deux variables, pour que la page 404 trouve sa feuille de style à n'importe quelle profondeur et que l'adresse canonique, le sitemap et l'image d'aperçu utilisent la bonne adresse :

```bash
SITE_ROOT=/oasis-gardens/ SITE_URL=https://firdaous24.github.io/oasis-gardens/ python build.py
```

Sous Windows PowerShell : `$env:SITE_ROOT="/oasis-gardens/"; $env:SITE_URL="https://firdaous24.github.io/oasis-gardens/"; python build.py`. Dans Git Bash, ajouter `MSYS_NO_PATHCONV=1` devant la commande, sinon `/oasis-gardens/` est transformé en chemin Windows.

## Crédits

Les photos viennent d'Unsplash, la vidéo de l'accueil de Pexels et l'image de la section services de Mixkit : ce sont des médias libres utilisés selon leurs licences. Les polices sont sous licence SIL OFL 1.1 et les icônes Font Awesome Free sous CC BY 4.0. La liste complète des sources, des auteurs et des licences se trouve dans [CREDITS.md](CREDITS.md).
