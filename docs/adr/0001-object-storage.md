# ADR 0001 : choix du stockage objet

**Date** : 2026-12-21
**Statut** : accepté, lecture et écriture S3 validées par un test d'intégration

## Contexte
Le data lake a besoin d'un stockage auto-hébergé compatible S3.
L'édition communautaire de MinIO n'est plus maintenue.

## Décision
Utiliser SeaweedFS, et accéder aux données uniquement via l'API S3.

## Alternatives écartées
- MinIO : dépôt communautaire archivé.
- Garage : licence AGPL, moins de fonctions S3.

## Conséquences
- La compatibilité S3 doit être testée.
- Un seul nœud : pas de haute disponibilité.