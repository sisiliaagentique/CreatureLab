# Développement macOS

Recette à valider sur Intel et Apple Silicon. Utiliser un terminal natif, les
outils en ligne de commande Xcode, Git, Python 3.12, Node 24 et Rust stable
pour l'architecture du Mac. Le bundle vise macOS 12 ou ultérieur à titre
expérimental. La version minimale effective reste à établir.

```sh
uname -m
rustc -vV
sh scripts/bootstrap.sh
.venv/bin/python scripts/project.py check
sh scripts/dev.sh
sh scripts/build.sh
```

La sortie visée est `apps/desktop/src-tauri/target/release/bundle/macos/CreatureLab.app`.
Vérifier l'architecture du moteur dans le panneau de diagnostic, les contacts,
le pas de 2 ms et la fermeture du processus. La CI compresse le bundle avec ditto
pour préserver les permissions. Aucune signature de distribution ni notarisation
n'est configurée. Gatekeeper peut bloquer le lancement. Voir [le journal](PROGRESS.md).
