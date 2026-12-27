---
name: lean-token
description: La méthode lean appliquée au travail avec une IA, sur tout projet (logiciel, site, données, documents, recherche). Moins de tokens et de temps, sans rien contrôler de moins. À charger quand l'IA dépense trop, relit ou refait, quand une version n'en finit pas, quand des agents attendent ou se gênent, avant de lancer plusieurs agents ou une longue série d'essais, quand il faut prouver un gain, ou quand on entend « c'est trop long », « ça bouffe des tokens », « rebut », « gaspillage », « lean », « DMAIC », « TRS », « devis », « quand est-ce que ce sera fini », « rendement ». Quatorze scripts de mesure et d'essais. Pas pour chercher la cause d'une panne.
---

# Lean Token : moins de tokens, moins de temps, sans rien contrôler de moins

Vaut pour tout projet mené avec une IA, même sans code.

**Données et faits.** Aucune décision sur une impression : un chiffre ou un fait vu, sa source, et son étiquette, mesuré, calculé ou supposé. Un chiffre faux se corrige à voix haute.

**Trois sortes de travail.** La **valeur ajoutée** change le résultat. La **non-valeur ajoutée utile** ne le change pas mais évite une erreur : contrôle, relecture, mesure. On la garde et on l'allège. Le **gaspillage** ne sert à rien : attente, doublon, reprise. On l'enlève.

**La boucle** : 1. mesurer ; 2. choisir le plus gros poste, un seul ; 3. changer une seule chose, dans une copie ; 4. prouver : mieux que l'écart entre passages, et même résultat ; 5. garder ou annuler, et le dire ; 6. recommencer ou s'arrêter.

**Coder d'abord, renforcer ensuite.** Avant une boucle d'essais ou d'agents, écrire en règle ce qu'on sait déjà. Trois tours sans progrès : la règle est fausse, la revoir.

## Ce qu'on ne sacrifie jamais
- Aucun essai supprimé, vidé ou rendu plus tolérant pour gagner du temps : même nombre de contrôles avant et après. Un essai dépassé se met à jour ; il se retire seulement si ce qu'il vérifie n'existe plus ou l'est ailleurs, avec la raison écrite.
- Celui qui corrige ne modifie pas l'essai qui le juge.
- Un essai n'est bon que s'il a tourné : code 0, **et** sa ligne de fin (« FINI »), **et** aucune erreur affichée. Il compte en étapes, pas en secondes.
- Après avoir accéléré un essai, **remettre une faute exprès** : il doit la voir. Puis la retirer.
- La **série complète** passe une fois par version. Longue : l'essentiel et les essais touchés décident de la livraison, le reste suit derrière, ratés notés.

