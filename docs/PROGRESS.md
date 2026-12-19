# CreatureLab — Progression

## État actuel

- Phase 0 avancée. Application native lancée sous Windows. Les installations propres et les fenêtres macOS restent à valider.
- Dernier commit de développement local avant documentation : `95a4943`. La publication web peut regrouper les commits locaux.
- Windows x64 build 26300 en local, Windows Server 2025 x64 et macOS 15 arm64 et Intel en CI.
- Blocages locaux : index Cargo inaccessible, cible Rust GNU uniquement, absence de MSVC. Validation native confiée à la CI.

## Fonctionnalités

| Fonction | Statut | Preuve / test | Plateforme |
|---|---|---|---|
| MuJoCo headless | Vérifié | 5 tests physiques, dont pose, stabilité et répétabilité | Windows x64 |
| IPC desktop ↔ moteur | Vérifié sous Windows | 3 tests de protocole, test Rust et fenêtre Tauri issue du paquet | Windows x64 |
| Visualisation 3D | Vérifiée | 401 poses dans Brave et simulation en direct dans Tauri | Windows x64 |
| Évolution du contrôleur | Phase 1 | — | — |
| Évolution morphologique | Phase 2 | — | — |
| Éditeur | Phase 3 | — | — |
| Obstacles et survie | Phase 4 | — | — |
| Replays et portabilité | Phase 5 | Capture de diagnostic uniquement | — |
| Builds Windows/macOS | Compilés | [CI #1](https://github.com/sisiliaagentique/CreatureLab/actions/runs/50531666024) | Windows et deux architectures Mac |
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
- Publication : 47 fichiers du commit public [adccf45](https://github.com/sisiliaagentique/CreatureLab/commit/adccf45ddfed86cd6716e08d2a5e4e9d3aadbc28) comparés octet par octet avec l'export local. Le dépôt a été publié par répertoire depuis le site GitHub. Les historiques public et local sont distincts.
- [CI native du 19 décembre](https://github.com/sisiliaagentique/CreatureLab/actions/runs/50531666024) : Ruff, 8 tests Python, 2 tests Vitest, compilation du frontend, validation du processus PyInstaller, 1 test Rust et compilation Tauri réussis sur les trois cibles. Artefacts de test temporaires, sans signature de distribution.
- Contrôle du paquet Windows : empreinte SHA-256 de l'archive GitHub vérifiée, extraction des deux exécutables NSIS dans un répertoire temporaire, nouvelle exécution des tests de protocole et du pont Rust. Lancement de l'interface native sous Windows sans installer le logiciel. Pause à 237,328 s, un pas à 237,330 s, remise à 0,000 s, reprise et [capture à 9,172 s](K01.png). Sortie de l'application avec le code 0, aucun moteur résiduel.
- Prochaine action : tester l'installation sur un poste Windows propre et ouvrir les bundles sur Mac Intel et Apple Silicon. Poursuivre ensuite avec le contrôleur neuronal de phase 1.

## Décisions d’architecture

- [ADR-001](ADR/001-engine.md) — processus physique local et échantillonnage des poses.

## Benchmarks

Un essai sous Windows AMD64, 12 processeurs logiques, Python 3.12.10, NumPy 2.5.4,
MuJoCo 3.3.7. Commande `python -m creaturelab --benchmark` depuis engine.
Après 500 pas d'échauffement et remise à zéro, 10 000 pas de 2 ms ont pris
0,102411 s, soit environ 97 646 pas/s. Commande à 50 Hz, amplitude 0,55,
un seul corps, sans affichage ni transport. Pas de hasard dans ce scénario.
Pour la capture locale de 8 s, le déplacement du torse sur l'axe X atteint 1,045 m.
Les 401 échantillons comportent 8 822 transformations finies pour 22 géométries.
Cette observation isolée concerne la commande périodique fixe.
Aucun débit de génération, taux de rendu, pic de RAM ou gain d'apprentissage n'en est déduit.
