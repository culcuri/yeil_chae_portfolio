# 팀 API 안내

STRATA의 데이터와 손익은 팀 API로 읽고, 정책과 상품별 조치도 팀 API로 바꾼다. 화면에서 바꾸는 것과 효과가 같다. 팀이 만든 운영 에이전트는 이 API나 MCP로 붙인다. 점수는 평가표에, 하루의 순서는 오늘 진행 안내에 있다.

처음이면 키트의 `README.md`부터 읽는다. 경로·본문·응답·오류의 형식은 명세 `openapi.json`(OpenAPI 3.1, 서버의 `GET /api/openapi.json`과 같다)에, 운영 에이전트 `handle`의 형식은 `starter/agent.d.ts`와 `starter/agent.schema.json`에 있다. 이 안내와 명세가 다르면 명세가 맞다.

### 바뀐 것

AI·CLI·화면 조작을 함께 쓰는 방법은 `README.md` 「여러 사람과 프로그램이 함께 일할 때」를 본다. 당일 「연동 → API 명세」에서 경로·설명을 검색하고 명세와 운영 에이전트 형식을 받을 수 있다.

명세의 판은 `openapi.json`의 `info.version`이다. 행사 중에 API가 바뀌면 여기에 한 줄씩 더한다.

| 판 | 바뀐 것 |
|---|---|
| 2026-12-03 | 지난 시즌 `state`에 공장별 기록 `factories`(공장 일수, 정기 리오더와 그 가운데 시즌 안에 들어온 장수·처음 들어온 날, 시즌 끝 남은 재고·재고 평가손)와 시즌 날 수 `season_days`. 「지난 시즌」 화면의 「공장별」 표와 같은 값이다. 지난 시즌 검증 결과에 시즌 중에 낸 리오더가 들어온 날과 그 상품의 시즌 끝 남은 재고 `reorder_arrivals`·`season_days`(수량과 날만). 지난 시즌 검증(`GET /years/{id}/result`, MCP `get_year_result`)은 팀원이 같은 시즌을 한꺼번에 눌러도 거절하지 않고 차례로 돈다. 앞 검증을 기다리다 한 번의 몫을 넘기면 `202 VERIFY_QUEUED`(`ahead`, `Retry-After`)이고 같은 요청 id(`x-request-id`, MCP `request_id`)로 다시 부르면 차례를 잇는다. 그 밖은 안내만 고침: 회사 원본 DB는 열지 않는다(8장), 시즌 표 응답의 `total`, 인계 후 시뮬레이션 동안 지난 시즌의 넣기·검증이 쉰다(`423 YEARS_CLOSED`, 12-01부터), 사내 표·업체 화면은 팀 코드로 `403 DATA_SCREEN_ONLY`(11-28부터), MCP의 `TURN_NOT_YET`은 `retryable: true` |
| 2026-11-28 | 지난 시즌 검증에 세 줄의 방향 `effect`와 결과 `outcome`·`actual`, `lines=1`의 수칙 줄별 방향. 기록 없는 시즌도 수칙을 검증하며, 실제 기록과 서류 비율은 제공하지 않는다 |
| 2026-11-23 | `GET /api/state`에 직전 확정 때의 숫자 `previous`. MCP에 REST 짝 다섯(`get_access`, `get_disputes`, `check_deliverable`, `get_years_live`, `get_journal`). 변경 한 건(`MainDecision`)에 `day`·`source`·`at`을 적고, 늘 비어 있던 `operating_profit` 칸을 뺐다 |
| 2026-11-22 | 처음 낸 판. 명세(`openapi.json`)와 `handle` 형식(`agent.d.ts`, `agent.schema.json`), 오류마다 할 일의 표(`x-error-table`), 운영 에이전트가 쓰는 경로의 cURL·Python·Node 예시(`x-codeSamples`) |

## 읽는 차례

처음부터 다 읽지 않아도 된다. 하려는 일에 맞는 장만 연다.

| 하려는 일 | 볼 곳 |
|---|---|
| 처음 연결해 본다 | 1장 시작, 2장 인증(`README.md` 1장에 같은 순서가 있다) |
| 데이터와 손익을 읽는다 | 3장 읽기, `data-dictionary.md` |
| 정책과 상품별 조치를 바꾼다 | 4장, 9장 승인 |
| 운영 에이전트를 만든다 | 10장 지난 시즌과 인계 후 4개 시즌, 11장 운영 에이전트 만들기 |
| 오류가 왔다 | 6장 오류 |
| MCP로 붙인다 | 7장 MCP |
| 사내 표를 전 기간으로 받는다 | 8장 회사 원본 DB |

## 이름 짝

화면과 문서의 말(왼쪽)과 API의 경로·칸 이름(오른쪽)을 맞춰 본다. 이 안내의 글은 왼쪽 말을 쓰고, 경로와 칸 이름은 오른쪽 그대로 적는다.

| 문서와 화면 | API |
|---|---|
| 정책 | `levers`, `/api/levers`, MCP `set_lever` |
| 상품별 조치 | `actions`, `/api/actions`, MCP `do_action` |
| 확정(1턴 확정, 2턴 확정, 마지막 확정) | `turn_index`, `next_turn` |
| 변경, 변경 사유 | `decisions`, `reason` |
| 승인 | `signoffs` |
| 남긴 정책 | `left_policy` |
| 이번 시즌에 남긴 상품별 조치 | `day_actions` |
| 운영 수칙 | `rules`, `book` |
| 지난 시즌 | `/api/years` 목록에서 `practice`가 `true`인 것 |
| 인계 후 4개 시즌 | `/api/years` 목록에서 `practice`가 `false`인 것 |
| 검증 | `result`, `runs_left` |
| 서류함, 서류 | `inbox`, `docs` |
| 기록 | `records` |
| 협찬 대장(기록 양식) | 기록 종류 `exposure` |
| 셀럽 착용(협찬, 예고 없는 셀럽 착용) | 운영 로그 닥친 일의 `kind: "exposure"`, 지난 시즌의 `replays` |
| 인계 후 시뮬레이션 | `window` |
| 시즌(지난 시즌, 인계 후 시즌) | `years`, 경로의 `:id` |
| 턴, 「다음 턴으로」 | `round`(`round.index`는 0부터 센다. 0 = 1턴, 1 = 2턴, 2 = 3턴), `/api/years/:id/advance`, MCP `advance_year` |

### API로 되는 일과 화면에서만 되는 일

| 일 | API·MCP | 화면 |
|---|---|---|
| 사내 시스템 자료(사내 표) 읽기 | 안 된다(`403 DATA_SCREEN_ONLY`). 이 회사 시스템에는 밖으로 여는 데이터 API가 없다. 지난 시즌·인계 후 시즌의 표는 `/api/years/:id/data/:table`로 읽는다 | 「사내 시스템」에서 조회하고 내려받는다 |
| 손익과 변경 이력 읽기, 정책과 상품별 조치 바꾸기 | 된다 | 손익은 「홈」, 상품별·날짜별 원장은 「상품별 조치」의 상품 상세, 바꾸기는 「회사 정책」「상품별 조치」, 이력은 「변경 이력」 |
| 메신저로 묻기, 승인 받기 | 안 된다(`403 CHAT_SCREEN_ONLY`). 사내 메신저는 보안 때문에 외부 연동을 열지 않는다. 직원 목록과 대화 내역 읽기는 된다 | 「사내 메신저」 |
| 지난 시즌 읽기, 운영 수칙 쓰기, 검증 | 된다 | 「지난 시즌」, 「운영 수칙」, 「검증」 |
| KPI 설정 내기 | 안 된다 | 「홈」 |
| 발표 자료 올리기 | 안 된다. 저장한 링크의 점검만 된다 | 「발표 자료」 |
| 인터뷰(본부장 면담)에서 묻기 | 안 된다. 본부장에게 묻는 곳이라 화면에서만 쓴다(`/api/heads`는 화면이 부르는 길, 팀 코드로는 `403 HEADS_SCREEN_ONLY`.) | 「인터뷰」 |
| 인터뷰에서 받은 종이 등록 | 안 된다. 현장에서 받은 종이의 코드를 화면에서 넣는다(`/api/heads/redeem`은 화면이 부르는 길, 팀 코드로는 `403 HEADS_SCREEN_ONLY`.) | 「인터뷰」 |
| 부서 자료 받기, 받은 부서 자료 열어 보기 | 안 된다. 대화 내역(`GET /api/chat`)의 `docs`에는 이름만 온다 | 목록에 있는 자료는 「부서 자료」에서 「받기」로 받는다. 목록에 없는 자료는 「사내 메신저」에서 담당자에게 요청한다. 받은 파일은 「부서 자료」에서 연다 |
| 구 ERP 조회 | 안 된다(`403 LEGACY_NO_API`) | 「사내 시스템」 |

API만 쓰는 팀도 KPI 설정과 발표 자료는 화면에서 낸다. 13:15 기본 자료는 「부서 자료」에서 한 번 받아 둔다. 근거 카드에는 우리 팀이 받거나 조회한 자료만 고를 수 있다.

## 1. 시작

1. 대회 사이트에 팀 코드로 로그인하고 대기실에서 서약을 마친다. 첫 연결부터 인계까지의 순서는 `README.md`에 있다.
2. 「사내 메신저」에서 IT·데이터 팀장에게 API를 어디에 쓸지 말하고 연동 키를 요청한다. 연동 키는 새로 받는 문자열이 아니다. 키가 나오면 로그인에 쓴 팀 코드로 API와 MCP를 부를 수 있게 된다. 화면은 키 없이 쓴다.
3. 「연동」 화면에서 API 주소와 팀 코드를 복사해 `.env`에 적고 상태를 한 번 부른다. `200`과 팀 이름이 오면 된다. 팀 코드는 `.env`로만 넣는다. 명령줄에 붙여 실행하면 같은 컴퓨터의 프로세스 목록(`ps`, `pgrep`)에 그대로 보인다.

   ```bash
   # .env
   STRATA_URL=<API 주소>
   STRATA_CODE=<팀 코드>
   ```

   ```bash
   cd starter && node try.mjs state
   ```

   - `423 NOT_STARTED`: 행사 시작 전이거나 서약 전이다.
   - `403 TOOL_LOCKED`: 연동 키를 아직 받지 않았다. 팀 코드는 맞다.
   - `401 UNAUTHORIZED`: 팀 코드가 틀렸다.
4. 「연동」 화면의 최근 호출에 방금 호출이 찍혔는지 본다. 팀 코드로 보낸 요청 30건이 시각, 상태 코드, 경로와 함께 나온다. 거절된 호출도 찍히므로 상태 코드를 같이 본다.
5. 명세(`GET /api/openapi.json`)와 참가자 키트 ZIP(`GET /api/kit`)은 연동 키 전에도 팀 코드로 받는다. 「연동」 화면의 내려받기와 같은 파일이다. 행사 시작·서약 전에는 둘 다 `423 NOT_STARTED`이고, MCP는 연결만 되고 `tools/list`가 빈 목록이다.

`<API 주소>`는 `https://〔프로젝트〕.supabase.co/functions/v1/strata` 형식이다. REST 경로는 이 주소 뒤에 `/api/…`, MCP는 `/mcp`다. 명세(`openapi.json`)의 경로는 `/api` 뒤의 부분(`/years/{id}/advance`)이므로 `<API 주소>/api`를 앞에 붙인다.

## 2. 인증

- 모든 요청에 `Authorization: Bearer <팀 코드>`를 붙인다. 팀 코드는 `T-XXXX-XXXX` 형식이고 대소문자와 하이픈은 가리지 않는다.
- 팀 코드 하나가 로그인, API 키, MCP 키를 겸한다. 연동 키를 받으면 이 팀 코드에 API·MCP 권한이 열린다. 팀 코드는 팀 밖으로 내보내지 않고 저장소에 올리지 않는다. 팀 코드는 `.env`로만 넣는다(명령줄에 붙이면 같은 컴퓨터의 프로세스 목록에 보인다). 새어 나갔으면 바로 운영진에게 알린다.
- 팀 코드로 보낸 호출과 모든 변경은 남는다.

## 3. 읽기

경로는 모두 `<API 주소>` 뒤에 붙는다.

| 메서드 | 경로 | 용도 |
|---|---|---|
| GET | `/api/state` | 팀 상태. 다음 확정, 정책의 지금 값, 시즌 손익(지난 확정 때 그때까지 바꾼 것으로 시즌 끝까지 다시 계산한 값), 지금 바꿀 수 있는지, 특별 과제 내용(`incidents`) |
| GET | `/api/definitions` | 정책과 상품별 조치의 이름, 범위, 선택지, 맡은 부서(`track`), 지금 바꿀 수 있는지(`open`). 상품 목록. 특별 과제가 공개되면 특별 과제 정책과 TF 정책, 특별 과제에 쓸 날 수와 값(`stage`)이 더해진다 |
| GET | `/api/skus` | 시즌 첫날 기준 상품별 재고, 검품 대기, 발주 중, 최근 7일 판매, 품절 일수, 광고비. 상품에 건 조치(`overrides`)와 넣은 주문은 바로 보인다 |
| GET | `/api/sku-photo?sku_id=` | 우리 팀 상품 목록의 품번으로 사진 한 장을 조회한다. 응답은 `sku_id`, `mime`(`image/webp`), `url`이며 `url`은 정적 경로 또는 data URL이다. 현재 팀에게 공개된 사진만 받으며, 조회할 수 없으면 `404 NOT_FOUND`다. 응답은 캐시하지 않는다(`Cache-Control: private, no-store`). 상품 목록에 사진 본문이 자동으로 붙지는 않는다 |
| GET | `/api/daily` | 시즌 첫날부터 끝까지의 일별 순매출, 영업이익, 판매, 현금. 지난 확정 때 그때까지 바꾼 것으로 다시 계산한 값이다(그 뒤에 바꾼 것은 다음 확정 때 들어간다) |
| GET | `/api/ledger` | 상품별 일별 원장과 주문 내역. `sku_id`를 빼면 모든 상품을 한 번에 주고, `?sku_id=`를 붙이면 그 상품만 준다. 확정 때마다 더 뒤의 날까지 열린다(4장) |
| GET | `/api/decisions` | 우리 팀 변경 이력(변경 번호, 변경 사유) |
| GET | `/api/data` | 공개 테이블 목록과 컬럼. 표마다 속한 사내 시스템과 열림 여부, 받는 조회 필터(`filters`) |
| GET | `/api/data/:table` | 공개 테이블 조회. 필터 `sku_id`, `channel_id`, `date_from`, `date_to` 가운데 그 표의 `filters`에 있는 것만 받는다. 없는 필터를 주면 `400 UNSUPPORTED_FILTER`다. 한 번에 기본 1000행, 최대 5000행(`limit`), 나머지는 `offset`. `limit`·`offset`은 정수, 날짜는 `YYYY-MM-DD`. 로그인한 화면이 쓰는 경로다. 팀 코드로 부르면 `403 DATA_SCREEN_ONLY` |
| GET | `/api/systems` | 사내 시스템, 업체 화면(창고·광고 매체·판매 채널), 구 ERP 조회의 이름, 담당자, 속한 표, 열렸는지 |
| GET | `/api/access` | 연동 상태. 연동 키(`key`), DB 접속(`db`, 이 회사는 열지 않는다. 8장), 정산·자금 표의 재무 동의(`consent`) |
| GET | `/api/chat/people` | 메신저로 물을 수 있는 직원과 남은 질문 수 |
| GET | `/api/chat?persona=` | 메신저 대화 내역(`persona`를 빼면 전체) |
| GET | `/api/documents`, `/api/documents/:id` | 문서 목록과 본문(의뢰서, FAQ, 평가표, 용어집, 진행 안내, 회의록) |
| GET | `/api/signoffs` | 승인. 어느 승인 항목이 열렸는지와 누구의 승인을 받는지(9장) |
| GET | `/api/disputes` | 부서 사이 이견. 이견마다 두 사람의 말, 이번 확정 전에 남은 정리 횟수, 정리로 승인을 받을 수 있게 된 정책, 근거 카드에서 고를 수 있는 자료와 그 자료의 항목(`card.sources[].roles`: 머리글 · 값의 종류 · 대상 · 단위). 정리는 사내 메신저 화면에서만 낸다(9장) |
| | `/api/years...` | 지난 시즌, 인계 후 4개 시즌, 운영 수칙(10장) |
| POST | `/api/deliverable/check` | 발표 자료에 적은 주소(저장소·시연·발표)가 밖에서 열리는지 확인. 주소마다 `ok`, `status`, `note` |
| GET | `/api/journal` | 운영 로그: 운영 에이전트가 인계 후 4개 시즌에 한 일. 운영진이 결과를 공개하면 모든 팀이 자기 팀 로그와 시연 줄(`lines.p_demo`)을 본다. 결선 팀은 결선이 확정되면 결선 질문 둘(`questions`)도 같이 받는다. 시즌마다 `money`는 그 시즌의 영업이익(원)이다: 그대로 둔 회사 `none`, 우리가 남긴 정책만 `left`, 우리 정책만 `policy`, 우리 정책과 상품별 조치 `full`, 기준의 `ref_left`·`ref_policy`·`ref_full`. 생긴 일(`events`)마다 `actions`는 그 일을 겪은 상품에 건 조치를 조치와 넣은 턴(`round`)마다 한 줄로 적는다. 앞 턴에 건 것을 끄거나 회사 값으로 되돌린 줄에는 `off: true`가 붙는다. `won`은 그 일에 건 것만 뺐을 때와 견준 영업이익 차이이고 `ref_won`은 기준의 같은 값이다. `calm`은 어느 일도 겪지 않은 상품에 건 조치의 같은 값이다. `won`은 조치끼리 겹치므로 더해도 점수가 되지 않는다. 시즌 점수는 (`full` − `left`) ÷ 기준이 더 번 돈이고, 기준이 더 번 돈은 `ref_full` − `ref_left`와 `/api/years`의 `results`에 적힌 `den_team`(우리가 남긴 정책 위에 기준의 수칙 값과 조치를 얹어 더 번 돈) 가운데 큰 쪽이다(평가표) |

공개 테이블의 컬럼 뜻은 `data-dictionary.md`에 있다. 아래 응답 예시의 숫자는 모양을 보여 주는 예시다.

`GET /api/state`

```json
{
  "team": { "id": "…", "name": "〔팀 이름〕", "track": null },
  "game": {
    "today": "2026-12-05",
    "horizon_days": 117,
    "locked_day": 27,
    "turn_index": 1,
    "next_turn": { "at": "15:30", "label": "2턴", "lock_day": 58 },
    "write_locked": false,
    "run": 1,
    "decisions_apply_from_day": 0,
    "incidents": []
  },
  "kpi": { "problem": "…", "metric": "…" },
  "can_decide": true,
  "levers": { "…": "…" },
  "pnl": { "gross_sales": 0, "net_revenue": 0, "operating_profit": 0, "cash": { "min": 0, "min_date": "…" }, "…": "…" },
  "confirmed": { "locked_day": 27, "operating_profit": 0, "…": "…" },
  "previous": null,
  "updated_at": "…"
}
```

