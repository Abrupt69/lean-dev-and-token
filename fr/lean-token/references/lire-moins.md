# Lire moins, sans rien perdre

Une sortie de commande entre une fois dans la mémoire de l'IA, puis elle est relue **à chaque réponse suivante**, jusqu'au prochain résumé. Mille lignes de journal lues tôt dans une session se paient jusqu'à la fin.

## Mesurer chez soi
```bash
cd ~/.claude/projects
python3 SCRIPTS/vieilles-sorties.py ./NOM-DU-PROJET --jours 7
```
Chez nous, une semaine, deux machines : **16 et 21 % de ce qui est relu** vient de vieilles sorties, presque toujours des commandes. Avec leur première entrée, environ **12 % du coût** (1 token compté pour 3,5 caractères, estimation).

## Faire
1. **À l'entrée** : la sortie longue va dans un fichier. On ne lit que le verdict, les lignes en erreur, exactes, et le nombre de lignes. L'original reste, on le rouvre si besoin.
2. **Ne jamais couper** : la demande de la personne, une négation, un chiffre, un message d'erreur, le code qu'on va modifier.
3. **Répondre d'abord**, sans préambule ni récapitulatif. En phrases complètes : la personne doit comprendre du premier coup.
4. **Avant un résumé automatique**, écrire la fiche d'une page. Après, comparer : ce que le résumé a perdu se remet depuis la fiche.
5. **Surveiller deux chiffres** que donne le script : appels répétés à l'identique et appels en erreur. S'ils montent, on a trop coupé.

## Ce que d'autres ont trouvé
Pages lues le 27/12/2026. Leurs chiffres, pas les nôtres, non refaits ici.

| Projet | Ce qu'on en retient | Leur mesure | Prudence |
|---|---|---|---|
| [Lean AI](https://github.com/Coinupbtc/lean-ai) (MIT) | les vieilles sorties sont le **stock** du lean ; surveiller répétitions et erreurs | 49 % de tout ce que lit son agent | un seul agent ; son essai en direct ne montre pas encore de gain |
| [Caveman](https://github.com/JuliusBrussee/caveman) (Apache 2.0) | réduire ce que l'IA **lit** rapporte plus que raccourcir ce qu'elle dit ; ne pas toucher à la demande | 42,9 % de coût en moins sur 32 tâches ; style court : 3 % de mieux que « réponds court » | un passage par tâche, banc d'essai de l'auteur |
| [Token Optimizer](https://github.com/alexgreensh/token-optimizer) (usage non commercial) | point de reprise avant le résumé, puis remettre ce qui manque | estimations en dollars | aucune ligne de code reprise |

Une étude dit l'inverse si l'on coupe trop : 38 % de tokens d'outils en moins, facture 6,8 % plus haute (arXiv 2607.12161). **Mesurer chez soi, au coût par tâche restée bonne.**

## Ce qu'on n'a pas repris, et pourquoi
- **Le style télégraphique** : peu de gain ici, l'écriture ne fait que 15 à 19 % du coût, et on comprend moins bien.
- **Un programme placé entre l'IA et son fournisseur** : il voit tout passer. Chacun décide, ce n'est pas à un skill de l'installer.
- **Choisir seul un modèle plus petit** : piste intéressante, leur résultat est encore provisoire.
