> Source mise à jour avec cinq restitutions de preuves et deux schémas.
> Les images d'interface 02 et 05 et la confirmation du réseau Kali restent en
> attente. La compilation intégrée fonctionne après réutilisation du cache TeX local.
> Le PDF exporté ancien n'a pas été remplacé ; utiliser la prévisualisation active.

# Rapport MiniBank en LaTeX

Le rapport est rédigé en français et vise **huit pages au total**, présentation,
résumé et références compris. Il comporte des emplacements d'images explicites :
aucun cadre n'est présenté comme une capture déjà obtenue.

## Fichiers

- `rapport-minibank.tex` : source principale, utilisable dans Overleaf.
- `rapport-minibank.pdf` : version compilée avec les emplacements de captures.
- `CAPTURES.md` : liste exacte des captures à produire, avec commandes et cadrage.
- `captures/` : images PNG à ajouter avec les noms attendus.
- `compiler.sh` : compilation locale avec Tectonic ou latexmk/pdflatex.

## Compilation et insertion des captures

Dans ce dossier, lancer `bash compiler.sh`. Avec Overleaf, importer le fichier
`.tex` et le dossier `captures/`, puis sélectionner `rapport-minibank.tex` comme
document principal et pdfLaTeX comme compilateur. Les références sont incluses
dans la source : aucun outil BibTeX n'est nécessaire.

Pour chaque figure, enregistrer la capture dans `captures/` avec le nom indiqué
dans CAPTURES.md, puis recompiler. La source remplace automatiquement le cadre
par l'image si le PNG portant le nom attendu existe ; sinon le placeholder reste
visible. Les hauteurs sont fixes et l'image conserve ses proportions. La liste
ordonnée selon le script de cinq minutes est dans `../docs/screenshots-five-minute.md`.
Recadrer les bordures inutiles pour préserver la lisibilité : une image contenant
un écran entier peut devenir illisible une fois réduite.

Les captures sont ignorées par Git par défaut. Pour partager le rapport ou
l'importer dans Overleaf avec les images, sélectionner explicitement les images
validées. Ne jamais y inclure mots de passe, jetons, cookies ou clés privées.

## À vérifier avant remise

Les nombres de tests et les résultats correspondent aux séances documentées,
pas à une promesse concernant une exécution future. Le scan DevSecOps archivé
affiche 28 tests réussis et 8 ignorés sans intégration ; la séance avec intégration
affichait 33 réussites et 3 tests de base ignorés, contrôlés séparément dans les
conteneurs. Le rapport explique cette distinction.

La référence vulnérable est conceptuelle et le profil AppArmor personnalisé
reste non vérifié en exécution. Ne modifier ces conclusions qu'après avoir
collecté de nouvelles preuves. Le rapport n'invente ni exploitation réussie,
ni performances mesurées, ni capture manquante.

Après ajout des images, vérifier de nouveau les huit pages, la lisibilité des
captures et les légendes. Le script contrôle le nombre de pages si `pdfinfo`
est disponible, mais la relecture visuelle reste nécessaire.