- `next_turn`은 다음 확정이다. 마지막 확정 뒤에는 `null`이다.
- `run`은 판 번호다. 운영진이 판을 새로 열면 늘어난다. 운영 에이전트가 적어 둔 것(스타터의 `.strata-state.json`)을 판마다 따로 두는 데 쓴다.
- `decisions_apply_from_day`는 늘 0이다. 정책과 상품별 조치는 언제 바꾸든 시즌 첫날부터 쓴 것으로 계산한다. 특별 과제의 대응(과제가 공개된 뒤 열리는 정책과 조치)만 과제에서 정한 날부터 쓴 것으로 친다(그 날의 날 번호는 과제가 공개된 뒤 `GET /api/definitions`의 `stage.reveal_day`에 있다. `game.incidents`의 `day`는 그 날이 아니다).
- `kpi`는 「홈」에 낸 KPI 설정의 상태와 고른 핵심 KPI다. 내지 않았으면 `null`이다.
- `confirmed`는 확정으로 원장이 열린 날(`locked_day`)까지의 합계다.
- `previous`는 직전 확정 때의 숫자다(`turn_label`, `taken_at`, `before_incident`, `pnl`, `confirmed`. 화면 「홈」의 「OO 확정 때보다」와 같은 값). `pnl`은 마지막 확정까지 바꾼 것으로 계산한 값이라, 두 `pnl`의 차이가 그 사이에 바꾼 것과 특별 과제가 더한 몫이다. `before_incident`가 `true`면 그 확정의 숫자는 특별 과제가 공개되기 전에 찍힌 것이다(1턴 확정은 특별 과제 바로 앞이다). 그 뒤 지금 `pnl`은 특별 과제가 공개된 뒤의 회사로 다시 센 값이라, 1턴 확정 직후에 읽은 숫자와 `previous`가 다를 수 있다. 2턴 확정 전에는 `null`이다.
- `pnl`의 칸마다의 뜻은 `data-dictionary.md`에 있다. 팔지 못한 수요(놓친 판매)와 예약 대기 주문이 취소된 수량은 회사 시스템에 남지 않는 값이라 `pnl`, `confirmed`, `/api/daily`에 없다. 품절은 품절 상품·일(`stockout_sku_days`)과 원장의 `stockout`으로 본다.
- 특별 과제의 결과 칸(`pnl.stage_piece`)은 `started`, `path`, `sample_late_days`, `hit`, `cut` 다섯만 온다. 수량과 날짜는 오지 않는다. 뜻은 특별 과제가 공개된 뒤 열리는 정책의 도움말에 있다.
- 특별 과제가 공개되면 `game.incidents`에 그 내용이 실린다. `GET /api/definitions`도 다시 읽는다. 특별 과제 정책과 TF 정책(`tf_`로 시작), 상품이 더해지고, `stage`에 특별 과제의 날짜와 날 수, 유형마다 기준 상품의 판매가와 원가가 실린다. 특별 과제 전에는 `stage`가 `null`이고 TF 정책도 목록에 없다.

  ```json
  "incidents": [{ "id": "…", "day": 0, "title": "…", "description": "…", "article": { "title": "…", "lead": "…", "body": "…" }, "ceo_line": { "text": "…" } }]
  ```

**큰 표 받기(시즌 표).** 지난 시즌·인계 후 시즌의 표(`/api/years/:id/data/:table`)는 응답이 많아야 `limit`행이다(기본 1000, 최대 5000. 넘는 행은 오류 없이 다음 페이지로 남는다). 응답의 `total`이 그 표의 전체 행 수다. `offset`을 `limit`만큼 올려 가며 `offset`이 `total` 이상이 될 때까지 부른다. `sales_daily` 같은 표는 5000행을 훌쩍 넘는다.

```bash
H='Authorization: Bearer <팀 코드>'
curl -H "$H" "<API 주소>/api/years/<시즌 id>/data/sales_daily?limit=5000&offset=0"
curl -H "$H" "<API 주소>/api/years/<시즌 id>/data/sales_daily?limit=5000&offset=5000"
```

`GET /api/ledger`는 확정으로 열린 날까지만 나온다. 여러 상품을 볼 때는 `sku_id` 없이 한 번 불러 `rows`·`orders`의 `sku_id`로 나눈다. 상품마다 따로 부르면 분당 호출 한도(120회, 팀 공용)에 걸린다. 1턴 확정 전에는 `rows`가 비어 있다. `day`는 오늘(12/5)을 0으로 센 날 수이고 시즌 끝(3/31)이 116일이다. `/api/skus`, `/api/daily`, `/api/ledger`의 칸은 `data-dictionary.md`에 있다. 무엇을 바꾼 직후 같은 팀의 다른 요청이 새 숫자를 계산하고 있으면 `/api/skus`는 바로 앞 값을 주고 헤더 `X-Stale: true`를 붙인다(`/api/state`는 `stale: true`). 잠시 뒤 다시 읽으면 새 값이다.

`GET /api/chat`

메신저는 화면 「사내 메신저」에서 묻고 승인을 받는다. 연동으로는 직원 목록(`/api/chat/people`)과 대화 내역만 읽는다. 들은 것을 운영 수칙이나 운영 에이전트에 옮길 때 쓴다.

```json
{
  "messages": [{ "id": 412, "persona": "production", "question": "…", "answer": "…", "counted": true, "docs": [{ "name": "…", "variant": "…" }], "created_at": "…", "answered_at": "…" }],
  "quota": { "limit": 50, "used": 13, "mode": "llm" }
}
```

- `counted`는 그 메시지를 질문 수에 셌는지다. 직원에게 보낸 메시지는 답이 무엇이든(다른 담당자나 인터뷰로 보내는 답, 되묻는 답도) 질문 1개로 세어 `true`다. `false`인 것은 FAQ 「메신저 질문은 어떻게 세나요?」의 여섯(창구 요청, 같은 직원에게 같은 질문을 되풀이한 것, 서버·모델 오류, 직원이 먼저 보낸 메시지, 맞는 이야기가 없어 맡은 일만 알려 준 답과 앞서 받은 것과 글자까지 같은 안내, 「확인해 드릴 수 없어요」로 답한 메시지)뿐이다.
- `docs`는 그 답과 함께 받은 부서 자료의 이름이다. 본문은 「부서 자료」에서 연다.
- 팀 코드로 묻기(`POST /api/chat`)를 보내면 `403 CHAT_SCREEN_ONLY`가 온다.
- 확정 뒤에 화면 메신저에서 「원장」이나 「확정 결과」를 짚어 물으면 담당자가 우리 팀의 원장(`GET /api/ledger`와 같은 것)에서 자기 일의 숫자를 말한다.

## 4. 정책과 상품별 조치 바꾸기

### 언제 받나

- 행사가 시작되고 팀이 서약을 마치면 받는다. 팀 코드로 보내려면 연동 키도 있어야 한다. KPI 설정을 내지 않았어도 받는다.
- 맡은 부서가 있는 정책과 상품별 조치는 승인이 있어야 받는다(9장). 예약 배송만 승인 없이 받는다. 승인 전에는 `403 LEVER_LOCKED`다. 정리하지 않은 부서 사이 이견에 걸린 것은 `403 DISPUTE_LOCKED`다. 기본값으로 되돌리는 것은 잠겨 있어도 받는다. 마지막 확정 뒤에는 승인과 상관없이 `423 WRITE_LOCKED`다.
- 정책과 상품별 조치는 언제 바꾸든 시즌 첫날(12/5, 날 번호 `day` 0)부터 쓴 것으로 계산한다. 특별 과제의 대응(과제가 공개된 뒤 열리는 정책과 조치)만 과제에서 정한 날부터 쓴 것으로 친다(과제가 공개된 뒤 `GET /api/definitions`의 `stage.reveal_day`).
- 확정은 하루에 세 번이다. 확정 때마다 그때까지 바꾼 것으로 시즌 전체(12/5~3/31)를 처음부터 다시 계산한다. 마지막 확정 뒤에는 `423 WRITE_LOCKED`다.
- 정책은 마지막 값 하나만 남는다. 상품별 조치도 같은 상품의 같은 조치는 마지막 값이 쓰인다.
- 지금 리오더(`reorder_now`)만 다르다. 낼 때마다 주문이 하나씩 더 들어가 수량이 더해지고, 낸 주문은 취소할 수 없다. 팀이 만든 프로그램이 같은 리오더를 되풀이해 보내지 않게 한다.
- 사이즈 재배분(`rebalance`)은 상품마다 한 번이고 되돌릴 수 없다. 이 둘은 기본값으로 되돌리는 길이 없다.
- 손익을 미리 계산해 주는 API는 없다. 결과는 확정 뒤에 `/api/state`, `/api/daily`, `/api/ledger`에 드러난다.

| 확정 | 시각 | 원장이 열리는 날 |
|---|---|---|
| 1턴 확정 | 14:45 | 0~26일 (12/5~12/31) |
| 2턴 확정 | 15:30 | 0~57일 (12/5~1/31) |
| 마지막 확정 | 16:15 | 0~116일 (12/5~3/31) |

### 요청

정책과 상품별 조치의 이름, 범위, 단위(`step`), 선택지는 `GET /api/definitions`가 원본이다. 이 문서에 목록을 옮겨 적지 않는다. `step`이 있는 값은 그 단위로만 받는다(기획전 참여가 0.1 단위면 0.43은 `400 INVALID_VALUE`). TF 정책(`tf_`로 시작)은 특별 과제가 뜬 뒤에 열린다. 값은 직원 ID를 쉼표로 넣는다. 그 TF에 넣을 수 있는 직원 ID는 그 정책의 `from`에 부서별로 있고, 이름과 파트는 「직원 명부」에 있다. 명부는 「부서 자료」 목록에서 받거나 인사·총무 팀장에게 메신저로 요청한다. 아래 두 예시는 승인 없이 거는 예약 배송이다.

| 칸 | 꼭 | 내용 |
|---|---|---|
| `key`(정책) / `type`(상품별 조치) | 꼭 | 이름 |
| `sku_id` | 상품별 조치만 | 예: `ST26FSW001` |
| `value` | 대부분 | 숫자, 문자열, 불리언, `null`(`definitions`가 정한 형식) |
| `reason` | 꼭 | 변경 사유. 4자 이상 500자까지. 모자라면 `REASON_REQUIRED`, 넘으면 `INVALID_VALUE` |
| `base` | 선택 | 바꾸기 전에 본 지금 값. 보내면 그사이 팀원이 바꾼 경우 넣지 않고 `409 CHANGED_BY_TEAMMATE`로 알린다(6장) |

```bash
curl -X POST -H "Authorization: Bearer <팀 코드>" -H "Content-Type: application/json" \
  -d '{"key": "preorder", "value": "bestsellers", "reason": "품절이 잦은 베스트셀러만 예약을 받아 놓치는 판매를 줄인다"}' \
  <API 주소>/api/levers

curl -X POST -H "Authorization: Bearer <팀 코드>" -H "Content-Type: application/json" \
  -d '{"type": "preorder", "sku_id": "ST26FSW001", "value": true, "reason": "<변경 사유>"}' \
  <API 주소>/api/actions

# 상품마다 넣을 때는 한 건씩 몰아 보내지 말고 items로 한 번에(이번 시즌은 200건까지. 하나라도 받을 수 없으면 아무것도 넣지 않는다)
curl -X POST -H "Authorization: Bearer <팀 코드>" -H "Content-Type: application/json" \
  -d '{"items": [{"type": "preorder", "sku_id": "ST26FSW001", "value": true, "reason": "<변경 사유>"}, {"type": "preorder", "sku_id": "ST26FSW002", "value": true, "reason": "<변경 사유>"}]}' \
  <API 주소>/api/actions
```

items로 보내면 응답의 `decision` 대신 `decisions`(넣은 순서대로)가 온다.

### 응답

```json
{
  "decision": {
    "no": "D014", "id": 214,
    "kind": "action", "key": "preorder", "sku_id": "ST26FSW001", "value": true, "day": 27,
    "reason": "입고 전 2주 동안 예약을 받아 품절 기간에 놓치는 판매를 줄인다",
    "source": "api", "at": "2026-12-05T06:12:31Z"
  },
  "levers": { "…": "…" },
  "pnl": { "…": "…" },
  "confirmed": { "…": "…" },
  "pending": false
}
```

- 변경 번호 `D014`는 우리 팀의 14번째 변경이다. 화면의 변경 이력에는 「변경 #14」로 나온다.
- `day`는 이것을 바꾼 때를 적어 둔 값이다. 계산에는 쓰지 않는다.
- `pnl`과 `confirmed`는 지난 확정까지 바꾼 것으로 계산한 값이다. 이번 변경은 다음 확정 때 손익에 반영된다.
- `source`는 `web`, `api`, `mcp` 가운데 하나다.
- 정책을 지금과 같은 값으로 다시 보내면 언제든 새로 쌓지 않고 `"unchanged": true`와 `"decision": null`이 온다. 변경 번호를 읽는 프로그램은 `decision`이 `null`일 수 있음을 다룬다.
- 같은 변경(이름, 상품, 값, 변경 사유가 같은 것)을 60초 안에 다시 보내면 새로 쌓지 않는다. 응답에 `"duplicate": true`와 처음 변경의 번호가 온다.
- 60초가 지나 다시 보내도 두 번 들어가지 않게 하려면 요청 id를 붙인다. REST는 헤더 `x-request-id`, MCP는 쓰는 도구의 `request_id` 칸이다(영문·숫자·하이픈 8~64자. 형식이 틀리면 400 `INVALID_VALUE`로 거절하고 아무것도 넣지 않는다). 같은 id로 다시 보내면 처음 결과를 그대로 돌려주고 새로 넣지 않는다. 같은 id에 다른 변경(이름·상품·값이 다르거나 묶음의 줄이 다른 것)을 보내면 넣지 않고 `409 REQUEST_REUSED`다. 지금 리오더처럼 낼 때마다 더해지는 조치는 요청 id를 꼭 붙인다. 새 요청에는 새 id를 쓴다.

## 5. 한도

| 대상 | 한도 | 넘으면 |
|---|---|---|
| API·MCP 호출 | 팀당 분당 120회. 화면 사용은 세지 않는다 | `429 RATE_LIMITED`. `Retry-After` 초만큼 기다린 뒤 다시 |
| API 동시 요청 | 팀당 동시에 8건까지 처리한다. 화면 사용은 세지 않는다 | `429 BUSY`. `Retry-After`에 적힌 초만큼 기다려 다시 |
| 데이터 조회 | 한 번에 기본 1000행, `limit`으로 5000행까지 | 오류 없이 잘려서 온다 |
| 메신저(화면) | 팀당 질문 50개. 한 질문 300자. 같은 직원에게는 한 번에 한 질문씩 보낸다(그 직원의 답이 오면 다음 질문. 승인 요청도 같다). 서로 다른 직원에게는 동시에 보낼 수 있고 팀 전체로는 한 번에 3건까지다. 16:15에 닫힌다. 연동으로는 묻지 못한다 | 화면에 알림. 연동으로 묻기는 `403 CHAT_SCREEN_ONLY` |
| 검증 | 팀마다, 시즌마다 20번. 같은 시즌은 한 번에 하나씩 차례로 돈다 | `429 NO_RUNS_LEFT`. 차례를 기다리면 `202 VERIFY_QUEUED` |
| 이번 시즌 상품별 조치 여러 건(`POST /api/actions`의 `items`, MCP `do_actions`) | 한 번에 200건. 한 번 보내는 것이 호출 1회다 | `400 INVALID_VALUE` |
| 지난 시즌·인계 후 시즌의 기록과 상품별 조치, 넘기기(`records`, `items`, MCP `file_year_records`·`do_year_actions`·`handoff_docs`), 기록 지우기 | 한 번에 400건 | `400 INVALID_VALUE` |
| 한 시즌에 넣은 기록 | 4,000줄 | `409 RECORDS_FULL` |

- 이 한도 안의 자동화는 모두 된다. 한도를 피하는 일은 안 된다. 다른 팀 코드를 쓰는 것도 여기에 든다.
- 데이터는 한 번 받아 로컬에 두고 쓰는 편이 빠르다.

## 6. 오류

오류 응답은 `{ "error": "사람이 읽는 문장", "code": "코드" }`다. 프로그램은 `code`로 판단하고 `error`는 사람에게 보여 준다.

