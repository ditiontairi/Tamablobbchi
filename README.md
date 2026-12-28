# Tamablobbchi

## Présentation du projet "Trophée NSI"
Auteurs: Karl Vang (@Kiruuuto), Dition Tairi (@dxtionn), Timéo Fourrier (@timeo.fourrier24)

### Simulation d’un "blob" numérique émergent

Le projet consiste à développer une simulation interactive d’un **blob numérique**, inspiré du comportement de l’organisme biologique [_Physarum polycephalum_](https://fr.wikipedia.org/wiki/Physarum_polycephalum).

Le blob est modélisé comme une masse amorphe visco-élastique capable de se propager progressivement dans une grille. L’objectif est d’étudier un phénomène d’émergence où un comportement global complexe peut apparaître à partir de règles locales simples.

La simulation s’inscrit dans une démarche de modélisation informatique du vivant artificiel, en cherchant à reproduire un mouvement de croissance proche d’un organisme unicellulaire sans utiliser de trajectoire déterministe classique.

---

## Objectifs du projet

- Concevoir une simulation visuelle d’un organisme artificiel simple

- Développer une interaction utilisateur en temps réel

- Utiliser le GPU pour accélérer le rendu via la bibliothèque Python **Taichi**


## Bibliothèques utilisées

- Taichi (accélération matérielle + GUI)

- Numpy (calculs)

- Noise (obstacles avec du bruit Perlin)

## Ressources:

Pour la formule comportementale du Physarum polycephalum, nous nous baserons sur [cet article](https://pmc.ncbi.nlm.nih.gov/articles/PMC3984829/) de la National Library of Medicine, National Center for Biotechnology Information, fournissant un modèle comportemental d'un blob.
