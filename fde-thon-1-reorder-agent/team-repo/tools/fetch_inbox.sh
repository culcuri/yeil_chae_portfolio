#!/bin/sh
# 지난 시즌 서류함·시즌 목록을 company-data/로 받는다(git 제외 폴더). 팀 코드는 .env에서만 읽는다.
set -e
cd "$(dirname "$0")/.."
set -a; . ./.env; set +a
mkdir -p company-data
curl -sf -H "Authorization: Bearer $STRATA_CODE" "$STRATA_URL/api/years" > company-data/years.json
for s in ${@:-s25 s24}; do
  curl -sf -H "Authorization: Bearer $STRATA_CODE" "$STRATA_URL/api/years/$s/inbox" > "company-data/inbox_$s.json"
  echo "saved company-data/inbox_$s.json"
done