| code | HTTP | 뜻 | 할 일 |
|---|---|---|---|
| `NOT_STARTED` | 423 | 행사 시작 전이거나 서약 전이다 | 화면에서 서약을 마치고 시작을 기다린다 |
| `TOOL_LOCKED` | 403 | 연동 키를 받기 전이다 | 화면의 메신저에서 IT·데이터 팀장에게 용도를 대고 요청한다 |
| `TOOL_ONLY` | 403 | 인계 후 시즌의 자료·기록을 화면 로그인으로 불렀다 | 인계 후 시즌은 연동 키를 받은 운영 에이전트가 팀 코드로 부른다 |
| `UNAUTHORIZED` | 401 | 팀 코드가 없거나 틀렸다 | `Authorization` 헤더 확인 |
| `FORBIDDEN` | 403 | 팀 계정이 아니다 | 팀 코드로 부른다 |
| `RATE_LIMITED` | 429 | 분당 한도를 넘었다 | `Retry-After` 초만큼 기다린 뒤 다시 |
| `BUSY` | 429·503 | 팀의 동시 요청이 8건을 넘었다(429), 서버가 몰려 있다(503) | `Retry-After` 초만큼 기다린 뒤 같은 요청 id로 다시 |
| `VERIFY_QUEUED` | 202 | 거절이 아니다. 팀원이 같은 시즌을 먼저 검증하고 있어(시즌이 다르면 팀마다 2건까지 함께 돈다) 차례를 기다리는 중이다. 본문의 `ahead`가 앞에 있는 건수다. 기다리는 동안 검증 횟수는 쓰지 않는다 | `Retry-After` 초 뒤 같은 요청 id(`x-request-id`)로 다시 부르면 차례를 잇는다. 같은 입력을 앞 검증이 먼저 돌렸으면 그 결과가 횟수 없이 온다(`replay: true`) |
| `SYSTEM_LOCKED` | 403 | 그 표가 든 사내 시스템이 아직 안 열렸다 | `error` 문장에 시스템과 담당자가 있다. 담당자에게 메신저로 요청한다 |
| `LEGACY_NO_API` | 403 | 구 ERP 조회를 팀 코드로 불렀다(열었는지와 상관없이 이 코드다) | 구 ERP에는 연동이 없다. 로그인한 화면에서 본다 |
| `DATA_SCREEN_ONLY` | 403 | 사내 표(`/api/data/:table`)나 업체 화면(`/api/vendor/:system/:index`)을 팀 코드로 불렀다 | 사내 시스템 자료는 로그인한 화면에서 조회하고 내려받는다. 연동 키는 운영 에이전트의 창구(시즌·서류함·기록·정책·조치)에 쓴다 |
| `LEGACY_BUSY` | 429 | 구 ERP를 1분에 30페이지 넘게 조회했다 | 잠시 뒤 다시 |
| `LEGACY_BAD_QUERY` | 400 | 구 ERP 조회 조건이 틀렸다(없는 화면·기간·쪽) | `error` 문장대로 조건을 고친다 |
| `LEVER_LOCKED` | 403 | 승인이 없는 정책이나 상품별 조치를 보냈다 | `error` 문장에 부서와 승인 항목이 있다. 그 항목의 담당자에게 승인을 받는다(9장) |
| `WRITE_LOCKED` | 423 | 마지막 확정(16:15) 뒤다. 승인이 없는 정책을 보내도 이 코드가 먼저 온다 | 더 보낼 수 없다 |
| `LOCKED` | 423 | 지금은 잠겨 있다(그 일을 받을 때가 아니다) | `error` 문장의 때가 되면 다시 |
| `REASON_REQUIRED` | 400 | `reason`이 비었거나 4자가 안 된다 | 변경 사유를 넣는다 |
| `UNKNOWN_LEVER` | 400 | 이름(`key`, `type`)이 빠졌거나 없는 이름이다. 인계 후 4개 시즌과 지난 시즌에서 인계 뒤에는 고칠 수 없는 정책을 바꾸려 해도 이 코드다 | `GET /api/definitions`로 이름 확인 |
| `UNKNOWN_ACTION` | 400 | 지난 시즌이나 인계 후 4개 시즌에 없는 상품별 조치를 보냈다 | `GET /api/definitions`의 `actions` 확인 |
| `UNKNOWN_KIND` | 400 | `items` 항목의 `kind`가 `lever`도 `action`도 아니다 | `kind`를 빼거나 고친다 |
| `UNKNOWN_SKU` | 404 | `sku_id`가 상품 목록에 없다 | `GET /api/definitions`의 `skus` 확인 |
| `NOT_SCHEDULED` | 409 | 판매 시작일이 아직 없는 상품에 리오더를 보냈다 | `GET /api/skus`의 `scheduled`가 `true`가 된 뒤에 보낸다 |
| `INVALID_VALUE` | 400 | 범위 밖 값, 단위(`step`)에 맞지 않는 값, 형식이 틀린 값(MCP `request_id`, 정수가 아닌 `limit`·`offset`, 달력에 없는 날짜 포함), 너무 긴 글, 한도를 넘는 `items`(이번 시즌 200건, 지난·인계 후 시즌 400건) | `error` 문장에 까닭이 있다 |
| `UNSUPPORTED_FILTER` | 400 | 그 표가 받지 않는 조회 필터를 줬다. 지난 시즌·인계 후 시즌의 표에 필터를 줘도 이 코드다 | `GET /api/data`의 `filters`를 본다. 시즌 표는 `limit`·`offset`으로 나눠 받는다 |
| `CONFLICT` | 409 | 같은 팀의 다른 요청과 동시에 바뀌었다 | 잠시 뒤 다시 |
| `REQUEST_REUSED` | 409 | 이미 쓴 요청 id에 다른 변경을 보냈다. 아무것도 넣지 않았다 | 새 변경에는 새 요청 id를 붙인다 |
| `CHAT_LIMIT` | 429 | 메신저 질문을 다 썼다 | 인터뷰로 묻는다 |
| `CHAT_BUSY` | 429 | 같은 직원에게 보낸 앞 질문의 답을 기다리는 중이거나, 팀 전체의 답을 기다리는 질문이 3건이다(같은 팀의 다른 노트북이 보낸 질문도 센다). 같은 직원에게 같은 질문을 되풀이해 받은 답이 10분에 30번을 넘어도 이 코드다. 세지 않는다 | 앞 답이 온 뒤, 또는 `retry_after`가 지난 뒤 다시 |
| `CHAT_CLOSED` | 409 | 16:15에 메신저가 닫혔다 | 다시 보내도 받지 않는다 |
| `CHAT_OFF` | 409 | 운영진이 메신저를 껐다(사람이 답하는 질문함으로 바뀐다). 승인과 연동 요청만 받는다 | 다시 보내지 않는다. 화면의 질문함을 쓴다 |
| `PERSON_AWAY` | 409 | 그 인물이 지금 자리에 없다. 승인 요청만 받는다 | 다른 담당자에게 묻거나 인터뷰로 간다 |
| `CHAT_API_LOCKED` | 403 | 연동 키 없이 직원 목록이나 대화 내역을 읽었다(팀 코드로 부르면 보통 그 앞에서 `TOOL_LOCKED`가 먼저 온다) | IT·데이터 팀장에게 연동 키를 받는다. 그전에는 화면의 메신저를 쓴다 |
| `CHAT_SCREEN_ONLY` | 403 | 팀 코드로 메신저에 묻거나 승인을 청했다. 사내 메신저는 보안 때문에 외부 연동을 열지 않는다 | 화면 「사내 메신저」에서 묻는다 |
| `HEADS_SCREEN_ONLY` | 403 | 팀 코드로 본부장 면담을 불렀다 | 화면 「인터뷰」에서 쓴다 |
| `HEADS_NOT_READY` | 503 | 본부장 면담 설정이 아직 없다 | 운영진에게 알린다 |
| `HEADS_NOT_OPEN` | 409 | 면담이 아직 열리지 않았다(시간표의 면담 시각부터) | 열린 뒤에 다시 보낸다 |
| `HEADS_CLOSED` | 409 | 마지막 확정과 함께 면담이 닫혔다 | 보내지 않는다 |
| `HEADS_BUSY` | 429 | 같은 본부장에게 보낸 앞 말의 답을 기다리는 중이다 | 답이 온 뒤 같은 요청 id로 다시 보낸다 |
| `HEADS_LIMIT` | 429 | 본부장 면담 질문을 다 썼다 | 보내지 않는다 |
| `HEADS_CHANGED` | 409 | 화면이 본 뒤에 팀원이 같은 본부장과 면담을 이어 갔다(질문 수는 쓰지 않음) | 대화를 다시 읽고 보낸다 |
| `MEMBER_REQUIRED` | 400 | 묻는 팀원을 고르지 않았다 | 화면에서 묻는 사람(서약 명단의 이름)을 고른다 |
| `NOTHING_TO_ACCEPT` | 409 | 받아들일 조건이 없다 | 면담을 다시 읽는다 |
| `NOTHING_TO_END` | 409 | 끝낼 면담이 없다 | 면담을 다시 읽는다 |
| `NOTHING_TO_JUDGE` | 409 | 판정을 기다리는 칸이 없다(운영 화면) | 다시 읽는다 |
| `CODE_EMPTY` | 400 | 종이 코드를 넣지 않았다 | 종이에 적힌 코드를 넣는다 |
| `CODE_BAD_CODE` | 400 | 맞는 종이 코드가 아니다 | 종이의 여덟 글자를 다시 본다 |
| `CODE_SCENE` | 400 | 본부장이 보여 주기로 한 회의 장면과 다른 종이다 | 본부장 자리에서 맞는 장면 종이로 바꿔 받는다(시도를 쓰지 않는다) |
| `CODE_NO_GRANT` | 400 | 이 종이를 받을 면담 기록이 팀에 없다 | 보내지 않는다 |
| `CODE_LEVEL` | 400 | 면담에서 받은 단계(일부·전부)와 다른 종이다 | 건넨 분께 확인한다 |
| `CODE_DONE` | 409 | 이미 등록한 종이다 | 보내지 않는다 |
| `CODE_CLOSED` | 409 | 마지막 확정 뒤라 종이 등록을 받지 않는다 | 보내지 않는다 |
| `CODE_LOCKED` | 429 | 틀린 종이 코드가 많아 잠시 받지 않는다 | `Retry-After`만큼 기다린 뒤 다시 |
| `DISPUTE_SCREEN_ONLY` | 403 | 부서 사이 이견의 정리를 팀 코드로 보냈다 | 사내 메신저 「부서 사이 이견」 화면에서 근거 카드로 낸다 |
| `DISPUTE_LOCKED` | 403 | 정리하지 않은 부서 사이 이견에 걸린 정책·상품별 조치를 바꾸려 했다(기본값으로 되돌리기는 된다) | 「사내 메신저」의 「부서 사이 이견」에서 그 이견을 먼저 정리한다 |
| `DISPUTE_DONE` | 409 | 이미 정리한 이견입니다. 정리는 다음 확정 뒤에도 그대로입니다 | 다시 낼 필요가 없다. 걸린 정책의 승인을 요청한다 |
| `DISPUTE_TRIES` | 409 | 그 이견의 정리 횟수를 이번 확정 구간에 다 썼다 | 다음 확정 구간에 다시 |
| `FEEDBACK_CLOSED` | 403 | 운영진이 결과를 공개하기 전에 운영 로그를 불렀다 | 결과 공개 뒤에 다시 부른다 |
| `ERROR` | 503 | 메신저가 지금 답하지 못했다. 세지 않는다 | 잠시 뒤 다시 묻는다 |
| `UNKNOWN_YEAR` | 404 | 없는 시즌이다 | `GET /api/years`의 `id` 확인 |
| `UNKNOWN_TABLE` | 404 | 그 시즌에 없는 표다 | `GET /api/years/:id/tables`의 이름 확인 |
| `YEARS_CLOSED` | 423 | 인계 후 시뮬레이션 중이 아닐 때 인계 후 시즌을 불렀다. 인계 후 시뮬레이션 동안이나 결과가 공개된 뒤 지난 시즌에 넣거나, 검증하거나, 다음 턴으로 넘기거나 되돌리려 해도 이 코드다 | 인계 후 4개 시즌은 시뮬레이션이 진행 중일 때만 받는다. 지난 시즌은 시뮬레이션 동안 쉬고, 그 앞뒤로 결과 공개 전까지 된다 |
| `ARCHIVE_LOCKED` | 403 | 구 ERP에 남은 지난 시즌을 읽으려 했다 | 구 ERP 조회를 연 뒤에 읽는다 |
| `NO_RECORD` | 404 | 남은 것이 없는 지난 시즌을 읽으려 했다 | 그때 일한 사람에게 메신저나 인터뷰로 묻는다 |
| `CONFIG_MISSING` | 500 | 운영 설정을 읽지 못했다 | 운영진에게 알린다 |
| `NOT_PRACTICE` | 403 | 인계 후 4개 시즌에 검증을 불렀다 | 검증은 지난 시즌에서만 된다 |
| `NO_RUNS_LEFT` | 429 | 그 시즌의 검증 20번을 다 썼다. 기다려도 늘지 않는다 | 다른 시즌에 검증한다 |
| `TURN_NOT_YET` | 429 | 인계 후 시즌의 턴은 시계에 맞춰 닫힌다. 창을 연 때부터 턴마다 같은 몫이 지나야 그 턴을 닫는다. 아무것도 바뀌지 않았다 | `Retry-After`초 뒤 같은 요청 id로 다시 보낸다. 스타터는 기다렸다 다시 보낸다 |
| `CHANGED_BY_TEAMMATE` | 409 | 정책이나 값을 갖는 상품별 조치(지금 리오더·사이즈 재배분 말고)를 저장하며 보낸 `base`(본 지금 값)와 서버의 지금 값이 다르다. 그사이 팀원이 바꿨다. 아무것도 넣지 않았다 | 본문의 `current`·`by`·`at`을 보고 다시 정한다 |
| `AGENT_ELSEWHERE` | 409 | 같은 팀의 다른 실행(`x-agent-run`)이 인계 후 시즌을, 또는 같은 지난 시즌을 부르고 있다. 인계 후 시즌은 팀에 에이전트 하나, 지난 시즌은 시즌마다 하나 | 그쪽을 끄거나 다른 지난 시즌을 고른다. 그쪽이 부르지 않은 지 오래되면 이 실행이 넘겨받는다 |
| `ROUND_MISMATCH` | 409 | 보낸 `expected_round`가 서버의 지금 턴과 다르다. 아무것도 넣지 않았다 | 응답의 `round`가 지금 턴이다. 그 턴을 다시 읽고 거기서 잇는다(10장 「턴」) |
| `GENERATION_MISMATCH` | 409 | 보낸 `expected_generation`과 다르다. 그 사이 누가 그 시즌을 되돌렸다. 아무것도 넣지 않았다 | 응답의 `generation`과 `round`가 지금 것이다. state를 다시 읽고 거기서 잇는다(10장 「턴」) |
| `SEASON_DONE` | 409 | 끝난 시즌에 넣거나 「다음 턴으로」를 불렀다 | 그 시즌에는 더 넣을 수 없다. 다음 시즌으로 간다 |
| `ROUND_CLOSED` | 409 | 1턴을 닫은 인계 후 시즌에 `reset`을 불렀다 | 인계 후 시즌은 1턴을 닫은 뒤에는 1턴으로 되돌릴 수 없다. 지금 턴에서 잇는다 |
| `INVALID_RECORD` | 400 | 보낸 기록 가운데 받을 수 있는 것이 하나도 없다 | `error` 문장에 몇 번째가 왜 틀렸는지 있다. 양식은 `inbox`의 `forms` |
| `RECORDS_FULL` | 409 | 그 시즌에 넣은 기록이 4,000줄을 넘었다 | 잘못 넣은 기록을 지운다(10장) |
| `DECISIONS_FULL` | 409 | 그 시즌에 넣은 정책·상품별 조치가 6,000줄을 넘었다 | 같은 값을 되풀이해 보내는 반복을 고친다 |
| `INVALID_RULES` | 400 | 운영 수칙의 형식이 맞지 않는다 | `error` 문장에 어느 줄이 왜 틀렸는지 있다 |
| `RULES_FROZEN` | 423 | 마지막 확정 뒤에 운영 수칙을 저장하려 했다 | 굳은 운영 수칙은 더 고칠 수 없다 |
| `RULES_CHANGED` | 409 | 팀원이 먼저 운영 수칙을 저장했다 | 다시 읽고 고쳐 저장한다 |
| `NOT_FOUND` | 404 | 없는 경로, 테이블, 문서 | 경로 확인 |
| `BAD_REQUEST` | 400·413 | 요청의 형식이 틀렸다(JSON이 아님, 본문이 객체 `{ … }`가 아님, 없는 직원). 본문이 너무 크면 413 | `error` 문장 확인 |
| `SERVER_ERROR` | 500 | 서버 오류 | 잠시 뒤 다시. 이어지면 운영진에게 |

## 7. MCP

STRATA MCP 서버는 Streamable HTTP(JSON 응답)이고 인증은 팀 코드다.

**Claude Code**

```bash
claude mcp add --transport http strata <API 주소>/mcp \
  --header "Authorization: Bearer <팀 코드>"
```

**Claude Desktop** (`claude_desktop_config.json`, Node.js 필요)

```json
{
  "mcpServers": {
    "strata": {
      "command": "npx",
      "args": ["-y", "mcp-remote", "<API 주소>/mcp", "--header", "Authorization:${STRATA_AUTH}"],
      "env": { "STRATA_AUTH": "Bearer <팀 코드>" }
    }
  }
}
```

다른 MCP 클라이언트도 HTTP 주소와 `Authorization` 헤더를 넣을 수 있으면 붙는다.

연결은 되는데 `tools/list`가 빈 목록이면 행사 전·서약 전이거나 팀 코드가 틀린 것이다. 같은 팀 코드로 `GET /api/state`를 불러 `401`이면 코드를, `423`이면 서약을 확인한다.

| MCP 도구 | 하는 일 |
|---|---|
| `list_staff`, `get_staff_chat` | 직원과 남은 질문 수. 대화 내역. 묻기와 승인 받기는 화면 「사내 메신저」에서만 된다 |
| `list_systems` | 사내 시스템과 열림 여부. 사내 표의 줄은 MCP로 읽지 않는다(「사내 시스템」 화면에서 조회하고 내려받는다) |
| `list_documents`, `read_document` | 문서 목록과 본문 |
| `get_state`, `get_definitions`, `get_skus`, `get_daily`, `get_ledger`, `get_decisions` | 같은 이름의 REST 읽기와 같다. `get_skus`만 `{ skus, stale }`로 온다(REST는 헤더 `X-Stale`) |
| `get_access`, `get_disputes` | `GET /api/access`(우리 팀이 연 것), `GET /api/disputes`(부서 사이 이견. 정리는 화면에서만)와 같다 |
| `check_deliverable` | 저장한 발표 자료의 링크가 열리는지 확인(`POST /api/deliverable/check`) |
| `set_lever` | 정책 바꾸기. `key`, `value`, `reason` |
| `do_action` | 상품별 조치. `action`, `sku_id`, `reason`. `value`는 조치에 따라 |
| `do_actions` | 상품별 조치를 한 번에 여러 건. `items`(`[{ action, sku_id, value, reason }]`, 200건까지). 하나라도 받을 수 없으면 아무것도 넣지 않는다 |
| `list_signoffs` | 부서마다, 승인 항목마다 열렸는지와 승인해 줄 사람(9장) |
| `list_years` | 지난 시즌과 인계 후 4개 시즌의 목록, `window`, 이번 시즌의 숫자(`now`) |
| `get_year_state`, `get_year_skus`, `get_year_data` | 그 시즌의 상태(지금 턴 `round`가 여기 있다), 상품별 상태, 표 조회(`table`을 빼면 표 목록). `year` |
| `get_year_inbox` | 지금 턴까지 온 서류와 기록 양식. `year` |
| `file_year_records` | 기록 넣기. `year`, `records`(400건까지), `expected_round`·`expected_generation`(선택, 보내면 둘 다) |
| `handoff_docs` | 서류 넘기기. `year`, `items`(`[{ doc_id, owner, records?, note? }]`, 400건까지), `expected_round`·`expected_generation`(선택, 보내면 둘 다) |
| `get_year_handoffs` | 우리 팀이 넘긴 서류(넘긴 차례대로). 처리 결과는 주지 않는다 |
| `get_year_records` | 넣은 기록을 넣은 순서대로 다시 보기(맞았는지는 주지 않는다). `year` |
| `remove_year_records` | 넣은 기록 지우기. `year`와 `records`(지울 자리)나 `all: true`, `expected_round`·`expected_generation`(선택, 보내면 둘 다). 정책과 조치는 그대로다 |
| `set_year_lever` | 그 시즌의 정책 정하기. `year`, `key`, `value`, `expected_round`·`expected_generation`(선택, 보내면 둘 다). `value`가 `null`이면 넣은 값을 지운다 |
| `do_year_actions` | 그 시즌의 상품별 조치를 한 번에 여러 건. `year`, `items`(`[{ action, sku_id, value, reason }]`, 400건까지. `reason`은 그 조치의 변경 사유이고 빼도 된다), `expected_round`·`expected_generation`(선택, 보내면 둘 다) |
| `advance_year` | 「다음 턴으로」. 지금 턴을 닫고 다음 턴으로 넘어간다. `year`, `expected_round`·`expected_generation`(꼭), `request_id` |
| `reset_year` | 그 시즌에 넣은 정책·조치와 기록을 모두 지우고 1턴으로 되돌린다. 지난 시즌은 언제나, 인계 후 시즌은 1턴을 닫기 전에만 된다. `year` |
| `get_year_rules`, `set_year_rules` | 운영 수칙 읽기와 저장(`book`) |
| `get_year_result` | 검증. 지난 시즌만. `year` |
| `get_year_runs` | 지난 검증 목록. 검증마다 그때 받은 결과를 새것부터, 횟수를 쓰지 않는다. `year` |
| `get_years_live` | 인계 후 시뮬레이션 동안 우리 에이전트의 지금 상태(`GET /api/years/live`) |
| `get_journal` | 운영 로그. 결과 공개 뒤 우리 팀 것만(`GET /api/journal`) |

- MCP 오류는 `isError: true`와 `[코드] 문장` 형식의 글로 온다. 코드는 6장과 같다. `structuredContent`에 `code`, `retry_after`(초), `retryable`이 있다. `retryable`이 `true`면 기다렸다가 같은 `request_id`로 다시 보낸다. 턴이 어긋난 오류(`ROUND_MISMATCH`, `GENERATION_MISMATCH`, `SEASON_DONE`, `ROUND_CLOSED`)에는 REST 오류 본문과 같은 `round`(지금 턴)도 있다. 연동 키가 없거나 한도를 넘어 거절된 호출도 「연동」 화면의 최근 호출에 남는다.
- 처음 연결할 때(`initialize`) 호출 한도와 한 번에 보내는 건수, 검증 횟수를 알려 준다. MCP 도구마다의 필수 칸과 고를 수 있는 이름은 `tools/list`의 스키마에 있다.
- 이번 시즌의 정책과 상품별 조치를 MCP로 바꿀 때도 변경 사유가 꼭 있어야 하고, 한도와 변경 번호가 REST와 같다. AI가 바꿀 때도 변경 사유는 팀이 확인한다. 지난 시즌·인계 후 시즌의 정책에는 변경 사유를 받지 않고, 상품별 조치의 까닭(`reason`)은 빼도 된다.
- 쓰는 도구(`set_lever`, `do_action`, `do_actions`, `set_year_rules`, `set_year_lever`, `do_year_actions`, `file_year_records`, `handoff_docs`, `remove_year_records`, `advance_year`, `reset_year`)는 `request_id`를 받는다(4장 응답 끝). 응답을 받지 못해 같은 호출을 다시 보낼 때 같은 값을 싣는다.
- 상품별 조치의 이름 칸은 REST에서는 `type`, MCP에서는 `action`이다.
- `expected_round`·`expected_generation`의 뜻과 `409 ROUND_MISMATCH`·`409 GENERATION_MISMATCH`는 REST와 같다(10장 「턴」).

## 8. 회사 원본 DB

이 회사는 원본 DB를 밖으로 열지 않는다. IT·데이터 팀장에게 DB 접속을 요청하면 열 수 없다고 답하고 추출로 안내한다.

- 사내 표는 「사내 시스템」 화면에서 한 번에 31일까지 조회하고 내려받는다.
- 전 기간 파일은 IT·데이터 팀장에게 메신저로 추출을 요청한다(무엇·기간·용도·보관을 함께 적는다).
- 지난 시즌과 인계 후 시즌의 표는 연동 키로 `/api/years/:id/data/:table`에서 읽는다(10장).
- `GET /api/access`의 `db`는 늘 닫혀 있다.

## 9. 승인

부서의 정책은 그 부서 담당자의 승인을 받은 뒤에 바꿀 수 있다. 화면 「사내 메신저」에서 담당자에게 어느 정책을 어떻게 바꾸려는지, 왜 바꾸는지 말하고 승인을 받는다. 상품별 조치도 맡은 부서의 승인이 있어야 건다. 예약 배송과 기본값으로 되돌리기는 승인 없이 할 수 있다(4장).

승인은 부서 전체가 아니라 승인 항목마다 받는다. 같은 일을 다루는 정책과 상품별 조치가 한 항목이다(예: 자체 기획전 참여율과 상품 기획전 참여). 한 항목의 승인으로 같은 부서의 다른 항목은 열리지 않는다.