## Cas 8. L'IA dépense, le résultat n'avance pas
- **Signe** : agents relancés sur le même sujet, version qui reste ouverte, même correction refaite ailleurs, longues relectures.
- **Avant de lancer** : ce travail doit-il être fait maintenant ? Déjà fait ailleurs ? Une tâche est-elle ouverte ? Un travail en double bien optimisé reste un gaspillage.
- **Faire** : une tâche ouverte à la fois, une livraison par sujet, une seule copie du projet. Seul par défaut. Un agent a des œillères : jamais une tâche plus grande que ce qu'il voit ; lui dire ce qui est autour, avec les lignes utiles ([comment](references/qui-fait-quoi.md)). Ce qui se compte passe par un script.
- **Entre deux tâches sans lien** : session neuve, avec une fiche d'une page. Couper sans alléger ne rapporte presque rien ([mesure](references/dmaic.md)). Elle ne bloque jamais : si elle attend un clic depuis 10 minutes, retirer la demande et continuer ici. Jamais deux sessions sur la même tâche.
- **Un agent n'attend jamais plus de 5 minutes.** Au-delà, son cache expire et il repaie tout son contexte. Chez nous : 36 à 44 % du coût des agents. Il lance et il **finit** ; un programme attend, la session principale lit le résultat. Ne pas réveiller le même agent après l'attente : il repaierait tout ([formule.md](references/formule.md)).
- **Couper les longues sorties à l'entrée** : tout dans un fichier, ne lire que le verdict et les lignes en erreur. Une sortie lue une fois est relue à chaque réponse suivante ([lire-moins.md](references/lire-moins.md)).
- **Le rendement du token**, le TRS d'une IA : Mémoire × Longueur × Qualité, un seul pourcentage. `memoire-perdue.py` donne M, `cout-par-tache.py` donne Q = 1 − rebut. **Avant d'ajouter un agent, regarder le rendement de ceux qui tournent** : à 50 %, on monte le rendement au lieu d'acheter une deuxième machine ([formule.md](references/formule.md)).
- **Juger** au coût par tâche **restée bonne**, reprises et abandons compris (`cout-par-tache.py`), jamais au nombre de tokens seul. Un contrôle qui évite une reprise se garde, même s'il coûte.
- **Piège** : trop comprimer ce que l'IA lit. Dans une étude (arXiv 2607.12161), 38 % de tokens d'outils en moins ont donné 6,8 % de facture en plus. Gaspillages, causes et preuves : [qui-fait-quoi.md](references/qui-fait-quoi.md).
- **Une erreur qui revient** : 5 pourquoi, une preuve à chaque réponse, puis un programme qui la bloque. Rendement en baisse : surcharge (Muri), irrégularité (Mura), puis gaspillage (Muda). Avec le budget par tâche (takt), le 5S et le SMED : [methodes.md](references/methodes.md).
- **Un fait à affirmer** (option, version, prix, limite) : pas de mémoire. Sortir l'antisèche, citer le passage exact, faire contrôler la preuve par `antiseche.py`. Rien trouvé : « je ne sais pas » ([antiseches.md](references/antiseches.md)).
- **Un devis avant de lancer** : temps, tokens et qualité, d'après les tâches déjà finies, jamais au jugé. L'IA note sa première idée, `devis.py` la corrige, la personne décide ; à la fin on note le réel. Aucun passé : « je ne sais pas encore » ([methodes.md](references/methodes.md)).
- **Démarche complète**, pour tout projet : [dmaic.md](references/dmaic.md).

## Avec la personne
- **On s'arrête pour un défaut, jamais pour un clic.** Ce qui exige son accord (payer, publier, supprimer) est mis de côté et signalé ; le reste du travail déjà autorisé continue.
- **Un outil manque** : demander une fois, au moment utile. À quoi il sert, ce qu'il change sur la machine, ce qu'on perd à dire non. Sans oui clair, faire sans. Ne jamais installer ni proposer d'office une IA locale, ni laisser un programme tourner en fond.
- **L'IA propose, la personne valide.** Ce skill ne change pas ses propres règles. Ce qui est propre au projet va dans son `REX.md`, qu'aucune mise à jour n'écrase.

## Le temps part dans les essais ou le démarrage
Mesurer d'abord : `python3 "${CLAUDE_SKILL_DIR}/scripts/ou-passe-le-temps.py" DOSSIER_DE_TRANSCRIPTIONS --depuis 24`. Les « pistes » affichées portent ces numéros. Puis lire **un seul** cas dans [cas.md](references/cas.md), avec ses exemples et ses pièges.

| Cas | Signe | Faire |
|---|---|---|
| 1 | Le démarrage est plus long que l'essai | Préparer une fois ce qui ne change pas ; un démarrage pour plusieurs essais |
| 2 | Même essai relancé, rien d'utile n'a changé | `deja-bon.py` |
| 3 | On charge tout pour tester une chose | La chose seule d'abord, l'ensemble à la fin, toujours |
| 4 | La file est longue, la machine est libre | `plusieurs.py`, `file-places.py`, un dossier par essai |
| 5 | On attend sans rien faire | Lancer derrière, préparer la suite, attendre une vraie fin |
| 6 | La série complète après chaque retouche | En cascade : lit, marche, voisins, essentiel, reste ; version fermée |
| 7 | On explore ce que les données disent déjà | Une marque par règle, simuler un échantillon |

