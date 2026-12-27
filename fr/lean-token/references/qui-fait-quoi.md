# Qui fait quoi : la machine répète, l'IA réfléchit, l'humain décide

À lire quand un projet mené avec une IA coûte trop de tokens, ou quand l'IA passe son temps à lancer, attendre et relire.

## L'idée
Un modèle qui répète une tâche connue paie sa relecture à chaque fois. Un programme se paie une fois, à l'écriture. On sépare donc ce qui se répète de ce qui se réfléchit.

**Le test : si on peut l'écrire avec des « si » et des « sinon », c'est pour la machine. S'il faut réfléchir, c'est pour l'IA. Si c'est un goût, un risque ou de l'argent, c'est pour l'humain.**

| Qui | Pour quoi | Coût | Défaut à connaître |
|---|---|---|---|
| Programme (processeur) | compter, comparer, vérifier, ranger une file, tenir un verrou, lancer des essais, dire oui ou non | électricité | ne voit que ce qu'on lui a appris à regarder |
| Petit modèle local | résumer un journal, trier des textes, extraire au format imposé | électricité | se trompe : vérifier la forme par script, jamais de décision |
| Grand modèle | comprendre une demande, chercher une cause, concevoir, écrire la correction et le programme | tokens | relit tout son contexte, peut sauter une étape |
| Humain | direction, goût, priorité, « c'est bon » | son temps | à déranger seulement pour ça |

## Faire passer une tâche à la machine
1. **Repérer** : l'IA a fait la même chose trois fois, ou elle attend, ou elle relit une longue sortie.
2. **Écrire la règle** en « si / sinon », avec une limite d'essais et un retour en arrière.
3. **Écrire le programme**, une sortie courte : ce qui rate, pas tout le reste.
4. **Remettre une faute exprès** : il doit la voir.
5. **Le rendre obligatoire** quand l'oublier coûte cher (verrou, crochet git), pas seulement écrit dans une consigne.
6. **Remesurer** la part de relecture. Pas de gain : on le retire.

Ne pas automatiser ce qui n'arrive qu'une fois, ce qui change à chaque fois, ni un jugement de goût.

## L'agent a des œillères
« Mets la pièce dans le carton » : tout est sous ses yeux, l'agent réussit. « Fais la ligne qui met la pièce dans le carton » : il dessine une ligne parfaite, qui traverse un pilier. Il n'a pas mal travaillé, personne ne lui a parlé du pilier. Et il annonce « fini » de bonne foi.

**La tâche confiée ne dépasse jamais ce que l'agent voit.** On délègue une question, pas une responsabilité.

Avant de déléguer :
1. Qu'y a-t-il **autour** de cette tâche ? Ce qui est relié, les autres copies, les décisions déjà prises.
2. L'agent **le sait-il** ? Il ne connaît que ce qu'on lui écrit.

Non à la deuxième question : lui donner le plan, ou garder le travail.

| Bon pour un agent | À garder par celui qui a la vue d'ensemble |
|---|---|
| lire des documents et rapporter des faits | décider ce qu'on change |
| chercher où se trouve une chose | corriger ce qui est relié à autre chose |
| relire avec un œil neuf | assembler, valider, livrer |

Sa consigne tient en cinq points : pourquoi on le fait, ce qui est relié, ce qu'il ne touche pas, ce qui a déjà été essayé, quand s'arrêter et le dire. Consigne plus longue que le travail : pas d'agent. À son retour, vérifier les piliers, pas seulement la pièce.

Règle tirée de l'expérience d'un projet, effet pas encore mesuré. La vue d'ensemble ne protège pas de tout : elle coûte cher à garder, et on peut l'avoir et se tromper.

## L'algorithme d'une tâche
```
TANT QUE la file n'est pas vide :
    prendre la première demande ; photo du projet ; essais AVANT
    RÉPÉTER deux fois au plus :
        modifier dans une copie ; essais APRÈS
        SI aucun raté de plus qu'avant : sortir de la boucle
    SI toujours cassé : jeter la copie, prévenir, remettre dans la file
    SINON : faire entrer d'un seul bloc
        SI l'essentiel marche : FINI
        SINON : revenir à la photo, remettre dans la file
```

## Les gaspillages, version IA
| Gaspillage | Ce qu'on voit | Ce qu'on essaie d'abord |
|---|---|---|
| Stock | version ouverte, lots prêts non posés | fermer la version, limiter les tâches ouvertes |
| Réapprentissage | chaque agent relit le projet | faire soi-même, ou donner les lignes utiles |
| Attente | agent arrêté devant un essai | script derrière, lecture du verdict à la fin |
| Reprise | même défaut corrigé deux fois | une seule copie, un essai qui le voit |
| Traitement inutile | tout rejouer, tout relire | cascade, sortie courte |
| Changement de sujet | une demande coupe l'autre | file d'attente |

Trois niveaux, à ne pas confondre : le **moteur** (prix d'un token, pas notre affaire), l'**agent** (ce token sert-il ?), l'**atelier** (cette tâche devait-elle partir ?). Commencer par l'atelier.

## La mesure qui compte
Coût réel = (premier essai + reprises + contrôles) ÷ tâches restées bonnes. `scripts/cout-par-tache.py` le calcule. Une réparation se note `reprise_de`. Comparer au moins cinq tâches de chaque côté, de taille semblable : une seule bonne tâche ne prouve rien.

## Ce que disent les études (résumés lus le 27/12/2026, prépublications)
- Les tokens lus dominent, et dépenser plus ne garantit pas mieux : arXiv 2604.22750.
- 41 à 46 % du raisonnement retiré, résultats en grande partie gardés : arXiv 2611.07238.
- Moins de tokens n'est pas moins cher ; raisonner en coût par tâche réussie : arXiv 2607.12161.
- Hypothèse à nous, **pas prouvée** : limiter les tâches ouvertes économise plus que raccourcir les réponses.

## Notre cas, 27/12/2026
- **Mesuré**, 7 jours, deux machines : 84 à 87 % du coût en contexte rechargé ou relu, 64 à 80 % par des agents, environ 680 agents. Coût pondéré par des rapports de prix supposés.
- **Passé à la machine** : verrou « une tâche à la fois », alarme de consommation, carte des liaisons du code (482 fichiers en 2 s), compteur d'un défaut d'animation (7 fautes avant, 0 après, sur 10 corps), file des demandes.
- **En cours** : enchaînement complet des essais avant et après.
- **Pas encore prouvé** : la baisse des tokens. À remplir après la prochaine version, avec le même script.