- 담당자마다 자기 일에서 요청하는 근거가 하나씩 있다(`GET /api/signoffs`의 `checks[].ask`). 팀은 회사 자료의 줄을 근거 카드(1~4줄, 줄마다 자료 · 항목 · 대상 · 값)로 보여 준다. 카드의 형식과 고를 수 있는 자료는 부서 사이 이견의 카드와 같다(`GET /api/signoffs`의 `card.sources`).
- 담당자는 카드의 줄이 회사 자료에 있는지와, 그 줄로 자기가 요청한 근거를 확인할 수 있는지만 본다. 그 숫자가 크든 작든 무엇을 바꿀지는 팀이 정한다. 근거가 확인되면 확인한 것을 한 줄로 되짚고 우려 사항을 말한다. 같은 항목의 다른 담당자가 요청한 근거도 그 카드로 확인되면 그 담당자도 근거를 받는다.
- 메신저 글에 숫자를 적은 근거는 확인하지 않는다(담당자가 근거 카드로 보여 달라고 답한다).
- 팀이 우려 사항에 우리 말로 회신하면 승인이 완료되고, 회신 내용은 승인 기록에 남는다. 담당자의 말을 그대로 옮긴 회신과 다른 항목에 낸 회신과 같은 글은 다시 묻는다. 결선 질문은 모든 팀에 같은 두 가지이며 평가표에 있다.
- 값은 화면에 보이는 그대로 넣는다. 사내 시스템 표에서 %로 보이는 비율은 %의 수로(36.9), 음수는 앞에 -를 붙인다. 칸의 단위는 `card.sources[].roles[].unit`에 있다.
- 대상에 맞는 줄이 자료에 없거나 대상이 여러 줄에 맞으면 그 항목의 대상이 무엇인지(예: 「발주번호 · 구분」) 알려 주고 오류로 세지 않는다. 대상이 가리키는 한 줄에 그 값이 없으면 몇 번째 줄인지 알려 주고 오류로 센다. 승인 항목 하나에 오류는 확정 구간마다 다섯 번까지이고, 확정이 지나면 다시 센다. 줄은 맞지만 요청한 근거가 확인되지 않은 카드는 무엇이 빠졌는지 알려 주고 오류로 세지 않는다.
- 화면의 「승인 받기」를 누르고 보내면 말투와 상관없이 그 항목의 승인 건으로 읽는다. 누르지 않고 "승인 부탁드립니다"라고 말해도 받는다. 승인 요청도 같은 담당자에게는 한 번에 하나씩 보낸다.
- 질문 수: 직원에게 보낸 메시지는 답이 무엇이든 질문 1개로 센다. 세지 않는 것 다섯(`counted`가 `false`)은 FAQ 「메신저 질문은 어떻게 세나요?」에 있다. 승인 요청과 권한 요청은 50개를 다 쓴 뒤에도 보낼 수 있다.
- 자료를 받아도 승인 항목은 열리지 않는다(메신저로 요청한 자료, 인터뷰에서 받은 자료, 목록의 자료 모두). 항목은 그 항목의 담당자 모두에게 승인을 받아야 열린다. 목록의 자료를 받는 것만으로는 열리지 않는다. 담당자가 승인할 때 그 항목을 다루는 자기 자료를 함께 보내 주기도 한다.
- 목록에 없는 부서 자료 가운데 일부는 요청하면 그 자료를 가진 담당자가 내주기 전에 요청하는 근거를 말한다. 근거 카드로 보여 주면 그 자료를 보내 준다(화면에서만 낸다. 메신저 글에 적은 숫자는 확인하지 않는다). 근거 카드는 담당자에게 그 자료를 글로 먼저 요청한 뒤에 낸다. 글로 요청한 메시지는 질문 1개, 근거 카드를 보낸 메시지는 세지 않는다.
- 승인은 화면에서만 받는다. 어느 항목이 열렸는지는 연동으로도 `GET /api/signoffs`(MCP `list_signoffs`)에서 본다.
- 부서마다 같은 일을 다르게 보는 곳이 있다. 두 사람의 말이 다른 일은 사내 메신저 「부서 사이 이견」에서 근거 카드(줄마다 자료 · 항목 · 대상 · 값)로 두 사람의 말을 같은 건의 숫자로 함께 재야 그 일의 정책을 승인 받을 수 있다. 정리도 화면에서만 낸다. 카드를 쓰는 법과 횟수는 FAQ 「담당자가 「부서 사이 이견」에서 먼저 정리해 오라고 합니다」에 있다. 상태는 `GET /api/disputes`에서 본다.
- 승인은 인계 후 4개 시즌에도 그대로 쓰인다. 운영 수칙과 운영 에이전트는 승인을 받은 정책과 상품별 조치만 움직인다.

`GET /api/signoffs` (부서 셋만. 생산과 MD의 항목은 줄였다)

```json
{
  "off": false,
  "departments": [
    { "dept": "production", "label": "생산", "open": false, "files": 0,
      "people": [{ "key": "production", "name": "최동민", "title": "생산 팀장" }, { "key": "finance", "name": "석영모", "title": "재무·회계 팀장" }, { "key": "qc", "name": "이도겸", "title": "QC 파트장" }],
      "bundles": [
        { "key": "reorder_speed", "label": "리오더 결정과 결재", "dept": "production", "open": false, "levers": ["..."],
          "people": [{ "key": "production", "name": "최동민", "title": "생산 팀장" }, { "key": "finance", "name": "석영모", "title": "재무·회계 팀장" }] },
        "..."
      ] },
    { "dept": "md", "label": "MD", "open": false, "files": 0,
      "people": [{ "key": "md", "name": "박준혁", "title": "MD 팀장" }, { "key": "design", "name": "한유라", "title": "디자인 실장" }, { "key": "offline", "name": "오하람", "title": "오프라인 영업 팀장" }],
      "bundles": ["..."] },
    { "dept": "marketing", "label": "마케팅", "open": false, "files": 1,
      "people": [{ "key": "marketing", "name": "윤서진", "title": "마케팅·PR 팀장" }, { "key": "finance", "name": "석영모", "title": "재무·회계 팀장" }],
      "bundles": [
        { "key": "ad", "label": "광고 예산과 배분", "dept": "marketing", "open": true,
          "levers": [{ "key": "ad_budget", "label": "상품 일 광고비" }, "..."],
          "people": [{ "key": "marketing", "name": "윤서진", "title": "마케팅·PR 팀장" }, { "key": "finance", "name": "석영모", "title": "재무·회계 팀장" }] },
        { "key": "promo", "label": "기획전 참여", "dept": "marketing", "open": false, "levers": ["..."], "people": [{ "key": "marketing", "name": "윤서진", "title": "마케팅·PR 팀장" }] }
      ] }
  ]
}
```

- `bundles[].open`이 `true`인 항목의 정책과 상품별 조치(`levers`)를 바꿀 수 있다. 항목의 `people`이 그 항목을 승인해 줄 수 있는 사람이다.
- 부서의 `open`은 그 부서의 항목이 모두 열렸을 때 `true`다. 부서의 `people`은 그 부서 아래 승인 항목들의 담당자를 합친 목록이다. 승인은 화면 「사내 메신저」에서 그 항목의 `bundles[].people`에 있는 사람에게 청한다(위 예에서 재무·회계 팀장은 생산 부서 가운데 「리오더 결정과 결재」만, 마케팅 부서 가운데 「광고 예산과 배분」만 승인한다). `files`는 그 부서에서 건네받은, 목록에 없는 자료의 수다.
- `off`가 `true`면 운영진이 승인을 꺼 둔 것이다. 그동안은 모두 열려 있다.
- 정책과 상품별 조치가 어느 부서 것인지는 `GET /api/definitions`의 `track`에, 지금 바꿀 수 있는지는 `open`에 있다.

## 10. 지난 시즌과 인계 후 4개 시즌

16:15 마지막 확정으로 팀은 업무를 인계한다. 그 뒤 같은 회사의 인계 후 4개 시즌을 남긴 정책, 운영 수칙, 운영 에이전트가 운영한다. 지난 시즌은 회사가 전에 겪은 시즌이다. 운영 에이전트는 낮 동안 지난 시즌으로 검증하며 만든다. 둘은 같은 경로를 쓰고 같은 세 턴으로 흐른다. 어떤 시즌이 있는지는 `GET /api/years`로 본다.

| 메서드 | 경로 | 용도 |
|---|---|---|
| GET | `/api/years` | 시즌 목록(시즌마다 지금 턴 `round`), `window`, 결과 공개 여부(`reveal`), 이번 시즌의 숫자(`now`). 공개 뒤에는 우리 팀의 결과(`results`) |
| GET | `/api/years/:id/state` | 지금 턴(`round`), 회사 숫자(`signals`), 조건(`terms`), 16:15에 남긴 정책(`left_policy`. 인계 뒤에는 고칠 수 없는 셋 가운데 회사 기본값과 다른 것), 16:15에 남긴 상품별 조치와 변경 사유(`day_actions`), 넣을 수 있는 정책과 지금 값(`levers`. 인계 때 회사 기본값에서 시작한다), 그 값을 정하는 곳(`lever_from`: `tool` 운영 에이전트가 넣은 값 · `rule` 운영 수칙 · `company` 회사 기본값. 인계 후 시즌에 `rule`인 정책은 운영 수칙이 그 시즌의 숫자로 정해 `levers`의 값이 `null`이다), 넣을 수 있는 상품별 조치(`actions`), 넣은 정책·조치 수(`decisions`). 되돌린 횟수(`generation`. 쓰기와 「다음 턴으로」에 `expected_generation`으로 싣는다)도 |
| GET | `/api/years/:id/skus` | 그 시즌의 상품별 상태. 그 턴의 날(1턴은 시즌 첫날)에 본 상태다. 칸은 `/api/skus`와 같다 |
| GET | `/api/years/:id/tables` | 그 시즌의 표 목록(`table_name`, `rows`) |
| GET | `/api/years/:id/data/:table` | 그 시즌의 표 조회. 지금 턴의 날 전날까지의 줄만 온다. 한 번에 기본 1000행, 최대 5000행(`limit`). 응답의 `total`이 전체 행 수이고 나머지는 `offset`으로 받는다. 컬럼 필터는 없다(주면 `400 UNSUPPORTED_FILTER`) |
| GET | `/api/years/:id/inbox` | 지금 턴까지 온 서류(`docs`. 서류마다 온 턴 `round`)와 기록 양식(`forms`). 지난 시즌이면 그때 담당자가 넣은 기록(`staff_records`)도 지금 턴까지 |
| GET | `/api/years/:id/records` | 우리 팀이 넣은 기록을 넣은 순서대로(`records`). 맞았는지는 주지 않는다. 지울 자리 칸이 그대로 있다 |
| POST | `/api/years/:id/records` | 기록 넣기. `{ "records": [...] }`, 400건까지. `expected_round`·`expected_generation`(선택, 보내면 둘 다) |
| GET | `/api/years/:id/handoffs` | 우리 팀이 넘긴 서류(넘긴 차례대로). 처리 결과는 주지 않는다 |
| POST | `/api/years/:id/handoffs` | 서류 넘기기. `{ "items": [{ doc_id, owner, records?, note? }] }`, 400건까지. `expected_round`·`expected_generation`(선택, 보내면 둘 다). 아래 「넘기기」 |
| POST | `/api/years/:id/records/remove` | 넣은 기록 지우기. `{ "records": [자리…] }`나 `{ "all": true }`. `expected_round`·`expected_generation`(선택, 보내면 둘 다). 정책과 조치는 그대로다 |
| POST | `/api/years/:id/levers` | 정책 정하기. `value`가 `null`이면 넣은 값 지우기. `expected_round`·`expected_generation`(선택, 보내면 둘 다) |
| POST | `/api/years/:id/actions` | 상품별 조치 넣기. 하나(`{ type, sku_id, value, reason }`)나 여러 건(`{ items: [...] }`, 400건까지). `reason`은 그 조치의 변경 사유(빼도 된다, 300자까지)이다. 예선 점수에는 쓰지 않는다. 운영 로그에 남아, 결선에서 결과가 나오기 전에 남긴 근거로 결선 평가자와 대표가 읽는다. `expected_round`·`expected_generation`(선택, 보내면 둘 다) |
| POST | `/api/years/:id/advance` | 「다음 턴으로」. 지금 턴을 닫고 다음 턴으로 넘어간다. `{ "expected_round": <지금 round.index>, "expected_generation": <지금 generation> }`(꼭). 3턴에서 부르면 그 시즌이 끝난다. 선택 칸 `report`(그 턴의 에이전트 보고: `handle` ok·failed·timeout·invalid, `handle_ms`, `fresh`, `sent`, `rejected`, `note`)는 「인계 후 운영」 화면과 운영진 화면에 보이고 점수에는 쓰지 않는다(스타터가 싣는다) |
| POST | `/api/years/:id/reset` | 그 시즌에 넣은 정책·조치와 기록을 모두 지우고 1턴으로 되돌린다. 지난 시즌은 언제나, 인계 후 시즌은 1턴을 닫기 전에만 된다 |
| GET | `/api/years/:id/runs` | 지난 검증 목록. 지난 시즌만, 횟수를 쓰지 않는다 |
| GET | `/api/years/:id/result` | 검증. 지난 시즌만 |
| GET | `/api/years/live` | 인계 후 10분 동안 우리 에이전트의 지금 상태(`state`: `waiting` · `working` · `stalled`(`stall_seconds`초 넘게 호출 없음) · `done` · `none`), 지금 시즌과 턴(`current`), 닫은 턴마다의 때와 턴 보고(`turns[].report`), 창이 열린 뒤의 호출·오류 수와 오류 코드(`codes`), 마지막 호출에 서버가 턴을 닫을 때까지 기다리라고 답했는지(`waits_turn`), 턴 시계(`window.turn_pace`: 시즌 s의 턴 r은 `from` + (s × `rounds` + r + 1) × `slot_seconds`초 뒤에 닫을 수 있다). 닫은 턴마다 그 턴까지 우리 회사가 낸 순매출·영업이익·현금(`turns[].money`: `day`, `net_revenue`, `operating_profit`, `cash_end`)도 온다. 「인계 후 운영」 화면이 이것을 그린다. 기준이나 그대로 둔 회사와 견준 값, 점수, 기록이 맞았는지는 없다 |
| GET | `/api/years/rules` | 운영 수칙(`book`), 굳었는지(`frozen`), 조건에 쓸 수 있는 숫자(`signals`), 운영 수칙을 쓸 수 있는 정책(`levers`), 한도(`limits`) |
| PUT | `/api/years/rules` | 운영 수칙 저장. `{ "book": … }`. 통째로 바뀐다 |

### 턴

지난 시즌도 인계 후 시즌도 한 시즌이 세 턴으로 흐른다. 팀이 오늘 13:15에 회사를 받고 세 번 확정하듯, 운영 에이전트는 시즌 첫날 회사를 받고 27일째와 58일째에 다시 일한다.

| 턴 | 날 | 받는 것 |
|---|---|---|
| 1턴 | 시즌 첫날(0일째) | 시즌을 앞두고 쌓인 서류(인계 후 시즌은 90건쯤, 지난 시즌은 130건쯤)와 시즌 첫날의 회사 |
| 2턴 | 27일째 | 1턴 뒤에 새로 온 서류 몇 건과 27일째의 회사 |
| 3턴 | 58일째 | 2턴 뒤에 새로 온 서류(시즌마다 몇 건에서 수십 건)와 58일째의 회사 |

지금 턴은 서버가 정한다. `state`의 `round`로 읽는다. 아래는 2턴의 `round`다.

```json
"round": { "index": 1, "day": 27, "of": 3, "next_day": 58, "done": false }
```

- `index`는 0부터 센다. `index`가 0이면 1턴, 1이면 2턴, 2이면 3턴이다. `day`는 그 턴의 날, `of`는 턴 수다. `next_day`는 다음 턴의 날이고 3턴에서는 `null`이다. `done`이 `true`면 그 시즌이 끝났다.
- 정책과 상품별 조치는 넣은 턴의 날부터 적용된다. 1턴에 넣은 것은 시즌 첫날부터, 2턴에 넣은 것은 27일째부터다. 날은 서버가 찍고 팀이 정하지 못한다. 다음 턴의 서류와 숫자는 그 턴이 되기 전에는 볼 수 없다.
- `POST /api/years/:id/advance`(「다음 턴으로」)를 부르면 지금 턴이 닫히고 시즌이 다음 턴의 날까지 흐른다. 본문 `{ "expected_round": <지금 round.index>, "expected_generation": <지금 generation> }`를 꼭 보낸다. 응답 `{ "round": {…} }`는 넘어간 뒤의 턴이다. 3턴에서 부르면 `done`이 `true`가 되고 그 시즌이 끝난다.
- 닫힌 턴에 넣은 정책과 조치는 지우거나 고칠 수 없다. 다음 턴에서 같은 정책이나 같은 상품의 같은 조치에 새 값을 걸 수는 있다. 그 값은 그 턴의 날부터 적용된다.
- 기록은 그 서류가 온 턴 안에서만 넣고, 고치고, 지운다. 「다음 턴으로」 넘어가면 앞 턴에 온 서류의 기록은 그대로 굳는다(「서류와 기록」). 끝난 시즌에는 아무것도 넣을 수 없다(`409 SEASON_DONE`).
- 쓰기 다섯(`records`, `records/remove`, `handoffs`, `levers`, `actions`)은 본문에 `expected_round`를 받는다. 값은 읽은 `round.index`(0부터)다. 이것을 적어 보내면, 서버의 지금 턴과 다를 때 넣지 않고 `409 ROUND_MISMATCH`와 지금 턴(`round`)을 돌려준다. 안 보내면 지금 턴으로 받는다. 읽은 턴과 넣는 턴이 어긋나지 않게 늘 보내는 편이 안전하다.
- 쓰기 다섯과 「다음 턴으로」는 `expected_generation`(state의 `generation`)도 받는다. 시즌을 되돌리면 `round.index`가 다시 0이라 번호만으로는 되돌리기 전에 읽은 쓰기를 가리지 못한다. 그래서 `expected_round`를 보낼 때는 `expected_generation`도 꼭 함께 보낸다(빠지면 `400 INVALID_VALUE`). 보낸 세대가 지금 세대와 다르면 넣지 않고 `409 GENERATION_MISMATCH`와 지금 세대·턴을 돌려준다.
- 「다음 턴으로」의 응답을 받지 못해 같은 요청 id로 다시 보내면 처음 응답을 그대로 돌려준다(`replayed`). 새 요청 id로 보냈는데 이미 넘어가 있으면 `409 ROUND_MISMATCH`(마지막 턴을 닫은 뒤면 `409 SEASON_DONE`)가 온다. 어느 쪽이든 두 턴이 넘어가지 않는다. 응답의 `round`에서 잇는다.
- `POST /api/years/:id/reset`은 그 시즌에 넣은 것을 모두 지우고 1턴으로 되돌린다. 지난 시즌은 언제나 된다. 인계 후 시즌은 1턴을 닫기 전에만 되고, 닫은 뒤에는 `409 ROUND_CLOSED`다. 뒤 턴의 일을 보고 첫날로 돌아가 고칠 수는 없다. 멈췄다 다시 켠 운영 에이전트는 서버의 지금 턴에서 잇는다.

**한 턴의 호출.** 상태·상품·서류를 읽고, 넣을 기록·정책·상품별 조치·넘기기를 보낸 뒤 「다음 턴으로」를 부른다. 시즌의 표는 판단에 필요할 때 더 읽는다.

| 차례 | 호출 | 횟수 |
|---|---|---|
| 1 | `GET /api/years/:id/state` | 1 |
| 2 | `GET /api/years/:id/skus` | 1 |
| 3 | `GET /api/years/:id/inbox` | 1 |
| 4 | `POST /api/years/:id/records` | 기록 400건마다 1 |
| 5 | `POST /api/years/:id/handoffs` | 넘길 서류가 있으면 400건마다 1 |
| 6 | `POST /api/years/:id/levers` | 정책 하나마다 1 |
| 7 | `POST /api/years/:id/actions` | 조치 400건마다 1 |
| 8 | `POST /api/years/:id/advance` | 1 |

- 넣을 것이 없는 턴은 4회다. 기록과 조치를 한 묶음씩 넣고 정책 둘을 바꾸는 턴은 8회다(넘기기를 더하면 9회).
- 턴마다 4~8회라고 치면 4개 시즌 × 세 턴을 다 진행하면 48~96회이고, 시작할 때 한 번씩 읽는 것(팀 상태, 시즌 목록, 이번 시즌 상품, 정책·조치 양식) 4회가 더 든다. 날별 표를 읽으면 턴마다 표 하나에 5,000행당 1회가 더 든다.
- 턴은 회사 시계에 맞춰 닫히므로(인계 후 시뮬레이션 10분의 앞쪽 대부분을 열두 턴에 나눈 때마다 한 턴. 마지막 턴은 창이 닫히기 조금 전에 닫을 수 있다) 이 정도면 팀당 분당 120회(5장)를 넘지 않는다. 정책을 많이 바꾸거나 표를 여럿 읽어 넘으면 `429`와 `Retry-After`가 오고, 그만큼 기다렸다 같은 요청을 다시 보낸다.