**Prouver** : `avant-apres.py`, au moins trois passages de chaque côté, alternés, même résultat. Un résultat différent : gain refusé, même énorme. Détail et tableau de compte rendu : [cas.md](references/cas.md).

## Quand s'arrêter
- Le poste visé ne domine plus. Un poste qui prend 10 % du temps ne rendra jamais plus de 10 %.
- Le temps qui reste à gagner (gain × lancements prévus) est plus petit que le temps à y passer.
- Deux tentatives sur le même poste sans gain prouvé : le dire et passer à autre chose.
- Aucun poste ne domine : revenir au vrai travail. Fixer la durée de l'optimisation **avant** de commencer.
- Trois améliorations de suite sans effet visible : plafond atteint. Surveiller, et chercher ailleurs.
- Petit projet de quelques jours : la méthode peut coûter plus qu'elle ne rapporte ([B/C](references/dmaic.md)).

## S'améliorer à chaque version
**Premier usage sur un projet déjà commencé** : proposer le REX de départ. Mesurer, regarder ce que la machine sait déjà faire sur place, chercher ce qui revient, écrire cinq leçons prouvées, trente minutes au plus ([rex.md](references/rex.md)).

Un fichier `REX.md` par projet : lu avant une version, complété de cinq lignes après. **Une seule amélioration par version**, celle du plus gros poste mesuré, remesurée à la suivante, puis gardée ou retirée. Celui qui est jugé ne choisit pas le juge. Détail : [rex.md](references/rex.md). Avant un gros chantier, lire [les erreurs déjà payées](references/deja-paye.md).

## Les quatorze scripts
Python 3.8 ou plus, sans dépendance, essayés sous Linux seulement. `--help` donne les options, [outils.md](references/outils.md) les codes rendus et les limites. La commande vient après `--`.

| Question | Script |
|---|---|
| Où part le temps ? | `ou-passe-le-temps.py` |
| Combien de temps, de tokens, et quelle qualité attendre ? | `devis.py` |
| Où partent les tokens ? | `ou-partent-les-tokens.py` |
| Combien coûtent les attentes des agents ? | `memoire-perdue.py` |
| Que relit-on des vieilles sorties ? | `vieilles-sorties.py` |
| Combien coûte une tâche restée bonne, et quel rebut ? | `cout-par-tache.py` |
| Qu'est-ce qui a été écrit puis écrasé ? | `ce-qui-reste.py` |
| Cette preuve existe-t-elle dans la fiche ? | `antiseche.py` |
| Cet essai est-il déjà bon ? | `deja-bon.py` |
| Comment partager la machine ? | `file-places.py` |
| Combien d'essais cette machine supporte-t-elle ? Lancer sans la saturer ? | `poids.py` |
| Comment lancer plusieurs essais ? | `plusieurs.py` |
| Est-ce vraiment plus rapide ? | `avant-apres.py` |
| Les outils marchent-ils ici ? | `verifie.py` |

## Fiches à lire seulement si besoin
- **La formule du coût**, la bonne longueur de session, le prix d'une attente, le rendement : [formule.md](references/formule.md).
- **Jeu vidéo, Godot, 3D** : le supplément `lean-token-jeux`, un skill à part, à installer seulement si besoin.
- **Site web, application, C#, Angular, PHP** : le supplément `lean-token-web`, en essai. Il ne relance que les essais touchés.
- **Gros projet**, version qui n'en finit pas, série de plus de 30 minutes : [gros-projets.md](references/gros-projets.md). Petites versions fermées, essais en cascade, tri des ratés.
- **Trop de tokens**, l'IA lance, attend et relit : [qui-fait-quoi.md](references/qui-fait-quoi.md). La machine répète, l'IA réfléchit, l'humain décide.
- **Calculer** des passages, des prises, des abris, ou préparer des mouvements : [marquer.md](references/marquer.md).

Par Dorian Boyer, licence MIT.
