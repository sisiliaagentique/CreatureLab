# Développement Windows x64

Cible de développement : Python 3.12 x64 avec py, Git, Node 24, Rust stable
x86_64-pc-windows-msvc, Visual Studio Build Tools avec C++ et SDK Windows, WebView2.
Les dépendances sont téléchargées à la première préparation. Windows 10 et 11
restent à valider sur une installation propre.

Depuis PowerShell à la racine du dépôt, procédure prévue pour la machine de développement :

```powershell
./scripts/bootstrap.ps1
.venv/Scripts/python.exe scripts/project.py check
./scripts/dev.ps1
./scripts/build.ps1
```

La commande check génère une capture HTML dans dist. Le script build teste le
moteur gelé avant de demander un installateur NSIS à Tauri. Sortie attendue dans
`apps/desktop/src-tauri/target/release/bundle/nsis/`. Un installateur de test
non signé peut déclencher SmartScreen. Ne pas contourner les avertissements.

Dans l'application, contrôler les mesures en direct, mettre en pause, avancer
de 2 ms, modifier l'amplitude puis remettre à zéro. Vérifier la fermeture du
processus moteur à la sortie. Voir [le journal](PROGRESS.md) pour les essais réalisés.