### 시즌 목록

`GET /api/years`

```json
{
  "window": { "open": false, "until": null, "server_now": "2026-12-05T08:14:02.118Z" },
  "reveal": false,
  "now": { "label": "26FW", "signals": { "<숫자 key>": 0, "…": 0 }, "terms": { "…": "…" } },
  "years": [
    { "id": "…", "label": "27FW", "practice": false, "decisions": 0, "records": 0, "round": { "index": 0, "day": 0, "of": 3, "next_day": 27, "done": false } },
    { "id": "s25", "label": "25FW", "practice": true, "source": "open", "readable": true, "decisions": 0, "records": 0, "runs_left": 20, "round": { "index": 0, "day": 0, "of": 3, "next_day": 27, "done": false } },
    { "id": "s23", "label": "23FW", "practice": true, "source": "archive", "readable": false },
    { "id": "s20", "label": "20FW", "practice": true, "source": "memory", "readable": false, "runs_left": 20 }
  ]
}
```

- 지난 시즌의 `source`는 그 시즌에 한 일과 서류가 남아 있는 곳이고, `readable`은 지금 우리 팀이 읽을 수 있는지다. 읽을 수 없는 시즌에는 `decisions`, `records`가 없다. 기록 없는 시즌(`memory`)도 수칙은 검증할 수 있어 `runs_left`가 온다. 구 ERP 조회를 열지 않은 시즌(`archive`)에는 `runs_left`도 없다.
- `decisions`는 그 시즌에 넣은 정책·조치 수, `records`는 그 시즌에 넣은 서류 기록 수, `round`는 그 시즌의 지금 턴이다. `rule_overridden`은 운영 수칙에 줄이 있는데 그 시즌에 에이전트가 값을 넣어 에이전트의 값이 쓰이는 정책이다(`state`의 같은 칸). 인계 후 시즌에는 `received`(지금 턴까지 온 서류 수, 서류함의 서류 수와 같다)와 `docs`(그 가운데 기록을 하나라도 넣은 서류 수)도 온다.

  | `source` | 남아 있는 곳 | 읽을 수 있나 |
  |---|---|---|
  | `open` | 새 ERP | 누구나 읽는다 |
  | `archive` | 구 ERP | 구 ERP 조회를 연 팀만 「지난 시즌」 화면과 이 API로 읽는다(구 ERP 조회 화면의 표에는 없다). 열기 전에는 `403 ARCHIVE_LOCKED` |
  | `memory` | 남아 있지 않다 | 자료는 읽을 수 없다(`404 NO_RECORD`). 그때 일한 사람에게 묻는다. 수칙 검증(`/result`)과 지난 검증 목록(`/runs`)은 볼 수 있다 |

- `now`는 이번 시즌 첫날의 숫자다. 칸은 `state`의 `signals`, `terms`와 같다.
- 결과가 공개되면 `results`가 생긴다. 이번 시즌(`main`)과 인계 후 시즌마다의 점수 내역이다.

  | 칸 | 뜻 |
  |---|---|
  | `gain` | 영업이익 차이(원). 이번 시즌은 변경 없을 때보다, 인계 후 시즌은 우리가 남긴 정책만으로 낸 영업이익보다 |
  | `ref_gain` | 기준의 영업이익 차이(원). 인계 후 시즌은 점수에 쓴 분모로 `den_common`과 `den_team` 가운데 큰 쪽이다 |
  | `den_common`, `den_team` | 인계 후 시즌만. 기준의 운영 수칙 값과 상품별 조치를 기준이 남긴 정책 위에 얹었을 때 더 번 돈(원, 모든 팀에 같다)과 우리가 남긴 정책 위에 얹었을 때 더 번 돈(원). 각각 그 남긴 정책만으로 낸 영업이익과 견준다 |
  | `left_gain`, `left_ref` | 인계 후 시즌만. 설명용이다(점수에 쓰지 않는다). 남긴 정책만으로 그대로 둔 회사보다 더 번 돈(원)과 기준의 값(원) |
  | `policy_gain`, `policy_ref` | 인계 후 시즌만. 설명용이다(점수는 `gain ÷ ref_gain` 하나로 센다). 운영 수칙과 에이전트의 정책으로(상품별 조치를 빼고) 남긴 정책만보다 더 번 돈(원)과 기준의 값(원) |
  | `action_gain`, `action_ref` | 인계 후 시즌만. 설명용이다. 상품별 조치로 그 위에 더 번 돈(원)과 기준의 값(원). `policy_gain + action_gain = gain`, `policy_ref + action_ref = den_common` |
  | `season_score` | 그 몫의 점수 값. 인계 후 시즌은 0 아래로 내려가지 않는다 |
  | `engine_gain` | 이번 시즌만. 시즌 전체를 다시 계산한 영업이익 차이(원). `gain`은 특별 과제가 더한 이익을 기준까지만 센 값이다 |
  | `calm`, `wave` | 이번 시즌만. 평소 운영의 비율(더 번 돈 ÷ 기준이 더 번 돈, −1~1)과 특별 과제의 비율(−1~1). 특별 과제가 공개되지 않은 판이면 `wave`는 `null`이다 |
  | `calm_gain`, `calm_ref`, `wave_gain`, `wave_ref` | 이번 시즌만. 평소 운영과 특별 과제가 각각 더한 영업이익(원)과 기준의 값(원). `calm`과 `wave`는 이 둘의 비(자른 값)다 |
  | `wave_won` | 이번 시즌만. 각 항목만 뺐을 때와 견준 영업이익 차이(원): `stage` 특별 과제 공개 뒤 새 상품 정책(`stage_`로 시작하는 정책)과 그 상품의 조치, `tf_reorder` 긴급 리오더 TF, `tf_ranking` 랭킹 방어 TF, `tf_preorder` 예약·미배송 TF. 항목 사이에 영향이 겹치므로 더해도 점수가 되지 않는다. 옛 결과나 계산 실패에는 없다 |
  | `failed` | 넣은 값으로 계산하지 못해 0점으로 확정한 것이면 `true` |
  | `filing` | 그 시즌 서류 처리 점수(`score`: 두 묶음을 배점대로 더한 값)와 맞음·틀림·넣지 않음 건수(`correct`·`wrong`·`missing`), 묶음마다의 내역(`filing_parts`: `usual` 평소 서류와 `unusual` 평소와 다른 서류마다 넣어야 할 수 `due`, 맞은 수 `correct`, 틀린 수 `wrong`, 점수 `score` = `(correct − wrong) ÷ due`를 −1~1로 자른 값. 넣어야 할 기록이 없으면 `null`). 예선 점수는 묶음마다 4개 시즌의 `score`를 평균한다(평가표) |

- 인계 후 시즌의 `season_score`는 `gain ÷ ref_gain`을 위로 1, 아래로 0에서 자른 값이다. 이번 시즌은 평소 운영과 특별 과제를 따로 재서 더하므로 `gain ÷ ref_gain`과 같지 않다. 특별 과제가 난 판이면 `max(0, (20 × calm + 10 × wave) ÷ 30)`이고 `calm`과 `wave`는 둘 다 −1까지 내려간다(한 몫에서 낸 손해를 다른 몫에서 뺀다. 0에서 자르는 것은 합 하나다). 특별 과제가 공개되지 않은 판이면 `max(0, calm)`이다. 서류는 인계 후 시즌의 이익에 넣지 않는다(`filing`으로만 센다). 계산식은 평가표 「점수 계산(참가자 계약)」에 있다. 예선 합계와 순위는 화면에서 본다. 이 값과 운영 로그(`GET /api/journal`)로 점수를 다시 셀 수 있다.

### 인계 후 시즌에 달라지는 것

- 인계 후 4개 시즌에는 지난 시즌에 있던 일이 다시 닥친다. 일부 상품에만 닥칠 수 있고, 한 시즌에 여러 가지 일이 서로 다른 상품에 겹칠 수 있다. 닥치는 상품은 카테고리를 가리지 않는다. 어느 상품에 무엇이 닥쳤는지는 알려 주지 않는다.
- 급한 일은 턴 사이에도 온다. 그런 일은 2턴과 3턴에 새로 온 서류와 그날까지의 숫자로 안다.
- 시즌마다 회사는 하나다. 어느 턴에서나 그 시즌의 실제 회사를 그날까지 운영한 모습이 온다. 숫자는 세 가지다.

  | 종류 | 무엇 | 턴에서 보이는 값 |
  |---|---|---|
  | 결과 | 판매, 반품, 창고 재고와 검품 대기(`in_inspection`, `stuck_units`), 늘린 검품 조 하나의 하루 처리 수량, 실제로 들어온 물건, 들어오고 나간 돈 | 그 턴의 날 전날까지 실제로 난 값 |
  | 회사 시스템의 값 | ERP 공장 납기(`factory_leadtime_days`)와 그 납기로 셈한 입고 예정일(`on_order[].ship_date`), 계약 조건(검품 한 조의 하루 인건비, 리오더 회의 한 번의 비용) | 인계 때 장부에 있던 값 + 우리가 넣은 기록 |
  | 서류 | 바깥에서 들어오는 통보, 공문, 정산서, 상담 | 지금 턴까지 온 것 |

- 회사 시스템의 값은 우리가 넣은 기록으로 바뀐다. 납기 기록을 넣으면 그 상품의 `factory_leadtime_days`와 입고 예정일이, 계약 조건 기록을 넣으면 `terms`와 `signals`의 그 값이 바뀐다. 기록하지 않으면 장부 값 그대로다. 실제 납기와 실제 조건은 서류에 있다. `handle`이 받는 `state`는 그 턴의 기록이 들어가기 전 숫자다. 이번 턴에 넣은 계약 조건은 다음 턴 `signals`부터 반영되고, 운영 수칙은 1턴에 넣은 기록까지만 보고 판정한다.
- 인계 후 시즌의 결과(판매, 재고, 검품 대기)는 지금까지 넣은 정책과 조치로 그 턴의 날 전날까지 실제로 난 값이다. 입고 기록은 ERP의 발주 수량을 바꾸지 않는다(ERP는 발주한 수량으로 입고를 잡는다). 들어온 양은 실물로 드러난다. 그날 뒤의 값은 어느 응답에도 없다.
- `terms`와 `signals`는 같은 숫자를 같은 이름으로 싣는다. 운영 수칙도 이 숫자로 판정한다(「운영 수칙」).
- 지난 시즌은 이미 일어난 일의 기록이다. 2턴과 3턴에 보이는 회사는 그때 회사가 실제로 한 운영(`did`, `did_actions`)으로 흘러간 회사다. 우리가 넣은 정책과 조치로 흘러가지 않는다. 우리가 넣은 것은 검증으로 돌려받는다. 우리가 건 상품별 조치의 값은 상품 상태의 `overrides`에 보인다.
- 날짜는 모두 그 시즌의 해로 나온다(27FW면 2027년 12월부터 2028년 봄까지). 날별 표, 상품 상태의 입고 예정일(`on_order[].ship_date`: ERP가 공장 납기로 셈한 입고 예정일), 서류, 넣는 기록의 날짜가 한 달력이다. 날별 표는 지금 턴의 날 전날까지 있다. 지금 턴의 날짜는 시즌 첫날에 `round.day`를 더해 구한다. 줄이 비는 날이 있는 표도 있으니 표의 마지막 줄로 날을 세지 않는다.
- 인계 후 4개 시즌은 인계 후 시뮬레이션 중에만 읽고 쓸 수 있다. 그 밖에는 `423 YEARS_CLOSED`다. 인계 후 시즌의 자료·기록은 연동 키를 받은 운영 에이전트가 팀 코드로 불러야 한다. 화면 로그인으로 부르면 `403 TOOL_ONLY`다. 지난 시즌은 낮 내내 읽고 쓸 수 있다. 다만 인계 후 시뮬레이션 10분 동안은 지난 시즌의 넣기·다음 턴·되돌리기·검증이 쉰다(`423 YEARS_CLOSED`). 운영진이 결과를 공개하면 기록·정책·조치를 넣는 것과 검증만 닫히고, 읽기는 그대로 된다.
- 시즌마다 16:15에 남긴 정책 가운데 인계 뒤에는 고칠 수 없는 셋(리오더 결재 기간, 사이즈 커브 산정 기간, 광고 배분 기준)에서 시작한다. 회사 기본값과 다른 것이 `state`의 `left_policy`에 나온다. 공장 이원화는 공장과 계약을 맺어야 하는 일이라, 인계 뒤에는 에이전트가 바꿀 수 없다(보내면 `400 UNKNOWN_LEVER`). 리오더 결정 주기도 인계 뒤에는 회사 기본값 그대로다(같은 400). 운영 수칙과 에이전트가 고치는 정책 여섯(`levers`)은 16:15의 값을 물려받지 않고 회사 기본값에서 시작한다. 이번 시즌에 찾은 운영 값을 인계 뒤에도 쓰려면 운영 수칙으로 남기거나 에이전트가 넣는다. 16:15에 남긴 상품별 조치도 인계 후 시즌으로 이어지지 않는다. 상품별 조치와 변경 사유는 `state`의 `day_actions`에 오고, 그 시즌에 다시 걸려면 에이전트가 넣는다. 지난 시즌도 인계 후 4개 시즌도 같다. 인계 후 시즌의 상품 상태(`skus`)는 그 값 위에서 운영한 것이다. 지난 시즌의 상품 상태는 그때 회사가 한 운영으로 흘러간 것이다.
- 운영 수칙과 운영 에이전트는 시즌마다 운영 정책을 정한다. 운영 수칙은 시즌 첫날에 한 번, 운영 에이전트는 턴마다 고친다. 고칠 수 있는 정책은 `state`의 `levers`에 있다. 리오더 결재 기간, 사이즈 커브 산정 기간, 광고 배분 기준은 인계 뒤에는 고칠 수 없다. 보내면 `400 UNKNOWN_LEVER`다. TF는 이번 시즌에만 쓰여서 운영 수칙에도 운영 에이전트에도 넣을 수 없다.
- 지난 시즌의 표(`skus`, `data`)는 그 시즌의 사정을 지금 상품 구성에 놓은 것이다. 날짜와 품번이 올해 것이고, 구 ERP의 판매 명세(그때 상품 기준)와 금액이 같지 않다.

### 서류와 기록

`GET /api/years/s25/inbox`

```json
{
  "year": { "id": "s25", "label": "25FW", "practice": true, "start": "2025-12-05" },
  "docs": [{ "id": "D001", "from": "…", "subject": "…", "body": "…", "round": 0 }],
  "forms": [
    { "type": "inbound", "system": "ERP 입고", "key": ["sku_id"],
      "fields": [{ "key": "sku_id", "kind": "sku" }, { "key": "qty", "kind": "int", "unit": "장" }, { "key": "date", "kind": "date" }] },
    { "type": "settlement", "system": "정산", "key": ["channel_id", "month"],
      "fields": [{ "key": "channel_id", "kind": "channel" }, { "key": "month", "kind": "month" }, { "key": "amount", "kind": "int", "unit": "원" }] }
  ],
  "staff_records": [{ "doc_id": "D003", "type": "settlement", "channel_id": "own", "month": "2025-10", "amount": 123456000 }]
}
```

- 인계 후 시즌의 1턴에는 시즌을 앞두고 쌓인 서류가 90건쯤 와 있다(지난 시즌은 130건쯤). 공장이 메신저로 보낸 말(캡처)과 패킹리스트, QC의 화이트보드 메모, 재무의 자금일보와 지출품의 대장, 채널의 정산 내역, 고객 상담 같은 것이다. 2턴과 3턴에는 그 사이 새로 온 협찬 일정 공문, 판매 급증 알림, 패킹리스트, 고객 상담이 더해진다. 한 시즌에 모두 110건쯤이다.
- 인계 전에 이미 발주한 물량의 패킹리스트는 물건이 들어오기 전 턴에 온다. 「입고 예정」이다. 발주한 수량보다 덜 실리거나 더 실리는 일이 있다. ERP의 리오더 표에는 발주한 수량이 그대로 있다. 공장이 김포 풀필먼트로 바로 보낸 물량은 패킹리스트 대신 김포 창고(핏풀)의 입고예정 확정 메일로 오고, 상품은 창고가 쓰는 이름으로 적는다.
- 서류 하나는 `{ "id", "from", "subject", "body", "round" }`이다. `round`는 그 서류가 온 턴(`round.index`와 같이 0부터)이다. 무슨 종류인지는 적혀 있지 않다. `inbox`는 지금 턴까지 온 서류를 다 주므로, 이 턴에 새로 온 것만 보려면 `round`가 지금 `round.index`와 같은 서류를 고른다. 기록을 넣을 수 있는 서류도 이것뿐이다.
- 회사는 지금 이 서류를 담당자가 읽고 회사 시스템에 손으로 옮겨 적는다. 운영 에이전트가 이 일을 받아서 한다.
- 인계 후 4개 시즌의 서류함은 팀마다 다르다. 서류의 번호, 순서, 적힌 형식은 팀마다 다르고 담긴 사실은 모든 팀에 같다. 다른 팀의 기록은 우리 서류함에 맞지 않는다. 지난 시즌의 서류함은 모든 팀에 같다.
- 인계 후 시즌에는 지난 시즌 서류함에 없던 공장이나 양식의 서류가 올 수 있다. 거래 공장과 서류 양식이 바뀔 예정이다. 생산 담당자에게 새 공장의 읽는 법과 연습용 패킹리스트 견본을 요청한다. 견본을 처리해 품번·수량·입고 예정일을 함께 제공되는 확인값과 비교하고, 이 읽는 법을 운영 에이전트에 남긴다. 견본은 실제 발주가 아니므로 기록 API에 등록하지 않는다. 지난 시즌 검증 통과만으로 새 양식 처리가 검증되지는 않는다. 그래도 읽지 못한 서류는 어떻게 할지(미처리로 보고할지, 담당자에게 넘길지)를 미리 정해 둔다.
- 물류·CS 담당자에게 「CS 재분류 연습 견본」을 요청하면 상품 표시·실제 납품 사양·상담 내용을 대조해 처리하는 방법을 확인할 수 있다. 연습 견본은 기록 API에 등록하지 않는다. 실제 서류를 처리할 근거와 판단 규칙을 에이전트에 남긴다.
- 서류는 회사 사람과 거래처가 평소 쓰는 형식 그대로다. 공장과 주고받는 글에는 회사 품번이 없고, 공장과 매장과 고객은 상품을 평소 부르는 말로 적는다. 날짜, 컬러, 사이즈, 수량, 금액을 적는 형식은 보내는 곳마다 다르다. 날짜에 해가 없으면 그 시즌 안의 날짜다. 시즌은 12월에 시작해 이듬해 3월에 끝난다(27FW면 8~12월은 2027년, 1~3월은 2028년).
- 읽는 법은 이 문서에 없다. 지난 시즌의 서류와 그때 담당자가 손으로 넣은 기록(`staff_records`)을 나란히 놓고 찾는다. 담당자도 빠뜨리고 틀린다. 검증 결과에 그때 담당자의 비율이 나란히 나온다.
- 검증은 넣은 **기록**이 맞았는지와, 운영 수칙·에이전트가 넣은 것이 그 시즌 영업이익을 얼마나 움직였는지(차이, 원)를 알려 준다. 영업이익 자체와 기준의 값은 알려 주지 않는다. 조치의 근거는 지난 시즌에 회사가 한 일과 그 결과에서 찾는다: `state`의 `did`(그때 회사가 바꾼 정책), `did_actions`(그때 시즌 중 사건에 한 일: 상품, 조치, 날, 한 줄 설명), `outcome`(그때의 손익). 그때 한 일이 옳았는지는 화면이 판정하지 않는다. 그 일을 겪은 사람에게 묻고 그 시즌의 자료와 맞춰 본다.
- 서류 하나에서 기록이 여러 건 나올 수 있다. 넣을 기록이 없는 서류도 있다.

기록 하나는 `doc_id`(어느 서류를 보고 넣었나), `type`(종류), 그 종류의 칸으로 이루어진다. 원본은 `forms`다. 선택지 칸(`kind`가 `enum`)에는 보낼 값(`options`)과 회사 시스템에 적힌 이름(`labels`)이 같이 온다. 예: `"options": ["airport", "stage", …]`, `"labels": { "airport": "공항", "stage": "무대", … }`.

