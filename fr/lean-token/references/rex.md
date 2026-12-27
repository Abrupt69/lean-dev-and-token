# S'améliorer à chaque version (REX)

Un REX est un retour d'expérience : ce qui a coûté du temps, pourquoi, et ce qu'on change. Un seul fichier par projet, `REX.md`, à côté des consignes communes (jamais dans ce skill : il contient le détail du projet).
1. **Avant une version** : lire les règles en tête du REX et ses trois dernières fiches.
2. **Après chaque version**, ou dès que plus de 15 minutes sont parties pour rien : une fiche de cinq lignes au plus. Ce qui s'est passé, le coût (mesuré, ou « pas mesuré »), la cause, ce qu'on change, et comment on verra que ça marche.
3. **Une seule amélioration par version** : celle du plus gros poste mesuré, prouvée comme dans [cas.md](cas.md), partie 3. Les autres attendent dans la liste « prochaines chasses ».
4. **À la version suivante**, remesurer. Gain prouvé : on garde. Pas de gain : on retire, et on l'écrit.
5. **La même cause revient deux fois** : la règle écrite n'a pas suffi. En faire un contrôle dans un script.
6. **Celui qui est jugé ne choisit pas le juge** : l'indicateur, les essais et le seuil sont fixés avant, et l'IA ne les change pas pour réussir.
7. Une leçon qui vaut pour tout projet monte dans ce skill, en une ligne, à la place d'une ligne moins utile. Le skill ne doit pas grossir.
- **Piège** : passer plus de temps à améliorer qu'à livrer. Une fiche prend cinq minutes, et la chasse ne retarde jamais une version prête.

## Le REX de départ : le skill arrive dans un projet déjà commencé
Le projet a déjà fait des erreurs, et elles sont écrites dans son histoire. Autant les lire une fois, avant de les refaire. À proposer au premier usage ; la personne dit oui ou non.
- **La première fois, le carnet est vide** : `devis.py` et `cout-par-tache.py` n'ont rien à dire. C'est normal, ne pas chercher : ils serviront après quelques tâches notées.
- **Pas le droit d'écrire dans le projet** (lecture seule, pas encore de oui) : donner le texte du REX dans la réponse, sans créer de fichier.
1. **Mesurer par les scripts, sans tout relire** : `ou-passe-le-temps.py`, `ou-partent-les-tokens.py`, `memoire-perdue.py`, `ce-qui-reste.py`. Donner la même période aux quatre, `--jours 30` par exemple, sinon les totaux ne se comparent pas. C'est le TRS de départ : sans lui, aucun gain ne pourra être prouvé.
2. **Chercher ce qui revient** : dans l'historique Git et le journal, le même défaut corrigé deux fois, le même fichier retouché sans arrêt, les essais relancés pour rien.
3. **Écrire `REX.md`**, ou le proposer dans la réponse : cinq leçons au plus, chacune avec sa preuve (enregistrement Git, mesure ou date). Sans preuve : « supposé ».
4. **Commencer le carnet** : les tâches passées dont le début, la fin et le résultat sont connus. Sans première idée notée à l'époque, elles ne donnent aucun coefficient. Ne pas en inventer.
5. **Proposer une seule amélioration**, celle de la plus grosse perte. Mesurer de nouveau à la version suivante.

**Regarder aussi la machine**, en lecture seule : cœurs, mémoire libre, disque, outils déjà là, IA locale déjà installée. Puis dire en trois lignes ce qui peut se faire sur place :
- **Sans demander** : compter, trier, comparer, chercher, lancer les essais. Un script ne coûte aucun token.
- **Avec un oui clair** : installer un outil, confier des tâches simples à une IA locale déjà présente, laisser un programme en fond. Dire à quoi ça sert, la place prise, et ce qu'on perd à dire non.
- **Avant tout travail lourd** : `poids.py garde MO -- COMMANDE`. Il refuse s'il n'y a pas la place et coupe avant la saturation. La machine sert à la personne d'abord.

- **Limite** : trente minutes au plus, fixées avant. Lecture seule. Projet de quelques jours : s'en passer.
- **Pas encore prouvé** : combien ce départ fait gagner. Le noter sur les premiers projets.
