# La méthode

## Pourquoi pas une simple moyenne ?

Une demande déposée hier et encore ouverte a duré au moins un jour. On ne sait pas combien elle durera. L'ignorer garderait surtout les demandes rapides.

La méthode de **Kaplan-Meier** règle ce problème. Chaque jour, elle regarde les demandes encore ouvertes et compte celles qui ferment ce jour-là. Une demande compte tant qu'on peut la suivre.

## L'exemple

Quatre demandes : deux fermées, le jour 1 et le jour 3, et deux encore ouvertes, suivies 2 et 5 jours.

- Jour 1 : 1 fermée sur 4. Il reste 3/4.
- Jour 3 : 2 demandes encore suivies, 1 fermée. Il reste 3/4 × 1/2 = 3/8.
- Donc 5/8 des demandes sont fermées après le jour 3.

Cet exemple est un test du code.

## Arrondissement et ville

`(n × courbe de l'arrondissement + 30 × courbe de la ville) / (n + 30)`

`n` est le nombre de cas dans l'arrondissement. Avec 30 cas, chacun compte pour moitié. Avec 300 cas, l'arrondissement compte pour 91 %. Le nombre 30 a été choisi sur des mois antérieurs au test.

## Le SQL

Voici la requête qui remet les données comme elles étaient à une date `t`. Une demande fermée après `t` redevient ouverte.

```sql
select
    type,
    arrondissement,
    least(
        90, floor(epoch(least(case when fermee then fin else t end, t) - depot) / 86400)
    )::int as jour,
    (fermee and fin < t)::int as ferme,
    count(*) as n
from demandes, (select ?::timestamp as t)
where depot < t and depot >= t - interval 24 month
group by all
```