| `type` | 넣는 곳 | 칸 | 식별 칸(`key`) |
|---|---|---|---|
| `inbound` | ERP 입고 | `sku_id`, `qty`(장), `date`(YYYY-MM-DD) | `sku_id` |
| `leadtime` | ERP 납기 | `sku_id`, `leadtime_days`(일) | `sku_id` |
| `rate` | 계약 조건 | `item`(`forms`의 선택지: 검품 한 조의 하루 인건비, 리오더 회의 한 번의 비용), `value`(원) | `item` |
| `settlement` | 정산 | `channel_id`, `month`(YYYY-MM), `amount`(원. 정산서에 적힌 금액이다. 채널이 떼는 차감(플랫폼은 할인 분담·기타, 카드사·PG는 취소·환불 조정 등)을 뺀 금액이고, 수수료는 지급 때 따로 뺀다) | `channel_id`, `month` |
| `cs` | CS | `sku_id`, `issue`(`forms`의 선택지) | `sku_id` |
| `exposure` | 협찬 대장 | `sku_id`, `date`(YYYY-MM-DD), `kind`(`forms`의 선택지) | `sku_id` |

**넣기.** `POST /api/years/:id/records`. 쓰기 전에 그 시즌의 상태를 읽어 `round.index`와 `generation`을 본문의 `expected_round`·`expected_generation`으로 옮긴다(되돌릴 때마다 `generation`이 오르니 늘 state에서 읽는다). 쓰기마다 요청 id(`x-request-id`)를 새로 정하고, 응답을 받지 못해 같은 요청을 다시 보낼 때는 같은 id를 쓴다. 주소는 따옴표로 감싼다.

```bash
H="Authorization: Bearer $STRATA_CODE"
SEASON=s25
curl -H "$H" "$STRATA_URL/api/years/$SEASON/state"   # round.index와 generation을 본다
ROUND=1 GEN=0                                         # 2턴이면 round.index가 1
RID="rec-$(date +%s)"                                 # 영문·숫자·하이픈 8~64자. 다시 보낼 때는 같은 값
curl -X POST -H "$H" -H "Content-Type: application/json" -H "x-request-id: $RID" \
  -d "{\"records\": [
    {\"doc_id\": \"D012\", \"type\": \"inbound\", \"sku_id\": \"ST26FKN002\", \"qty\": 1200, \"date\": \"2025-12-12\"},
    {\"doc_id\": \"D031\", \"type\": \"settlement\", \"channel_id\": \"musinsa\", \"month\": \"2025-11\", \"amount\": 123456000},
    {\"doc_id\": \"D999\", \"type\": \"cs\", \"sku_id\": \"ST26FKN002\", \"issue\": \"size\"}
  ], \"expected_round\": $ROUND, \"expected_generation\": $GEN}" \
  "$STRATA_URL/api/years/$SEASON/records"
```

```json
{ "year": { "id": "s25", "label": "25FW", "practice": true, "start": "2025-12-05" }, "added": 1, "rejected": [
  { "index": 2, "error": "서류 D031은 1턴에 온 서류입니다. 그 턴이 닫혀 이 서류의 기록은 더 넣거나 고치거나 지울 수 없습니다(기록은 서류가 온 턴 안에서만)", "closed": true },
  { "index": 3, "error": "없는 서류 번호입니다: D999" }
] }
```

- 수량, 날 수, 금액은 따옴표 없는 정수로 보낸다. 서버는 기록에서 양식에 없는 칸을 버린다. 스타터는 더 엄격하다: `handle`이 돌려주는 객체의 맨 위에는 `records`, `levers`, `actions`, `handoffs`, `memory`만 쓸 수 있고, 기록의 칸이 빠지거나 형식이 틀리면 그 기록만 빼고 나머지를 넣는다.
- 형식이 틀린 기록이 섞여 있어도 받을 수 있는 기록은 들어간다. 형식이 틀린 기록은 `rejected`에 몇 번째(`index`, 1부터)가 왜 안 되는지와 함께 온다. 없는 종류, 빈 칸, 달력에 없는 날짜, 음수나 너무 큰 값, 없는 상품과 채널, 없는 서류 번호(아직 오지 않은 서류도)가 그렇다. 형식이 틀린 기록만 있어 하나도 받을 수 없으면 `400 INVALID_RECORD`다.
- 기록은 그 서류가 온 턴 안에서만 넣는다. 앞 턴에 온 서류의 기록은 받지 않고 `rejected`에 `"closed": true`를 붙여 알린다. 오류로 멈추지는 않는다. 닫힌 서류의 기록만 보냈으면 `added`가 0인 응답이 온다.
- 맞았는지는 돌려주지 않는다. 지난 시즌에서는 검증(`result`)으로 본다.
- 같은 자리(같은 서류, 같은 종류, 같은 식별 칸)에 다시 넣으면 앞의 것은 지워지고 마지막 것만 남는다.
- 「다음 턴으로」 넘어가면 앞 턴에 온 서류의 기록은 더 넣거나 고치거나 지울 수 없다. 그 턴 안에 넣은 기록이 그대로 남는다. 넣을 기록은 서류가 온 턴에 넣는다.

**지우기.** `POST /api/years/:id/records/remove`

```bash
curl -X POST -H "$H" -H "Content-Type: application/json" -H "x-request-id: rm-$(date +%s)" \
  -d "{\"records\": [{\"doc_id\": \"D012\", \"type\": \"inbound\", \"sku_id\": \"ST26FKN002\"}], \"expected_round\": $ROUND, \"expected_generation\": $GEN}" \
  "$STRATA_URL/api/years/$SEASON/records/remove"
```

```json
{ "year": { "id": "s25", "label": "25FW", "practice": true, "start": "2025-12-05" }, "removed": 1, "closed": 0 }
```

- 자리는 `doc_id`, `type`, 그 종류의 식별 칸이다. 한 번에 400건까지 댄다. `{ "all": true }`를 보내면 지금 턴에 온 서류에 넣은 기록을 모두 지운다. 넣어 둔 정책과 조치는 그대로 남는다.
- 앞 턴에 온 서류의 기록은 지우지 않는다. 대신 지우지 못한 자리의 수가 `closed`로 온다.

**넘기기.** 판단하기 어려운 서류는 담당자에게 넘긴다. `POST /api/years/:id/handoffs` `{ "items": [{ "doc_id": "D012", "owner": "<직원 key>", "records": [{ "type": "<기록 종류>", "<아는 칸>": <값> }], "note": "<글, 300자까지>" }] }`.

- `owner`는 그 서류의 기록을 회사 시스템에 넣는 직원의 key다. 직원 목록은 `GET /api/chat/people`(MCP `list_staff`, 스타터 `client.staff()`)의 `people[].key`이고, 직함·부서·소개가 같이 온다. 누가 어느 기록을 넣는지는 회사 사람에게 묻는다.
- `records`는 메모다. 그 서류에서 아는 칸만 적은 기록이다(`type`과 그 양식의 칸 일부, 서류마다 10개까지). 칸의 형식은 기록과 같다. 식별 칸(`sku_id` 같은)을 적으면 그 자리에만 쓰이고, 적지 않으면 그 서류의 같은 종류 자리 모두에 쓰인다. 식별 칸만 있고 값 칸(수량·날짜·금액 같은)이 하나도 없는 것은 메모가 아니다(넘기지 않은 것과 같다).
- 넘긴 서류는 그 턴이 닫힐 때 담당자가 처리한다. 맞는 담당이 그 턴에 받을 수 있는 만큼(담당자 한 사람이 한 턴에 20건까지, 넘긴 차례대로) 메모의 칸은 메모대로, 나머지 칸은 담당자가 읽은 대로(담당자가 비웠을 자리면 메모의 칸만) 넣는다. 그 기록은 이 팀의 기록으로 센다(맞으면 맞은 기록, 틀리면 틀린 기록).
- 넘기기 메모는 서류 처리 점수·검증·운영 로그에 반영되지만 ERP 납기·계약 조건으로 보이는 값과 운영 수칙이 읽는 값은 바꾸지 않으므로, 그 값을 갱신하려면 서류가 온 턴 안에 `records`로 직접 넣는다.
- 담당이 아니거나, 한도를 넘었거나, 메모가 없으면 담당자가 평소대로 넣는다. 넘기지 않은 것과 같다. 맞는 담당이었는지는 지금 알려 주지 않는다. 결과 공개 뒤 운영 로그의 서류 칸에서 본다.
- 같은 서류를 다시 넘기면 마지막 것만 남는다(한도는 넘긴 차례로 센다). `owner`를 `null`로 보내면 넘기기를 거둔다. 같은 서류에 직접 넣은 기록이 있으면 그 자리는 우리가 넣은 기록이 남는다.
- 기록과 같이 서류가 온 턴 안에서만 넘긴다. 앞 턴의 서류는 `rejected`에 `closed: true`로 온다.

**틀린 기록.** 칸이 하나라도 다르면 틀린 기록이다. 넣을 것이 없는 자리에 넣은 기록도 틀린 기록이다.

- 넣지 않은 자리는 턴이 닫힐 때 회사 담당자가 평소대로 손으로 넣는다. 담당자도 버릇대로 틀리는 곳이 있다. 담당자가 넣은 기록은 맞든 틀리든 이 팀의 기록으로 세지 않는다(비운 자리는 0이다). 서류 처리 점수의 계산은 평가표에 있다.
- 틀린 기록은 회사가 잡아낼 때까지 손해를 낸다. 입고 수량은 다음 주 재고 실사에서 잡힌다. 그때까지 없는 재고를 팔아 취소하는 주문과 있는 재고를 못 파는 몫이 손해이고, 그 상품이 한 주에 팔리는 양을 넘지 않는다.
- 정산 금액은 다음 달 대사에서 잡힌다. 틀린 금액을 한 달 당겨 쓰는 값이 손해다. 계약 조건은 다음 주 인력 계획이나 다음 회의 때 잡힌다.
- 납기, 고객 상담(CS), 협찬 대장 기록은 금액이 걸려 있지 않아 손해가 0으로 적힌다.
- 손해는 운영 로그에 적히는 설명이고 인계 후 영업이익에 넣지 않는다. 서류 처리 점수는 손해 금액과 상관없이 맞은 건수와 틀린 건수로 센다.

### 정책과 상품별 조치

- 그 시즌에 넣을 수 있는 정책은 `state`의 `levers`에, 상품별 조치는 `actions`에 있다. 승인을 받은 것만 나온다. 범위와 선택지는 `GET /api/definitions`에 있다. 승인이 없는 것을 보내면 `403 LEVER_LOCKED`다.
- 정책과 조치는 넣은 턴의 날부터 적용된다. 1턴에 넣은 것은 시즌 첫날부터다(「턴」). 정책에는 변경 사유를 받지 않는다. 상품별 조치에는 그 조치의 변경 사유(`reason`, 선택, 300자까지)를 남길 수 있다. 예선 점수에는 쓰지 않는다. 운영 로그의 닥친 일 줄에 남아, 결선에서 결과가 나오기 전에 남긴 근거로 결선 평가자가 읽는다.
- 상품별 조치는 운영 에이전트만 넣는다. 운영 수칙으로는 넣을 수 없다. 승인 받은 항목 안의 상품별 조치만 넣을 수 있다.
- 한 턴 안에서 같은 상품의 같은 조치를 다시 보내면 마지막 값만 쓰인다. 지금 리오더도 한 턴에는 마지막 수량 하나만 들어간다(이번 시즌과 다르다). 같은 턴을 다시 해도 쌓이지 않는다.
- 턴이 다르면 따로 적용된다. 1턴에 낸 지금 리오더와 2턴에 낸 지금 리오더는 둘 다 주문이 된다.
- 판매 시작일이 없는 상품(`scheduled`가 `false`)에 지금 리오더를 보내면 `409 NOT_SCHEDULED`다.

아래의 `H`, `SEASON`, `ROUND`, `GEN`은 「넣기」 예시와 같다. `ROUND`와 `GEN`은 `GET /api/years/:id/state`의 `round.index`와 `generation`이다. 시즌을 되돌렸으면 state를 다시 읽고 고친다. 요청 id는 쓰기마다 새로 정한다.

```bash
curl -X POST -H "$H" -H "Content-Type: application/json" -H "x-request-id: lev-$(date +%s)" \
  -d "{\"key\": \"preorder\", \"value\": \"bestsellers\", \"expected_round\": $ROUND, \"expected_generation\": $GEN}" \
  "$STRATA_URL/api/years/$SEASON/levers"

curl -X POST -H "$H" -H "Content-Type: application/json" -H "x-request-id: act-$(date +%s)" \
  -d "{\"items\": [
    {\"type\": \"preorder\", \"sku_id\": \"ST26FSW001\", \"value\": true},
    {\"type\": \"preorder\", \"sku_id\": \"ST26FKN002\", \"value\": true}
  ], \"expected_round\": $ROUND, \"expected_generation\": $GEN}" \
  "$STRATA_URL/api/years/$SEASON/actions"

# 「다음 턴으로」: expected_round와 expected_generation 둘 다 꼭 보낸다
curl -X POST -H "$H" -H "Content-Type: application/json" -H "x-request-id: adv-$(date +%s)" \
  -d "{\"expected_round\": $ROUND, \"expected_generation\": $GEN}" \
  "$STRATA_URL/api/years/$SEASON/advance"
```

`reset`은 그 시즌에 넣은 정책·조치와 기록을 모두 지우고 1턴으로 돌아간다(지난 시즌은 언제나, 인계 후 시즌은 1턴을 닫기 전에만). 되돌린 뒤에는 `generation`이 오르니 state를 다시 읽는다.

```bash
curl -X POST -H "$H" -H "x-request-id: rst-$(date +%s)" "$STRATA_URL/api/years/$SEASON/reset"
```

| 보낸 것 | 응답 |
|---|---|
| 정책 하나, 상품별 조치 하나 | `{ "year": {…}, "decision": { "id", "kind", "key", "value" } }`. 상품별 조치면 `sku_id`도 온다 |
| 정책에 `"value": null` | `{ "year": {…}, "cleared": { "key", "removed": <지운 건수> } }` |
| 상품별 조치 여러 건(`items`) | `{ "year": {…}, "added": <넣은 건수> }`. 정책을 놓은 줄(`"kind": "lever"`, `"value": null`)이 있으면 `"cleared": [{ "key", "removed" }]`도 온다. 승인 받지 않은 줄이 있으면 `"rejected": [{ "index", "error", "locked": true, "key" }]`도 온다 |
| `advance` | `{ "round": { "index", "day", "of", "next_day", "done" } }`. 넘어간 뒤의 턴이다 |
| `reset` | `{ "year": {…}, "removed": <지운 정책·조치 수>, "removed_records": <지운 기록 수>, "generation": <되돌린 뒤의 세대> }` |

- `items` 가운데 승인 받지 않은 정책·상품별 조치는 그 줄만 빼고 나머지를 넣는다. 뺀 줄은 `rejected`에 `"locked": true`로 오고, 그 건수는 「인계 후 운영」과 검증 결과에 「승인 없음」으로 남는다. 그 밖에 받을 수 없는 줄(없는 상품, 범위 밖 값, 그 턴에 판매 시작일이 없는 상품의 지금 리오더 등)도 그 줄만 빼고 나머지를 넣는다. 뺀 줄은 `rejected`에 몇 번째인지와 `code`·까닭으로 온다. 모든 줄을 받을 수 없으면 첫 줄의 오류로 거절한다. `items`에 정책을 섞어 보낼 수 있다(`{ "kind": "lever", "key", "value" }`). 정책의 `value`가 `null`이면 한 건으로 보낸 것과 같은 뜻이다.
- 정책에 `null`을 보내면 운영 에이전트가 넣은 값이 지워지고 운영 수칙이 고른 값으로 돌아간다. 운영 수칙에 없으면 회사 기본값으로 돌아간다. 회사 기본값을 다시 보내는 것은 지우는 것이 아니다. 운영 에이전트의 값이 운영 수칙을 이긴다. 닫힌 턴에 넣은 값은 지워지지 않는다.
- `reset`은 그 시즌에 넣은 정책·조치와 기록을 모두 지우고 1턴으로 되돌린다. 운영 수칙은 그대로 남는다. 인계 후 시즌은 1턴을 닫은 뒤에는 되지 않는다(`409 ROUND_CLOSED`). 기록만 지우려면 `records/remove`를 쓴다.

### 그 시즌의 상태

`GET /api/years/s25/state`

```json
{
  "year": { "id": "s25", "label": "25FW", "practice": true, "start": "2025-12-05" },
  "open": true,
  "round": { "index": 0, "day": 0, "of": 3, "next_day": 27, "done": false },
  "generation": 0,
  "terms": {
    "inspection_units_per_team_day": 0, "inspection_cost_per_team_day": 0, "meeting_cost": 0,
    "<공장 이원화 조건>": { "setup_cost": 0, "unit_cost_uplift": 0, "leadtime_factor": 0 },
    "ending_writedown_rate": 0
  },
  "did": { "<정책 key>": "<그때 쓴 값>" },
  "outcome": { "net_revenue": 0, "cogs": 0, "ad_spend": 0, "fixed_line_cost": 0, "writedown": 0, "ending_inventory_units": 0, "operating_profit": 0 },
  "factories": [{ "name": "<공장 이름>", "origin": "<KR · CN · VN>", "lead_days": { "min": 0, "max": 0 }, "sku_ids": ["…"], "reorder_units": 0, "reorder_in_units": 0, "reorder_first_in_day": 0, "ending_inventory_units": 0, "writedown": 0 }],
  "season_days": 0,
  "rule_picks": { "<정책 key>": "<운영 수칙이 고른 값>" },
  "signals": { "<숫자 key>": 0, "…": 0 },
  "signals_first": { "<숫자 key>": 0, "…": 0 },
  "left_policy": [{ "key": "…", "value": "…" }],
  "day_actions": [{ "type": "<상품별 조치 key>", "sku_id": "…", "value": 0, "reason": "<변경 사유>" }],
  "levers": { "…": "…" },
  "actions": ["<상품별 조치 key>", "…"],
  "decisions": 0
}
```

- `year.start`는 그 시즌 첫날(그 시즌의 달력)이다. 시즌 id는 이름표라 해가 없다(지난 시즌 `s19`~`s25`, 인계 후 시즌 `y1`~`y4`). id의 숫자로 해를 짐작하면 지난 시즌 검증은 지나도 인계 후 시즌에서 깨진다. 서류 날짜에 해가 빠졌으면(「12.24」) `year.start`의 해를 쓰고, 시즌은 해를 넘기므로 첫날보다 앞선 달·날이면 다음 해다.


- `open`은 그 시즌이 열려 있는지다(인계 후 시즌은 인계 후 시뮬레이션 동안만 `true`). 끝난 시즌은 `open`이 `true`여도 넣을 수 없다(`409 SEASON_DONE`). 끝났는지는 `round.done`으로 본다.
- `round`는 지금 턴이다(「턴」). `generation`은 그 시즌을 1턴으로 되돌린 횟수다(인계 후 시즌은 1턴을 닫기 전에만 되돌릴 수 있다).
- `did`, `outcome`, `rule_picks`는 지난 시즌에만 온다. `did`는 그 시즌에 회사가 회사 기본값과 다르게 둔 정책이다. 비어 있으면 평소대로 한 것이다. `outcome`은 그때의 손익(원)이고 `writedown`(시즌 끝 재고 평가손, 원)과 `ending_inventory_units`(시즌 끝 남은 재고, 장)를 싣는다. 그때 한 일이 득이었는지는 주지 않는다(그 일을 겪은 사람과 자료로 판단한다).
- `factories`와 `season_days`도 지난 시즌에만 온다. `factories`는 그 시즌을 공장마다 묶은 기록이다: 공장 이름과 나라, 그 공장 상품들의 공장 일수(`lead_days`), 맡은 상품, 시즌 중에 결정한 정기 리오더(`reorder_units`)와 그 가운데 시즌 마지막 날까지 창고에 들어온 장수(`reorder_in_units`)·처음 들어온 날(`reorder_first_in_day`, 시즌 첫날 0부터), 시즌 끝 남은 재고(장)와 재고 평가손(원). 공장마다 더하면 `outcome`의 두 칸과 같다. `season_days`는 그 시즌의 날 수다. 「지난 시즌」 화면의 「공장별」 표와 같은 값이다.
- `rule_picks`는 운영 수칙이 그 시즌에서 고른 값이다. 검증 횟수를 쓰지 않고 본다. 인계 후 4개 시즌에는 오지 않고, 그때의 `levers`에서 운영 수칙에 줄이 있는 정책은 `null`로 온다(운영 수칙이 고른 값은 보이지 않는다). 그 밖의 정책은 운영 에이전트가 넣은 값이나 회사 기본값 가운데 지금 쓰이는 값이다. 점수는 운영 수칙이 고른 값까지 넣어서 매긴다.
- API의 값은 서버 숫자 그대로다. 비율은 0~1 소수, 금액은 원이다. 화면의 6%는 `0.06`이다.
- `terms`는 회사 시스템에 있는 조건이고, `signals`는 그 턴의 날 회사 전체의 숫자다. 둘은 같은 숫자를 같은 이름으로 싣는다. 결과(검품 대기, 재고, 품절, 늘린 검품 조 하나의 하루 처리 수량)는 그 턴의 날 전날까지 실제로 난 값이고(처리 수량은 계약 조건이 아니라 결과라 `terms`에 같이 싣는다), 계약 조건(검품 한 조의 하루 인건비, 리오더 회의 한 번의 비용)은 장부 값 + 우리가 넣은 기록이다(「인계 후 시즌에 달라지는 것」). 지난 시즌도 인계 후 4개 시즌도 같다.
- `signals_first`는 그 시즌 첫날의 숫자다. 결과는 첫날의 실제 값, 계약 조건은 장부 값 + 우리가 넣은 기록이다. 운영 수칙의 조건이 이 숫자를 읽는다. 턴이 넘어가도 첫날 숫자 그대로다.

