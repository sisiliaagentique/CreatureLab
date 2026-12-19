# CreatureLab — Progression

## État actuel

- Phase 0 en cours. Moteur et visualisation testés séparément.
- Dernier commit de développement local avant documentation : `95a4943`. La publication web peut regrouper les commits locaux.
- Plateforme testée : Windows x64, build 26300. Aucune validation sur poste vierge.
- Blocages locaux : index Cargo inaccessible, cible Rust GNU uniquement, absence de MSVC. Validation native confiée à la CI.

## Fonctionnalités

| Fonction | Statut | Preuve / test | Plateforme |
|---|---|---|---|
| MuJoCo headless | Vérifié | 5 tests physiques, dont pose, stabilité et répétabilité | Windows x64 |
| IPC desktop ↔ moteur | Partiel | 3 tests de protocole et test Rust avec exécutable embarquable. WebView à vérifier | Windows x64 |
| Visualisation 3D | Vérifiée sur capture | 401 poses, pause, pas suivant, remise à zéro dans Brave | Windows x64 |
| Évolution du contrôleur | Phase 1 | — | — |
| Évolution morphologique | Phase 2 | — | — |
| Éditeur | Phase 3 | — | — |
| Obstacles et survie | Phase 4 | — | — |
| Replays et portabilité | Phase 5 | Capture de diagnostic uniquement | — |
| Builds Windows/macOS | À valider | Workflow natif et scripts fournis | — |
| Distribution publique signée | Phase 6 | — | — |

## Sessions

### 2026-12-19 — Session 1

- Objectif : valider une chaîne de simulation, de transport et de rendu.
- Audit : dossier vierge, Git 2.54.0, Python 3.12.10, Node 24.19.0 et Rust 1.96.0 GNU.
- Changements : modèle K-01, contrôleur périodique borné, protocole local, application Tauri, visualiseur et capture portable. Démarrage sans CUDA.
- Fichiers modifiés : `engine/`, `apps/desktop/`, `scripts/`, documentation et workflow natif.
- Commandes exécutées : `python -m unittest discover -s tests -v` depuis engine, `npm run build` et `npm test` depuis apps/desktop, puis `python scripts/capture.py`, `python scripts/freeze.py` et `python scripts/test_bridge.py` depuis la racine.
- Résultats : 8/8 tests Python, 2/2 tests Vitest, compilation TypeScript et Vite réussie. Binaire PyInstaller de 26 053 466 octets. Vérification du cycle de vie du binaire par le test de sous-processus. Test Rust réussi sur le même binaire avec une demande de diagnostic et un pas.
- Mesures réelles : dans Brave, le bouton d'avance passe de 2,500 s à 2,520 s, la remise à zéro revient à 0,000 s. Le rendu affiche le quadrupède et ses quatre paires d'angles.
- Problèmes connus : amplitude élevée susceptible de renverser K-01. Le paquet JS de rendu dépasse le seuil d'avertissement de Vite (712 ko avant compression). `cargo check` bloqué par l'accès à index.crates.io. Les dépendances locales disponibles pour l'essai partiel sont NumPy 2.5.4 et PyInstaller 6.22.3. La recette portable vise NumPy 2.2.6 et PyInstaller 6.16.0 avec MuJoCo 3.3.7. Le test local hors ligne n'installe pas les dépendances graphiques Python inutilisées. Aucun verrou Cargo ou Python transitif généré localement.
- Prochaine action : vérifier les résultats de la matrice native, lancer les paquets sur des machines propres et vérifier la fermeture du processus moteur avant la phase 1.

## Décisions d’architecture

- [ADR-001](ADR/001-engine.md) — processus physique local et échantillonnage des poses.

## Benchmarks

Un essai sous Windows AMD64, 12 processeurs logiques, Python 3.12.10, NumPy 2.5.4,
MuJoCo 3.3.7. Commande `python -m creaturelab --benchmark` depuis engine.
Après 500 pas d'échauffement et remise à zéro, 10 000 pas de 2 ms ont pris
0,102411 s, soit environ 97 646 pas/s. Commande à 50 Hz, amplitude 0,55,
un seul corps, sans affichage ni transport. Pas de hasard dans ce scénario.
Aucun débit de génération, taux de rendu, pic de RAM ou gain d'apprentissage n'en est déduit.
