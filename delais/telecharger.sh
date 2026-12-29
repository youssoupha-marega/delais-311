#!/bin/sh
# Lit les demandes 311 par l'API publique de la Ville, une page à la fois, sans parallélisme.
# S'arrête au premier refus. Relancer reprend là où on s'était arrêté.
API="https://donnees.montreal.ca/api/3/action/datastore_search"
FICHIER="2cfa0e06-9be4-49a6-b7f1-ee9f2363a872"
TAILLE=32000
DOSSIER="${1:-donnees/brut}"
mkdir -p "$DOSSIER"
i=0
while :; do
  page="$DOSSIER/page_$(printf %03d $i).json"
  if [ ! -s "$page" ]; then
    code=$(curl -s -m 180 -o "$page.tmp" -w '%{http_code}' -H 'Content-Type: application/json' "$API" -d "{
      \"resource_id\":\"$FICHIER\",\"limit\":$TAILLE,\"offset\":$((i * TAILLE)),\"sort\":\"_id\",
      \"filters\":{\"NATURE\":\"Requete\"},\"include_total\":false,\"records_format\":\"csv\",
      \"fields\":[\"_id\",\"ACTI_NOM\",\"ARRONDISSEMENT\",\"DDS_DATE_CREATION\",\"PROVENANCE_ORIGINALE\",\"DERNIER_STATUT\",\"DATE_DERNIER_STATUT\"]}")
    if [ "$code" != 200 ]; then
      rm -f "$page.tmp"; echo "Refus ou panne ($code) à la page $i. Arrêt."; exit 1
    fi
    mv "$page.tmp" "$page"
    sleep 2
  fi
  [ "$(wc -c < "$page")" -lt 5000 ] && break
  i=$((i + 1))
done
echo "Terminé : $i pages"