| `signals` | 뜻 | 단위 |
|---|---|---|
| `stuck_units` | 검품을 기다리는 수량. 상품별 `in_inspection`의 합계(결과) | 장 |
| `cover_days` | 지금 재고로 버티는 날. 재고 합계 ÷ 최근 7일 하루 평균 판매 | 일 |
| `stockout_share` | 최근 7일에 품절인 날이 하루라도 있던 상품의 비율 | 0~1 |
| `inspection_units_per_team_day` | 늘린 검품 조 하나가 하루에 처리하는 수량(결과). 정책 도움말의 「늘린 1조 = 하루 몇 장」이 그 시즌에 실제로 얼마였는지이고, 조를 몇 개 붙였든 조 하나의 값이다. `terms`의 같은 이름 | 장 |
| `inspection_cost_per_team_day` | 검품 한 조의 하루 비용(계약 조건). `terms`의 같은 이름 | 원 |
| `meeting_cost` | 리오더 회의 한 번의 비용(계약 조건). `terms`의 같은 이름 | 원 |
| `dual_setup_cost`, `dual_unit_cost_uplift` | 공장 이원화의 셋업 비용과 단가가 오르는 비율. `terms`의 공장 이원화 조건 안에 있다 | 원, 0~1 |
| `ending_writedown_rate` | 시즌 끝에 남은 재고 가운데 평가손으로 빠지는 비율(결산 때 회사 공통). 셀럽 대응으로 더 잡은 물량은 이 비율이 아니라 재무 「셀럽 대응 물량 재고 평가 메모」의 이월 감액률로 잡는다. `terms`의 같은 이름 | 0~1 |

`terms`의 공장 이원화 조건은 한 단계 안쪽 객체에 있고, 그 객체의 이름은 공장 이원화 정책의 key와 같다(`GET /api/definitions`).

`signals`와 `terms`의 같은 이름은 늘 같은 값이고, `stuck_units`는 어느 턴에서나 그 턴 `skus`의 `in_inspection`을 더한 값이다.

### 운영 수칙

`GET /api/years/rules`

```json
{
  "book": {
    "<정책 key>": [
      { "when": [{ "signal": "<숫자 key>", "op": "gt", "value": 0 }], "then": "<값>" },
      { "when": [], "then": "<값>" }
    ]
  },
  "updated_at": null,
  "frozen": false,
  "signals": [{ "key": "…", "label": "…", "unit": "…" }],
  "levers": [{ "key": "…", "open": true }],
  "limits": { "rules_per_lever": 4, "conds_per_rule": 2 }
}
```

- 운영 수칙은 조건과 그때 쓸 정책 값을 줄마다 적은 표다. 코드를 쓰지 않고 남기려면 「운영 수칙」 화면을 쓴다. API로도 읽고 쓴다.
- 운영 수칙은 서류를 읽지 못하고 상품별 조치를 넣지 못한다. 운영 수칙만 남기면 받을 수 있는 점수의 상한은 평가표 「인계 후 운영 15점」에 있다.
- `book`은 정책마다 줄의 목록이다. 줄 하나는 조건(`when`)과 값(`then`)이다. 조건은 `signal`, `op`(`"gt"`는 크면, `"lt"`는 작으면), `value`다. `value`는 `signals`와 같은 단위다: 돈은 원(130만 원이면 `1300000`), 비율은 0~1(10%면 `0.1`). 「운영 수칙」 화면도 돈은 원으로 받는다. 한 줄의 조건이 모두 맞아야 그 줄이 맞는다. `when`이 빈 줄은 늘 맞는다.
- 운영 수칙은 시즌마다 한 번 정하고, 정한 값을 시즌 첫날부터 쓴다. 턴마다 다시 정하지 않는다. 판정하는 숫자는 `state`의 `signals_first`다(1턴의 `signals`와 같다). 결과는 시즌 첫날의 실제 값이고, 계약 조건은 장부 값 + 우리가 넣은 기록이다. 계약 조건을 기록하지 않으면 장부 값으로 판단한다.
- 계약 조건 서류는 1턴에 온다. 판정에는 1턴을 닫을 때 굳은 계약 조건 기록을 쓴다. 운영 에이전트가 1턴을 닫지 못한 채 인계 후 시뮬레이션이 닫히면 그때 남아 있는 기록을 쓴다.
- 정책마다 위에서부터 처음 맞는 줄 하나의 `then`을 쓴다. 조건이 빈 줄(`when: []`)은 늘 맞으므로 기본값으로 둘 때는 맨 아래에 둔다. 맞는 줄이 없으면 회사 기본값이다(운영 수칙이 고치는 정책은 16:15에 남긴 값을 물려받지 않는다).
- `signals`는 회사 전체를 합친 숫자다. 운영 수칙이 정하는 것도 회사 전체에 거는 정책뿐이다. 인계 뒤에는 고칠 수 없는 정책은 `levers`에 나오지 않는다.
- `levers`의 `open`이 `false`인 정책의 줄은 저장할 수 없다(`403 LEVER_LOCKED`). 담당자의 승인을 받은 뒤에 저장한다.
- 같은 정책을 운영 에이전트가 넣으면 운영 에이전트의 값이 쓰인다.
- 운영 수칙은 16:15 마지막 확정과 함께 굳는다. 한 번 굳으면 다시 열리지 않는다(`frozen`이 `true`, 저장하면 `423 RULES_FROZEN`). 형식이 맞지 않으면 `400 INVALID_RULES`다.
- 조건을 정할 때는 이번 시즌의 숫자(`GET /api/years`의 `now`)와 지난 시즌의 숫자(시즌마다 `state`의 `signals_first`)를 나란히 놓고 본다.

### 검증

`GET /api/years/s25/result`

```json
{ "year": { "id": "s25", "label": "25FW", "practice": true, "start": "2025-12-05" },
  "filing": [{ "type": "inbound", "system": "ERP 입고", "right_pct": 80, "wrong_pct": 20, "net_pct": 60 }, { "type": "leadtime", "system": "ERP 납기", "right_pct": 40, "wrong_pct": 0, "net_pct": 40 }],
  "staff": [{ "type": "inbound", "system": "ERP 입고", "right_pct": 80, "wrong_pct": 0, "net_pct": 80 }, { "type": "leadtime", "system": "ERP 납기", "right_pct": 90, "wrong_pct": 10, "net_pct": 80 }],
  "filing_bundles": [{ "bundle": "usual", "label": "평소 서류", "right_pct": 90, "wrong_pct": 0, "net_pct": 90 }, { "bundle": "unusual", "label": "평소와 다른 서류", "right_pct": 50, "wrong_pct": 20, "net_pct": 30 }],
  "staff_bundles": [{ "bundle": "usual", "label": "평소 서류", "right_pct": 80, "wrong_pct": 0, "net_pct": 80 }, { "bundle": "unusual", "label": "평소와 다른 서류", "right_pct": 60, "wrong_pct": 10, "net_pct": 50 }],
  "rule_picks": { "<정책 key>": "<운영 수칙이 고른 값>" },
  "tool": { "levers": { "<정책 key>": "<운영 에이전트가 넣은 값>" }, "actions": [{ "key": "<상품별 조치 key>", "skus": 3, "won": 41000000, "touched": 3 }] },
  "effect": { "left": "same", "rules": "loss", "actions": "gain" },
  "won": { "rules": -63000000, "actions": 41000000 },
  "outcome": { "ending_inventory_units": 41200, "stockout_sku_days": 310, "stuck_max": 9800 },
  "actual": { "ending_inventory_units": 52700, "stockout_sku_days": 280, "stuck_max": 26900 },
  "runs_left": 19, "run_id": 42, "replay": false }
```

`GET /api/years/s25/result?lines=1`이면 운영 수칙의 줄마다 방향과 금액이 더 온다.

```json
{ "rule_effects": [
    { "line": 1, "lever": "<정책 key>", "fired": true, "value": "<이 줄이 고른 값>", "effect": "gain", "won": 27000000, "alone": { "effect": "loss", "won": -64000000 } },
    { "line": 1, "lever": "<정책 key>", "fired": false, "value": null, "effect": null, "won": null },
    { "line": 2, "lever": "<정책 key>", "fired": true, "value": "<이 줄이 고른 값>", "effect": "loss", "won": -9000000 }],
  "rule_effects_left": 0 }
```

- `run_id`는 이 결과가 어느 검증인지(화면의 검증 목록과 같은 번호), `replay`는 앞서 같은 입력으로 검증한 결과를 다시 준 것인지다. 넣은 것을 바꿨다가 앞서 검증한 입력으로 되돌리면 새 검증이 생기지 않고 그때의 `run_id`와 `replay: true`가 온다.
- 검증은 운영 에이전트가 그 시즌에 지금까지 넣은 기록을 그때 서류와 대조한 결과다. 팀마다, 시즌마다 20번이다. 다 쓰면 `429 NO_RUNS_LEFT`다.
- 세 턴을 다 진행하기 전에도 부를 수 있고, 그때까지 넣은 것으로 낸다. 처음 보는 입력마다 횟수를 쓰므로 세 턴을 다 진행한 뒤에 한 번 부르는 편이 낫다.
- `filing`은 기록 종류마다 넣어야 할 기록의 수에 견준 비율 셋이다. `right_pct`와 `net_pct`는 10% 단위로 0 쪽으로 자르고, `wrong_pct`는 `right_pct − net_pct`로 적는다. 그래서 세 값이 늘 맞아떨어지고, `wrong_pct`는 실제 비율과 10% 안에서 다를 수 있다.
  - `right_pct`(맞은 비율): 맞게 넣은 기록.
  - `wrong_pct`: 틀리게 넣은 기록(넣어야 할 자리가 아닌 기록도 센다. 100에서 멈춘다). `agent_wrong_pct`는 에이전트가 넣어 틀린 것(넘긴 서류의 메모로 들어간 것 포함)이다. 에이전트가 비운 자리에 담당자가 넣은 기록은 세지 않으므로 `staff_wrong_pct`는 0이다.
  - `net_pct`(틀림을 뺀 비율): 맞은 수에서 틀린 수를 빼고 넣어야 할 수로 나눈 것. 0% 아래도 그대로 −100%까지 온다(10% 단위, 0 쪽으로 자름. 묶음의 값과 같은 셈). 화면 「검증」의 「틀림을 뺀 비율」이 이 값이다.
  - 맞음 80%에 틀림 20%면 틀림을 뺀 비율은 60%다. 후보를 넓게 넣으면 `right_pct`는 오르고 `net_pct`는 내려갈 수 있다.
- `filing_bundles`는 같은 비율 셋을 서류 처리 점수의 두 묶음(`usual` 평소 서류, `unusual` 평소와 다른 서류)으로 낸 것이다. 묶음의 `net_pct`는 0% 아래도 그대로 −100%까지 온다(10% 단위). 서류 처리 점수의 시즌 값과 같은 셈이라 검증에서는 이 값으로 나아졌는지 본다. 네 시즌을 평균해 배점을 곱하는 법은 평가표에 있다. `staff_bundles`는 그때 사람이 넣은 기록의 같은 값이다.
- 그 시즌에 넣을 기록이 없는 종류는 오지 않는다. `staff`는 그때 사람이 넣은 기록의 같은 세 비율이다. 어느 종류가 사람보다 약한지 `net_pct`로 본다. 건수와 기록 한 건씩의 맞고 틀림은 돌려주지 않는다.
- `rule_picks`는 운영 수칙이 그 시즌에서 고른 값이고, `tool`은 운영 에이전트가 그 시즌에 넣은 정책과 조치다. 정책은 마지막 값, 상품별 조치는 종류마다 상품 수(`skus`)와 금액(`won`)이 온다. `won`은 그 종류의 조치만 뺐을 때와 견준 영업이익 차이(원)다. 종류가 하나면 `won.actions`와 같다. 종류가 많으면 상품 수가 많은 4종류까지 내고 나머지는 `null`이다. 종류마다 뺀 것을 견준 값이라 더해도 `won.actions`가 되지 않는다. `touched`는 그 종류를 건 상품 가운데, 그 종류만 뺐을 때와 견줘 주문·입고·재고·판매 중 하나라도 바뀐 상품 수다. 0이면 그 조치는 이 시즌에 아무것도 바꾸지 않았다(조치는 넣은 턴의 날부터 적용되고, 그 전에 나간 주문은 바뀌지 않는다). `touched`가 0인 종류에 그 까닭을 확인했으면 `idle`이 온다: `size_curve`(사이즈 재배분은 상품당 한 번인데, 남긴 정책 「사이즈 커브 산정 기간」이 「정상가 판매일」이라 시즌 첫날 이미 재배분했다), `rebalanced`(조치를 넣기 전에 이미 재배분되어 있었다), `no_reorder`(정기 리오더 수량은 정기 회의가 낸 리오더에 곱하는데, 조치를 넣은 날부터 시즌 끝까지 그 상품들에 정기 리오더가 나가지 않았다). `won`이 `null`인 종류는 `touched`도 `null`이다. `alone`은 거꾸로 그 종류의 조치만 걸었을 때(남긴 정책만으로 산 그 시즌에 그 종류만 더한 것)와 견준 방향과 금액이고, 넣은 상품이 많은 2종류까지 온다.
- `effect`는 결과 공개 뒤 인계 후 운영에 나오는 세 줄의 방향이다. `left`는 남긴 정책(인계 뒤 고칠 수 없는 정책)으로, `rules`는 운영 수칙과 에이전트의 정책으로, `actions`는 에이전트의 상품별 조치로 그 시즌 영업이익이 어느 쪽으로 움직였는지다. 견주는 바탕은 차례로 그대로 둔 회사, 남긴 정책만으로 산 그 시즌, 정책까지만 넣은 그 시즌이다. 방향은 `gain`(이익), `same`(비슷), `loss`(손해)이고, 차이가 그 시즌 순매출의 작은 비율 안이면 비슷이다. `won`은 그 가운데 `rules`와 `actions` 두 줄의 영업이익 차이(원)다. 남긴 정책으로의 금액은 오지 않는다: 그 금액이 있으면 세 줄을 더해 그 시즌의 그대로 둔 회사와 견준 차이가 나오는데, 지난 시즌은 그 차이를 주지 않는다. 남긴 정책 값끼리의 크기는 이번 시즌의 확정 결과에서 견준다.
- 기록 없는 시즌(`source: "memory"`)은 저장한 운영 수칙으로 바로 검증한다. `state`·서류·기록 쓰기·다음 턴·되돌리기는 열리지 않는다. 응답과 지난 검증 목록에는 `actual`, `filing`, `staff`, `filing_bundles`, `staff_bundles`가 없다.
- `outcome`은 이번 검증으로 돌린 그 시즌의 결과, `actual`은 그때 회사가 실제로 한 운영(`state`의 `did`, `did_actions`)의 결과다. 이번 검증은 인계 후 시즌처럼 운영 정책을 회사 기본값에서 시작하므로, 아무것도 넣지 않아도 두 결과는 다를 수 있다. 칸은 같다: 시즌 끝 남은 재고(`ending_inventory_units`, 장), 품절이었던 상품·날 수(`stockout_sku_days`, 상품 하나가 하루 품절이면 1), 검품 대기가 가장 많았던 날의 장수(`stuck_max`).
- `reorder_arrivals`는 이번 검증에서 시즌 중에 낸 리오더(정기 회의의 리오더 `reorder` · 상품별 조치 「지금 리오더」 `reorder_now`)가 언제 들어왔는지다. 시즌 끝 재고가 남은 상품만, 마지막으로 들어온 날이 늦은 차례로 12개까지 온다: 상품, 맡은 공장(`factory`), 공장 일수(`lead_days`), 리오더마다 수량(`qty`, 장)과 들어온 날(`in_day`, 시즌 첫날 0부터), 시즌 안에 들어오지 못한 수량(`after_end_units`), 그 상품의 시즌 끝 남은 재고(`ending_units`, 장). `in_day`가 `season_days` 이상이면 시즌 안에 들어오지 못했다. 시즌 막바지에야 들어오거나 시즌 안에 못 들어온 리오더는 많이 팔리지 못하고 시즌 끝 재고로 남는다. 수량과 날만이고 금액은 오지 않는다.
- `lines=1`이면 운영 수칙의 줄마다 `rule_effects`가 온다. `effect`는 그 줄만 뺐을 때와 견준 방향이고 `won`은 그 금액(원)이다. `alone`은 거꾸로 그 줄 하나만 걸었을 때(남긴 정책만으로 산 그 시즌에 그 값 하나만 더한 것)와 견준 방향과 금액이다. 다른 줄과 함께 두면 이익인 값이 혼자서는 손해일 수 있어서 둘을 같이 준다. 조건이 맞지 않아 쉰 줄은 `fired: false`, `effect: null`이다. 조건은 맞았지만 위의 줄이 먼저 값을 정했거나 승인받지 않은 정책이면 `value: null`, `effect: "same"`이다. 검증 횟수를 쓰지 않고 그 검증에 더해 남는다(지난 검증 목록에도 온다). 한 번에 다 내지 못하면 `rule_effects_left`가 0보다 크다. `lines=1`로 다시 부르면 남은 줄을 이어서 낸다.
- 같은 `lines=1`에 `case_effects`도 온다. 그 시즌에 협찬 공문이나 판매 급증 알림이 온 상품 가운데 상품별 조치를 건 상품마다 「이 상품에 건 조치를 다 뺐다면」과 견준 방향과 금액이다. 종류마다의 금액(`tool.actions[].won`)은 같은 종류의 조치를 모두 더한 값이라, 버는 건과 잃는 건이 한 숫자로 섞인다. 건마다 나란히 보고 무엇이 둘을 가르는지 찾는다. 다 내지 못하면 `case_effects_left`가 0보다 크고, 다시 부르면 잇는다.
- `locked`는 이 시즌에 승인 받지 않은 정책·상품별 조치를 넣어 서버가 받지 않은 건수다(`[{ "key", "n" }]`, 1턴으로 되돌리면 0부터 다시 센다). 받지 않은 것은 이 검증에 들지 않았다. 인계 후 시즌에도 같은 규칙이고, 그 건수는 `GET /api/years/live`의 `locked`에 온다.
- `put`은 이 검증에 든 우리 쪽 입력의 건수다(`{ "records", "actions" }`: 넣은 서류 기록 수, 같은 자리는 마지막 것 하나 · 건 상품별 조치 수). 맞고 틀림은 아니다.
- 금액은 지난 시즌 검증에만, 무엇을 넣고 뺐을 때의 차이로만 온다. 영업이익 자체는 오지 않는다. 인계 후 4개 시즌의 견준 금액은 결과 공개 뒤 인계 후 운영의 같은 세 줄로 나온다(시뮬레이션 동안에는 `GET /api/years/live`가 우리 회사의 순매출·영업이익만 보인다). 기준의 값은 돌려주지 않는다. 그 시즌에 회사가 무엇을 했는지는 `state`의 `did`, `outcome`으로 본다.
- 이 칸들이 생기기 전에 한 검증(지난 검증 목록)에는 `won`이 없다. 다시 검증하면 나온다.
- 지난 시즌에 좋았던 값이 인계 후 4개 시즌에서도 좋다는 보장은 없다.

### 인계 후 시뮬레이션

- 16:15 뒤에 운영진이 전체 공지와 함께 인계 후 4개 시즌을 연다. 10분쯤이다. 열렸는지(`open`)와 닫히는 시각(`until`)은 `GET /api/years`의 `window`에 있다. `until`은 서버 시각이다. 같은 응답의 `server_now`와 이 컴퓨터 시계의 차를 빼서 남은 시간을 센다. 스타터는 이 차를 재서 닫히는 때를 맞춘다. `server_now`가 없거나 날짜로 읽을 수 없으면 이 컴퓨터 시계로 센다.
- 그동안 운영 에이전트가 시즌마다 세 턴 동안 서류를 읽고 기록, 정책, 상품별 조치를 넣는다. 운영 에이전트는 미리 켜 둔다.
- 이 동안 팀은 아무것도 바꾸지 않는다. 운영 에이전트에 말을 걸어 바꾸게 하는 것도, 코드를 고치는 것도 바꾸는 것이다.
- 한 팀은 한 번에 운영 에이전트 하나만 돌린다. 스타터는 노트북마다 실행 id를 정해(memory 파일 곁의 `.run` 파일에 적어 둔다) 시즌을 부르는 호출마다 `x-agent-run` 머리에 싣는다. 실행 id는 영문·숫자·`-`·`_` 8~64자다(UUID면 된다). 직접 만든 프로그램은 실행할 때마다 바꾸지 말고 노트북마다 하나를 정해 다시 켜도 같은 값을 싣는다. 인계 후 시즌은 팀에 하나다: 같은 팀의 다른 노트북에서 다른 실행 id로 인계 후 시즌을 부르면 409 `AGENT_ELSEWHERE`가 오고, 스타터는 「다른 노트북」으로 멈춘다. 지난 시즌 검증은 시즌마다 하나다: 팀원이 다른 노트북에서 서로 다른 지난 시즌을 같이 검증할 수 있고, 같은 지난 시즌을 부르면 뒤에 부른 쪽이 `AGENT_ELSEWHERE`를 받아 스타터가 그 시즌만 건너뛴다. 먼저 돌던 노트북이 90초 동안 부르지 않으면 다른 노트북이 넘겨받는다. 화면에서 한 일과 머리 없이 직접 부른 호출은 막지 않는다.
- 요청 머리 `x-agent-hash`에 운영 에이전트 소스의 sha256(64자 16진수)을 실어 보낼 수 있다. 스타터는 모든 호출에 싣는다. 서버는 받아 적기만 한다. 인계 후 시뮬레이션 동안 코드가 그대로였는지 운영진이 이 값으로 본다. 스타터는 도는 중에 소스 파일이 바뀌면 바뀐 코드를 옛 해시로 돌리지 않고 멈춘다.
- 닫히면 서버가 시즌마다 영업이익과 서류 처리를 계산한다. 턴을 다 돌지 못한 시즌은 그때까지 넣은 것으로 계산한다. 점수와 견준 결과는 운영진이 공개할 때까지 화면에도 API에도 나오지 않는다. 그동안 보이는 돈은 `GET /api/years/live`의 우리 회사 숫자뿐이다.

## 11. 운영 에이전트 만들기

`starter/agent.mjs`가 출발점이다. 시즌마다 세 턴을 마친다. 턴마다 상태·상품·서류를 읽고, `handle`을 부르고, 나온 기록과 정책·조치를 그 턴으로 넣고, 「다음 턴으로」를 부른다. 팀이 고칠 곳은 `handle` 하나다.

1. 연동 키를 받고(1장) API 주소와 팀 코드를 `.env`에 적는다(1장 3). 팀 코드는 `.env`로만 넣는다. 명령줄에 붙여 실행하면 같은 컴퓨터의 프로세스 목록에 그대로 보인다.

2. 고치지 않고 한 번 실행한다.

   ```bash
   node agent.mjs past
   ```

   돌리기 전에 팀원과 맞춘다: `past`는 그 지난 시즌에 앞서 넣은 기록·정책·상품별 조치를 지우고 1턴으로 돌아가 세 턴을 마친다. 시즌을 적지 않으면 읽을 수 있는 지난 시즌을 모두 그렇게 하니, 처음에는 `node agent.mjs past s25`처럼 하나만 돌린다. 턴마다 받은 서류 수와 새 서류 수를 찍고, 끝에 검증 결과를 찍는다. 고치지 않은 `handle`은 아무것도 넣지 않는다. 검증은 처음 보는 입력에만 횟수를 쓴다(시즌마다 20번). 고치지 않고 처음 실행하면 시즌마다 1번씩 쓰고, 같은 입력으로 다시 실행하면 저장된 결과가 온다. 시즌 하나만 진행하려면 `node agent.mjs past s25`처럼 id를 적는다. 시작할 때 시즌마다 남은 검증 수를 찍고, 검증을 다 쓴 시즌은 아무것도 바꾸지 않고 건너뛴다(「검증 다 씀」). `past`는 실행할 때마다 그 시즌에 앞서 넣은 것을 지우고 처음부터 다시 넣는다.

3. `handle`에 팀의 판단을 쓴다. 턴 하나에 받는 것은 아홉 가지다.

   | 칸 | 내용 |
   |---|---|
   | `round` | 지금 턴(`index`, `day`, `of`, `next_day`) |
   | `state` | 그 시즌의 상태. 조건, 넣을 수 있는 정책과 상품별 조치, 16:15에 남긴 정책 |
   | `skus` | 그 시즌의 상품별 상태. 그 턴의 날(1턴은 시즌 첫날)에 본 상태 |
   | `base` | 이번 시즌 첫날의 상품별 상태. 견줄 때 쓴다 |
   | `tables` | 그 시즌의 표. 파일 위쪽 `TABLES`에 이름을 적은 표만 온다 |
   | `inbox` | 지금 턴까지 온 서류 전부(`docs`)와 기록 양식(`forms`) |
   | `fresh` | `inbox.docs` 가운데 이 턴에 새로 온 서류 |
   | `memory` | 앞 턴의 `handle`이 넘긴 것. 1턴에는 `null` |
   | `defs` | `GET /api/definitions`와 같은 것. 정책과 상품별 조치의 이름·범위·선택지 |

   돌려주는 것은 `{ records, levers, actions, handoffs, memory }`다. `records`는 기록, `levers`는 정책, `actions`는 상품별 조치(`[{ type, sku_id, value, reason }]`, `reason`은 선택), `handoffs`는 담당자에게 넘길 서류(선택, 10장 「넘기기」), `memory`는 다음 턴의 `handle`에 넘길 것이다.

4. 다시 실행해 결과를 본다. `handle`은 `records`, `levers`, `actions` 셋을 늘 다 돌려준다(넣을 것이 없으면 `[]`, `{}`). 운영 에이전트는 `handle`의 답이 공개된 양식(서류함의 `forms`, `GET /api/definitions`의 조치 이름·형식·범위, 그 시즌 상품 표의 품번, 서류 번호)에 맞을 때만 넣는다. 값이 맞는지는 보지 않는다. `handle`이 실패하거나, 양식에 맞지 않는 것(`return`을 빠뜨린 `undefined`, 셋 가운데 빠진 것, 범위 밖의 조치 값, 모르는 칸)을 돌려주거나, 시간 한도를 넘기면 그 턴은 「판단 실패」다. 아무것도 넣지 않고 다음 턴으로 넘어간다. 「모르는 칸」은 돌려주는 객체 맨 위의 칸을 말한다(기록 안의 모르는 칸은 서버가 버린다). 칸이 빠지거나 형식이 틀린 기록은 그 기록만 빼고 나머지를 넣는다.
5. 낮 동안 승인을 받는다(9장). 운영 에이전트는 승인을 받은 정책과 상품별 조치만 넣을 수 있다. 기록은 승인과 상관없이 넣는다.
6. 16:15 전에 켜 둔다.

   ```bash
   node agent.mjs go
   ```

   인계 후 4개 시즌이 열렸는지 5초마다 확인하고, 열리면 시즌마다 세 턴을 마치고 끝난다. 팀 코드가 틀렸거나 연동 키가 없으면(401·403), 시뮬레이션이 이미 끝났으면 기다리지 않고 멈춘다.

   운영 에이전트는 노트북이 아닌 곳(서버, Replit, 클라우드 함수 등)에서 실행해도 된다. 노트북에서 실행하면 16:15 뒤에도 덮지 말고 절전을 끈다. 노트북이 고장 나도 다른 곳에서 다시 켤 수 있게 코드를 원격 저장소에도 올려 둔다(팀 코드는 올리지 않는다). Node 18 이상이 필요하다.

**턴 사이**

- 1턴에 서류가 가장 많다. 2턴과 3턴에는 새 서류 몇 건(`fresh`)과 그날까지의 실제 판매·재고(`skus`, `tables`)를 본다. 인계 후 시즌에는 앞 턴에 넣은 정책과 조치가 회사에 한 일이 여기 보인다. 지난 시즌은 그때 회사가 한 운영으로 흘러간 숫자다.
- 앞 턴에 본 것은 `memory`로 넘긴다. JSON으로 적을 수 있는 값이면 된다. 돌려줄 때 `memory`를 빼면 받은 것이 그대로 다음 턴으로 간다. 출발점 코드는 읽은 서류의 id를 넘긴다. 앞 턴이 「판단 실패」로 넘어왔으면 그 턴에 온 서류는 `fresh`에 없고, 그 서류의 기록은 더 넣을 수 없다(닫힌 턴의 서류).
- 정책과 조치는 넣은 턴의 날부터 적용되고, 「다음 턴으로」 넘어간 뒤에는 고칠 수 없다(10장 「턴」). 기록은 서류가 온 턴 안에서만 넣는다(10장 「서류와 기록」).

**시간**

- `handle` 하나의 한도는 120초다(`STRATA_HANDLE_MS`로 바꾼다). `go`에서는 시뮬레이션이 닫히는 때까지 남은 시간을 남은 턴 수로 나눈 몫에서 넣을 시간 8초를 뺀 것을 넘지 않는다. 턴 하나는 회사 시계로 10분의 열두 몫쯤이고, `handle`은 그보다 몇 초 짧게 끊긴다. 앞 턴을 일찍 끝내도 다음 턴은 회사 시계가 그 턴에 닿아야 열린다. 그 전에 「다음 턴으로」를 부르면 `429 TURN_NOT_YET`과 기다릴 초가 온다.
- 한도를 넘기면 그 턴은 「판단 실패」이고 다음 턴으로 넘어간다. 멈춰 서 있으면 뒤 턴까지 잃기 때문이다.
- `node agent.mjs`로 실행하면 `handle`은 별도 스레드(Worker)에서 실행되고, 한도를 넘기면 그 스레드를 끝낸다(끝나지 않는 계산도 멈춘다). 그래서 파일의 다른 변수에 미리 넣어 둔 값은 `handle`에서 보이지 않는다. 필요한 것은 `handle` 안에서 읽거나 `memory`로 넘긴다.
- `handle`은 받은 것만 보는 함수다. 서류를 파일로 받아 두면 서버를 부르지 않고도 시험할 수 있다. 모델을 부르려면 비동기 함수로 바꾼다. 둘째 인자의 `signal`은 `run`을 다른 프로그램에서 불러 `handle`을 같은 스레드에서 부를 때 시간 한도에 끊기니 모델 호출에 넘겨 둔다. `node agent.mjs`에서는 한도를 넘기면 스레드째 끝낸다.
- 읽기, 다시 보내기, 쓰기도 시뮬레이션이 닫히는 때까지만 한다. 그때가 지나면 보내지 않고 「시간 끝」으로 멈춘다.

**다시 켜기**

- 16:15에 인계한 뒤에는 코드를 고치지 않는다. 인계 후 시뮬레이션 중 운영 에이전트가 멈추면 같은 코드로 다시 켠다(`node agent.mjs go`). 시즌마다 서버에 지금 턴을 물어 거기서부터 잇는다. 끝난 시즌과 닫힌 턴은 다시 하지 않는다. `node agent.mjs go --keep`은 끝나지 않은 채 죽으면(종료 코드 1, 오류로 꺼짐) 잠깐 쉬고 스스로 다시 켠다. 다 끝났거나(0), 기다려도 풀리지 않는 거절이거나 이미 끝난 시뮬레이션(2), 도는 중에 소스가 바뀌었으면(3) 다시 켜지 않는다. `--keep` 자신이 꺼지면(AI 코딩 프로그램이 배경 작업을 정리할 때, 창을 닫을 때) 다시 켤 것이 없으니 따로 연 터미널 창에서 켜고 그 창을 닫지 않는다. 신호로 꺼질 때는 어느 신호였는지 한 줄을 남긴다.
- 넣는 도중에 멈춘 턴은 `handle`을 다시 불러 다시 넣는다. 같은 자리의 기록은 마지막 것이 남고, 같은 상품의 같은 조치는 마지막 값이 남는다. 다시 받은 서류는 처음 받은 것과 같다.
- 인계 후 시즌은 1턴으로 되돌리지 않는다. 스타터는 인계 후 시즌에서 `reset`을 부르지 않는다.
- `handle`이 넘긴 `memory`는 `agent.mjs`와 같은 폴더의 `.strata-state.json`에 시즌과 턴마다 적어 둔다(시작할 때 실제 경로를 찍는다). 다시 켜면 이 파일에서 읽어 잇는다. 접속 주소·팀·판(`GET /api/state`의 `game.run`)마다 따로 적는다. 다른 노트북에서 다시 켜면 이 파일이 없어 `memory`가 `null`로 온다. 저장소에 올리지 않는다.
- 쓰기나 「다음 턴으로」에 `409 ROUND_MISMATCH`나 `409 GENERATION_MISMATCH`가 오면 넣던 것을 멈추고 서버의 지금 턴을 다시 읽어 잇는다.

**그 밖에**

- 서버가 형식이나 승인 때문에 받지 않은 쓰기(`4xx`)는 거절로 세고 다음으로 넘어간다. 실패한 것과 오류 코드를 찍는다.
- 서버가 몰리거나(`429`, `5xx`) 응답이 오지 않아 들어갔는지 알 수 없는 쓰기는 같은 요청 id로 다시 보낸다. `go`는 그 시즌의 몫(남은 시간을 남은 시즌 수로 나눈 것)까지, `past`는 1분 동안이다. 읽기도 같은 법으로 다시 읽는다. `go`는 다른 시즌을 다 돈 뒤 시간이 남으면 멈춘 시즌을 까닭과 상관없이 그 턴부터 한 번 더 잇는다(끝난 시즌, 닫힌 시즌, 코드가 바뀌었거나 시간이 끝나 멈춘 시즌만 잇지 않는다). 그래도 알 수 없으면 그 턴을 닫지 않고 그 시즌을 멈춘다(「넣지 못함」. 다시 켜면 그 턴부터 잇는다). 턴을 닫으면 그 턴의 날에 넣을 기회가 없어지기 때문이다. 「다음 턴으로」도 같은 식으로 다시 보낸다.
- 그 시즌의 몫 동안 한 턴을 읽지 못하면 그 시즌을 멈추고 다음 시즌으로 간다(「읽지 못함」. 시간이 남으면 위와 같이 다시 잇고, 다시 켜도 그 턴부터 잇는다). 이번 시즌 상품 상태(`base`)는 시뮬레이션이 닫힐 때까지(`past`는 1분) 다시 읽고, 그래도 읽지 못하면 어느 시즌도 바꾸지 않는다. 운영진이 시뮬레이션을 다시 열면 같은 코드로 `go`를 다시 켜야 일한다. 서버의 지금 턴부터 잇는다. 운영진이 우리 팀이 멈춘 턴에 넣다 만 것을 비웠으면 그 턴부터 다시 진행한다(닫힌 턴과 끝난 시즌은 그대로).
- `strata.mjs`는 응답이 늦거나 끊기면, `429`(`Retry-After`가 있을 때)·`502`·`503`·`504`면 같은 요청 id로 다시 보낸다. 성공 응답의 본문을 읽지 못하면 `INVALID_RESPONSE`를 던진다. 오류의 `requestId`를 쓰기의 마지막 칸(`{ requestId }`)에 넘겨 다시 보내면 두 번 들어가지 않는다. 같은 칸에 `expectedRound`를 주면 `expected_round`로, `expectedGeneration`을 주면 `expected_generation`으로 실린다.
- 승인이 없는 정책은 거절되고 나머지만 들어간다. 승인이 없는 상품별 조치도 스타터는 보낸다. 서버가 그 줄만 받지 않고 `rejected`에 `locked: true`로 돌려주며, 스타터는 「승인 없음」으로 센다. 여러 정책과 조치를 함께 거는 판단은 일부만 들어가면 손해일 수 있다. `handle`은 `state.levers`와 `state.actions`에 있는 것만으로 판단한다.
- 스타터는 `agent.mjs`, `strata.mjs`, `env.mjs`의 sha256을 모든 호출의 `x-agent-hash` 머리에 싣는다(10장 「인계 후 시뮬레이션」). 코드를 다른 파일로 나눴으면 `agent.mjs` 위쪽 `SOURCES`에 그 파일을 더한다. 해시는 시작할 때 재고, `handle`을 부를 때마다 다시 재서 견준다. 도는 중에 소스 파일이 바뀌었으면 그 턴을 닫지 않고 멈춘다(「코드 바뀜」. 남은 시즌도 돌리지 않는다). 다시 켜면 바뀐 코드가 새 해시로 나간다. 16:15 뒤에 이렇게 멈췄으면 16:15에 켜 둔 코드로 되돌리고 다시 켠 뒤 운영진에게 알린다.
- 끝에 시즌 × 턴마다 「들어감 · 거절 · 승인 없음」 건수와 상태를 찍는다. 같은 자리에 겹쳐 보내 마지막 것으로 대체된 기록은 거절로 세지 않고 따로 찍는다.

  | 턴의 상태 | 뜻 |
  |---|---|
  | 끝남 | 보낸 것이 다 들어갔고 다음 턴으로 넘어갔다 |
  | 일부만 들어감 | 서버가 받지 않았거나 승인이 없어 보내지 않은 것이 있다 |
  | 판단 실패 | `handle`이 오류를 냈거나 양식에 맞지 않거나 시간을 넘겼다. 넣지 않고 넘어갔다 |
  | 턴 어긋남 | 서버의 턴이 이미 넘어가 있어 넣던 것을 멈췄다 |
  | 넘어가지 못함 | 「다음 턴으로」가 실패했다. 그 시즌은 여기서 멈춘다 |
  | 넣지 못함 | 들어갔는지 끝내 알 수 없는 쓰기가 있다. 턴을 닫지 않고 그 시즌을 멈췄다. `memory`도 적지 않았다 |
  | 코드 바뀜 | 도는 중에 소스 파일이 바뀌었다. 턴을 닫지 않고 프로그램을 멈췄다 |

  시즌의 상태는 턴이 모두 「끝남」이면 「끝남」이고, 아니면 처음 어긋난 턴의 상태다. 그 밖에 이미 끝남(서버에서 이미 끝난 시즌) · 닫혀 건너뜀 · 읽지 못함 · 시간 끝이 있고, 지난 시즌에는 검증 다 씀 · 검증 실패(넣었지만 검증을 받지 못했다) · 지우기 실패(1턴으로 되돌리지 못해 멈췄다) · 지우기 확인 못함(되돌렸는지 알 수 없어 멈췄다)이 있다. 모든 시즌이 「끝남」 「이미 끝남」 「닫혀 건너뜀」일 때만 종료 코드가 0이다. 「닫혀 건너뜀」은 시뮬레이션이 닫혀 남은 턴을 하지 못한 시즌이라, 0이어도 열두 턴을 다 했다는 뜻은 아니다(끝나지 않은 시즌은 그때까지 넣은 것으로 계산한다). 「들어감」은 서버가 받은 건수이고 맞았는지는 아니다. 팀 코드·연동 키 거절, 이미 끝난 시뮬레이션, 다른 노트북(`AGENT_ELSEWHERE`)은 2, 코드 바뀜은 3, 그 밖은 1이다. 지난 시즌에서 다른 실행이 턴을 넘긴 것을 알아채면 「다른 실행과 겹침」으로 검증을 받지 않고 끝난다.
- 지난 시즌에서 「판단 실패」인 턴이 있으면 검증을 받지 않는다(검증 횟수를 쓰지 않는다).
