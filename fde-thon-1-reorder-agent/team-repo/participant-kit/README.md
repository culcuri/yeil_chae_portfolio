# FDE톤 #1 참가자 키트

운영 에이전트를 만들어 회사에 남기는 데 필요한 것을 담았습니다. 순서는 「연동」 화면의 단계와 같습니다. 의뢰서·평가표·오늘 진행 안내는 「의뢰서」 화면에 있습니다.

운영 에이전트는 회사 서류함으로 들어오는 서류를 읽어 회사 시스템에 기록하고, 평소와 다른 일이 보이면 조치하는 프로그램입니다. 16:15에 인계한 뒤 10분 동안 팀의 개입 없이 인계 후 4개 시즌을 운영하며, 시즌마다 세 턴(시즌 첫날, 27일째, 58일째) 일합니다. 그 10분에 처음 실행하는 코드는 대부분 중간에 멈추므로, 낮 동안 지난 시즌으로 시험해 두어야 합니다.

## 키트 구성

| 파일 | 내용 |
|---|---|
| `agent-spec.md` | 운영 에이전트 명세 한 장. `handle`이 받고 돌려주는 것, 기록 종류, 상품별 조치, 정책이 인계 뒤 어디서 정해지는지, 판단 실패가 되는 경우. AI 도구에 먼저 읽히는 글입니다 |
| `agent-spec.html` | 같은 명세를 브라우저로 보는 판. 파일을 바로 열면 됩니다 |
| `starter/` | 스타터. 운영 에이전트의 출발점 `agent.mjs`, 팀 API를 부르는 작은 클라이언트, 명령줄과 화면 예시, `handle`의 형식 `agent.d.ts`·`agent.schema.json`. 명령과 입력·반환값은 `starter/README.md`에 있습니다. 사용은 선택입니다 |
| `api-guide.md` | 찾아보는 안내. 인증, 경로, 한도, 오류 코드, MCP, 승인, 지난 시즌과 인계 후 4개 시즌의 API |
| `openapi.json` | 팀 API 명세(OpenAPI 3.1). 경로마다 cURL·Python·Node 예시가 있으며 AI 도구에 그대로 줄 수 있습니다 |
| `data-dictionary.md` | 사내 시스템 표 17개와 구 ERP 조회 화면의 칸 뜻, 단위, 행 단위 |
| `practice-data/` | `handle-input-sample.json`은 `dry`에 넣는 견본 입력이고, CSV 12개는 사내 시스템 표와 칸 구조가 같은 견본입니다. 품번·숫자·서류는 예시용으로 만든 값입니다 |

## 순서

| | 할 일 | 명령 |
|---|---|---|
| 1 | 연동 키를 받고 연결을 확인합니다 | `node try.mjs state` |
| 2 | `handle`을 쓰고 양식을 검사합니다 | `node agent.mjs dry …` |
| 3 | 지난 시즌으로 검증합니다 | `node agent.mjs past s25` |
| 4 | 16:15 전에 남길 것을 확인하고 실행해 둡니다 | `node agent.mjs go --keep` |
| 5 | 인계 뒤에는 코드를 고치지 않고 지켜봅니다 | |

명령은 모두 키트의 `starter` 폴더에서 실행합니다. 윈도우 PowerShell에서는 명령 앞에 붙이는 환경 변수를 `$env:STRATA_HANDLE_MS=40000; node agent.mjs past s25`처럼 씁니다. 오류가 오면 맨 아래 「오류가 오면」을 봅니다.

## 1. 연동 키와 연결 확인

「사내 메신저」에서 IT·데이터 팀장에게 API의 용도를 밝히고 연동 키를 요청합니다. 연동 키가 열리면 로그인에 쓴 팀 코드로 API와 MCP를 부를 수 있습니다. 구 ERP 조회도 IT·데이터 팀장에게 용도를 밝혀야 열립니다.

사전 준비 폴더 안에 이 키트를 풀었으면 스타터가 그 폴더의 `.env`(API 주소와 팀 코드)를 그대로 읽습니다. 팀 상태를 읽어 봅니다. 읽기 명령이므로 아무것도 바뀌지 않습니다.

```bash
cd participant-kit/starter
node try.mjs state
```

`.env`가 없는 곳에서 실행할 때는 「연동」 화면에서 API 주소와 팀 코드를 복사해 `.env`를 만듭니다(`starter` 폴더나 그 위 폴더).

```text
STRATA_URL=<API 주소>
STRATA_CODE=<팀 코드>
```

`try.mjs state`는 팀 상태 전체를 JSON 그대로 찍습니다(자르지 않습니다). 파일로 남기려면 `node try.mjs state > state.json`입니다.

응답에 우리 팀 이름이 나오면 연결된 것입니다. `403 TOOL_LOCKED`면 연동 키를 아직 받지 않은 것이고(팀 코드는 맞습니다), `401 UNAUTHORIZED`면 팀 코드를 다시 확인합니다. 「연동」 화면의 최근 호출에 방금 보낸 호출이 `200`으로 남았는지도 봅니다.

팀 코드는 `.env`로만 넣습니다. `STRATA_CODE=… node agent.mjs go`처럼 명령줄에 붙여 실행하면 같은 컴퓨터의 프로세스 목록(`ps`, `pgrep`)에 팀 코드가 그대로 보입니다. AI 코딩 프로그램에 명령을 맡길 때도 같습니다. 저장소나 공유 문서에도 넣지 않습니다. 회사 자료(내려받은 표와 파일, `dump` 결과)도 팀 저장소에 올리지 않고, 행사가 끝나면 지웁니다. MCP 설정은 `api-guide.md` 7장에 있습니다.

## 2. `handle` 쓰기와 양식 검사

고칠 곳은 `starter/agent.mjs`의 `handle` 하나입니다. 턴 하나에 받은 서류와 회사 숫자를 보고 무엇을 넣을지 정해 반환합니다. `{ round, state, skus, base, tables, inbox, fresh, memory, defs }`를 받아 `{ records, levers, actions, handoffs, memory }`를 반환하며, 칸마다의 뜻·단위·예시는 `starter/agent.d.ts`에, 턴마다 받는 것과 서류의 성질은 `starter/README.md` 「한 턴의 입력과 반환값」에 있습니다.

처음에는 기록 하나를 만들어 양식을 익힙니다. 견본 입력의 서류 `D001`에는 「견본 니트 A가 12/20에 1,000장 들어온다」고 적혀 있습니다. `handle` 안의 `const records = [];` 한 줄을 아래로 바꿉니다.

```js
const records = fresh.filter((d) => d.id === "D001")
  .map((d) => ({ doc_id: d.id, type: "inbound", sku_id: "ST26FKN901", qty: 1000, date: "2027-12-20" }));
```

```bash
node agent.mjs dry ../practice-data/handle-input-sample.json
```

「양식 검사 통과 · …ms. 보낼 내용: 기록 1건(inbound 1)」이 나오면 형식이 맞습니다. 서버 없이 `handle`을 한 번 부르고 양식만 검사하므로 값이 맞는지는 보지 않습니다. 「판단 실패」가 나오면 실제 턴에서는 그 턴에 아무것도 들어가지 않으니, 상품별 조치·정책의 이름과 범위 오류는 여기서 먼저 바로잡습니다. 기록 하나의 칸이나 서류 번호가 틀리면 그 기록만 빠지고 「형식이 맞지 않는 기록 N건 제외」가 함께 나옵니다. 통과로 보여도 이 줄이 있으면 고칩니다.

그다음 지난 시즌의 실제 서류를 읽습니다. `node agent.mjs dump s25`는 서류마다 당시 담당자가 넣은 기록(`staff_records`)을 바로 아래에 붙여 `dump-s25.md`로 적습니다. 서류 본문과 담당자 기록을 맞춰 보면 회사가 서류의 어느 내용을 어느 칸에 넣는지 알 수 있습니다. **<u>담당자의 기록이 늘 맞는 것은 아닙니다.</u>** 서류 본문도 함께 읽어 보면 좋습니다. 무엇을 넣어야 맞는지는 이 글에 없습니다. 회사 자료와 직원에게서 찾습니다.

Python이나 다른 언어로 만들어도 됩니다. 상태 읽기 → 판단 → 넣기 → 「다음 턴으로」의 차례를 따르면 되며, 호출 순서는 `api-guide.md` 10장 「한 턴의 호출」에 있습니다. 턴 진행·재시도·시간 제한은 스타터에 맡기고 판단만 다른 언어로 쓸 수도 있습니다. `handle`에서 그 프로그램을 불러 입력을 JSON으로 넘기고 반환값을 JSON으로 받습니다. 그 파일도 `SOURCES`에 추가합니다.

```js
import { execFileSync } from "node:child_process";
export function handle(input, { deadline } = {}) {
  const timeout = deadline ? Math.max(1000, deadline - Date.now() - 500) : 60_000;
  return JSON.parse(execFileSync("python3", ["handle.py"], { input: JSON.stringify(input), encoding: "utf8", maxBuffer: 64 << 20, timeout }));
}
```

### AI 도구에 줄 것

- `openapi.json`(경로·요청·응답·오류·예시)과 `starter/agent.d.ts`(`handle`의 형식)를 대화에 붙이거나 작업 폴더에 둡니다. 행사 중 최신 명세는 「연동 → API 명세」나 `GET /api/openapi.json`에서 받습니다.
- 일을 맡길 때는 이렇게 요청합니다: 「openapi.json의 경로만 써라. 시즌 쓰기에는 x-request-id와, state에서 읽은 expected_round·expected_generation을 함께 실어라. 「다음 턴으로」에는 둘 다 꼭 실어라. 오류는 x-error-table의 action대로 처리하라. 정책의 값과 범위는 GET /api/definitions에서 읽어라」.
- 명세에는 호출 방법만 있습니다. 시즌 이름이나 품번에 값을 묶어 고정하지 말고, 상품·정책 범위·기록 양식은 응답의 `defs`, `forms`, `round`에서 읽게 합니다.

## 3. 지난 시즌으로 검증

`node agent.mjs past s25`는 그 시즌에 앞서 넣은 기록·정책·상품별 조치를 지우고 1턴으로 돌아가, 인계 후 시즌과 같은 세 턴으로 진행한 뒤 검증 결과를 받습니다. 팀원이 같은 시즌을 쓰고 있을 수 있으니 실행 전에 말해 둡니다. 검증은 시즌마다 20번이고, 새 입력일 때만 횟수가 줄어듭니다. 인계 후 시뮬레이션 10분 동안에는 지난 시즌을 검증할 수 없습니다.

1. **성공 기준을 먼저 적습니다.** 예: 판단 실패가 한 턴도 없음, 모든 시즌이 「끝남」, 기록 종류마다 틀림을 뺀 비율이 당시 담당자보다 낮지 않음. 결과를 본 뒤 기준을 고치면 시험하는 의미가 없어집니다.
2. **시즌 하나로 시작해 모든 지난 시즌으로 넓힙니다.** 한 시즌에만 맞춘 규칙은 다른 시즌에서 틀립니다. 인계 후 시즌에는 지난 시즌에 있던 일이 일부 상품에만, 겹쳐서 생깁니다.
3. **결과를 파일로 남겨 비교합니다.** `past`는 끝에 기록 종류마다 **틀림을 뺀 비율**(`net_pct`: 맞은 수에서 틀린 수를 빼고 넣어야 할 수로 나눈 것)을 당시 담당자의 같은 비율과 나란히 출력합니다. 나아졌는지는 이 비율로 봅니다. 맞음 비율은 후보를 넓게 넣을수록 오르지만 그만큼 틀린 기록이 늘어 점수가 깎입니다.
4. **고칠 때마다 다시 실행합니다.** 바꾼 것 없이 다시 실행하면 저장된 결과가 오고 횟수는 줄지 않습니다. 기록을 보내는 차례만 바뀌어도 새 입력입니다.
5. **금액은 차이로만 받습니다.** 운영 수칙과 에이전트의 정책, 상품별 조치가 그 시즌 영업이익을 얼마나 움직였는지 원으로 받고, `GET /api/years/:id/result?lines=1`로 직접 부르면 수칙 줄마다 그 줄을 뺐을 때의 금액도 받습니다(`past`는 부르지 않습니다). 영업이익 자체와 기준의 값은 받지 않습니다. 그때 한 일이 옳았는지는 지난 시즌의 `outcome`과 직원의 기억으로 판단합니다.

**제한 시간도 같이 시험합니다.** 인계 뒤 10분 동안 4개 시즌 × 3턴, 모두 12턴을 진행하므로 턴 하나의 `handle`은 10분의 열두 몫보다 몇 초 짧게 끊깁니다. 넘기면 그 턴은 판단 실패이고 아무것도 들어가지 않습니다. 서류가 가장 많은 1턴이 시간 안에 끝나는지 같은 제한을 걸어 봅니다.

```bash
STRATA_HANDLE_MS=40000 node agent.mjs past s25
```

**직접 넣을지 담당자에게 맡길지 정합니다.**

- 틀리게 넣은 기록은 맞게 넣은 기록 하나만큼 깎입니다. 넣지 않은 자리는 턴이 닫힐 때 회사 담당자가 평소대로 넣고, 그 기록은 우리 팀의 점수에 넣지 않습니다. 담당자가 어떻게 넣는지는 지난 시즌의 `staff_records`에서 봅니다.
- 서류의 일부 칸만 확실하면 그 칸만 메모로 적어 그 업무의 담당자에게 넘길 수 있습니다(`handoffs`). 규칙은 `api-guide.md` 10장 「넘기기」에 있습니다. 넘기기의 효과도 지난 시즌으로 검증합니다.
- 한 서류의 오류가 턴 전체를 멈추지 않도록 서류마다 오류를 따로 처리해 그 서류만 건너뜁니다.

서류를 여러 묶음으로 나눠 읽는 선택형 도우미(`starter/record-batches.mjs`)와, 앞 턴의 조치가 다음 턴의 숫자를 바꾸는 합성 연습(`starter/rehearsal.mjs`)은 `starter/README.md`에 있습니다.

## 4. 16:15 전에 남길 것

아래 네 가지는 16:15 마지막 확정과 함께 굳습니다. 발표 자료만 인계 후 시뮬레이션이 끝나는 16:25쯤까지 고칠 수 있습니다.

1. **남길 정책과 상품별 조치.** 「회사 정책」「상품별 조치」에 남은 값과 「변경 이력」의 변경 사유를 확인합니다. 인계 후 4개 시즌에는 리오더 결재 기간, 사이즈 커브 산정 기간, 광고 배분 기준만 이 값 그대로 이어지고, 나머지 운영 정책은 회사 기본값에서 시작합니다.
2. **운영 수칙.** 이번 시즌에 찾은 운영 값은 「운영 수칙」 화면에서 운영 수칙으로 남겨야 인계 뒤에도 쓰입니다. 인계 후 시즌은 이번 시즌과 상황이 다르므로 그 값이 맞는지 지난 시즌으로 검증합니다.
3. **KPI 설정과 발표 자료.** 「홈」의 「KPI 설정」에 풀 문제(한 문장)와 핵심 KPI를, 「발표 자료」에 발표 파일이나 링크를 냅니다. 링크는 로그인하지 않은 브라우저에서 열리는지 확인합니다.
4. **운영 에이전트.** 지난 시즌으로 검증한 코드를 `node agent.mjs go --keep`으로 실행해 두고 「인계 후 시뮬레이션이 열리기를 기다립니다」가 나왔는지 확인합니다. 비정상 종료되면 저절로 다시 켜져 서버의 지금 턴부터 이어 갑니다. AI 코딩 프로그램의 배경 작업으로 켜면 그 프로그램이 작업을 정리할 때 `--keep`까지 함께 꺼질 수 있으니, 따로 연 터미널 창에서 켜고 그 창을 닫지 않습니다. 노트북은 덮지 말고 절전 모드를 꺼 둡니다.

16:15 전에 코드를 고쳤으면 지난 시즌으로 한 번 더 검증한 뒤 직접 다시 실행합니다.

## 5. 인계 뒤

- 코드를 고치지 않습니다(서약 5). 에이전트가 멈추면 같은 코드로 다시 실행만 합니다(`node agent.mjs go --keep`). 서버의 지금 턴부터 이어 가며, 끝난 시즌과 닫힌 턴은 다시 하지 않습니다.
- 「코드 바뀜」으로 멈췄다면 실행 중에 편집기 저장이나 `git pull` 등으로 소스가 바뀐 것입니다. 16:15에 실행해 둔 코드로 복원해 다시 실행하고 운영진에게 알립니다.
- 10분 동안 「인계 후 운영」에서 지금 시즌과 턴, 마지막 호출과 오류를 봅니다. 종료 코드 0이어도 시뮬레이션이 닫혀 남은 턴을 못 한 시즌(「닫혀 건너뜀」)이 있을 수 있으니, 네 시즌의 마지막 턴까지 닫혔는지 이 화면에서 확인합니다. 끝나지 않은 시즌은 그때까지 넣은 것으로 계산합니다.
- 서버 오류로 에이전트가 일하지 못했으면 시뮬레이션이 닫히기 전에 운영진 자리에 알립니다. 운영진이 시뮬레이션을 한 번 더 열면 안내에 따라 같은 코드로 다시 실행합니다. 다시 연 시뮬레이션의 끝 시각은 `GET /api/years`의 `window.until`에 있습니다.

재실행·제한 시간·종료 코드의 자세한 뜻은 `starter/README.md` 「재실행과 제한 시간」에 있습니다.

## 여러 사람과 프로그램이 함께 일할 때

AI 도구, 화면을 조작하는 에이전트, 명령줄, 직접 만든 프로그램을 모두 쓸 수 있습니다. 어떤 방법을 쓰든 우리 팀에 열린 자료·권한·질문 수·마감은 같습니다.

| 일 | 방법 | 유의할 것 |
|---|---|---|
| 화면 보기·직원에게 질문·승인 요청 | 로그인한 팀 화면 | 메신저는 화면에서만 씁니다. 팀 코드 API로 보내면 `CHAT_SCREEN_ONLY`가 옵니다. 화면 조작으로 보낸 질문도 질문 수에 들어갑니다 |
| 사내 시스템·업체 화면의 표 읽기·내려받기 | 로그인한 팀 화면 | 회사 시스템에는 밖으로 여는 데이터 API가 없습니다. 팀 코드로 부르면 `DATA_SCREEN_ONLY`가 옵니다. 전 기간 파일은 IT·데이터 팀장에게 추출을 요청합니다 |
| 손익·원장, 지난 시즌·인계 후 시즌, 정책·상품별 조치 | REST API 또는 MCP | 연동 키와 그 변경의 승인이 있어야 합니다 |
| 인계 후 회사 운영 | 운영 에이전트 | 인계 뒤에는 코드를 고치거나 새 명령을 보내지 않습니다 |

- 자료는 한 번 받아 팀 안에서 다시 씁니다. 시즌에 쓰는 프로그램은 하나로 정합니다. 인계 후 시뮬레이션에서는 한 팀이 에이전트 하나만 돌릴 수 있습니다(`AGENT_ELSEWHERE`). 지난 시즌 검증은 팀원이 서로 다른 시즌을 나눠 동시에 실행할 수 있습니다.
- 새 쓰기에는 새 `x-request-id`를 붙이고, 응답을 못 받아 다시 보낼 때는 **같은 id와 같은 본문**을 보냅니다. MCP는 `request_id`입니다.
- 「다음 턴으로」를 부르기 전에 기록·정책·상품별 조치의 응답을 모두 확인합니다. 턴이 닫히면 그 턴의 기록은 고칠 수 없습니다.
- 팀 밖 사람에게 맡기기, 다른 팀 계정·자료 쓰기, 무차별 대입, 한도 우회는 할 수 없습니다.

## 오류가 오면

오류 응답 본문은 `{ error, code }`입니다. 프로그램은 `code`로 오류를 가르고, 아래 네 가지 조치 가운데 하나를 합니다. 같은 표가 명세의 `components.x-error-table`에 HTTP 상태와 함께 있으며, 코드별 뜻은 `api-guide.md` 6장에 있습니다.

| 조치 | 코드 |
|---|---|
| 같은 요청 id로 다시 보냅니다. `Retry-After`에 적힌 초만큼 기다리고, 값이 없으면 약 1초 기다립니다. 응답이 없을 때와 408·429·5xx도 같습니다. 546은 서버 함수가 한 요청의 계산 한도를 넘은 경우이고, 502·504는 게이트웨이 오류입니다. 스타터는 이 방식으로 처리합니다 | `RATE_LIMITED` `BUSY` `SERVER_ERROR` `ERROR` `CONFLICT` `CHAT_BUSY` `LEGACY_BUSY` `TURN_NOT_YET` `HEADS_BUSY` `CODE_LOCKED` `VERIFY_QUEUED` |
| `GET /api/years/:id/state`를 다시 읽고 서버의 턴(`round`·`generation`)부터 이어서 진행합니다. 보내던 나머지 요청은 버립니다. `RULES_CHANGED`는 운영 수칙을 저장할 때만 오며, 운영 수칙을 다시 읽은 뒤 저장합니다. `HEADS_CHANGED`는 화면의 인터뷰에서만 오며, 대화를 다시 읽은 뒤 보냅니다 | `ROUND_MISMATCH` `GENERATION_MISMATCH` `SEASON_DONE` `ROUND_CLOSED` `RULES_CHANGED` `HEADS_CHANGED` |
| 보낸 내용을 고칩니다. 같은 내용을 다시 보내면 같은 오류가 옵니다 | `BAD_REQUEST` `INVALID_VALUE` `INVALID_RECORD` `INVALID_RULES` `REASON_REQUIRED` `UNKNOWN_LEVER` `UNKNOWN_ACTION` `UNKNOWN_KIND` `UNSUPPORTED_FILTER` `LEGACY_BAD_QUERY` `UNKNOWN_SKU` `UNKNOWN_TABLE` `UNKNOWN_YEAR` `NOT_FOUND` `NOT_SCHEDULED` `RECORDS_FULL` `DECISIONS_FULL` `REQUEST_REUSED` `CHANGED_BY_TEAMMATE` `MEMBER_REQUIRED` `CODE_EMPTY` `CODE_BAD_CODE` `CODE_SCENE` |
| 그 작업을 멈추고 팀원에게 알립니다. `CONFIG_MISSING`은 운영진에게 알립니다. 시간이 지나면 열리는 `NOT_STARTED`·`HEADS_NOT_OPEN`과 열리기 전의 `YEARS_CLOSED`는 열린 뒤에 다시 보냅니다 | `UNAUTHORIZED` `FORBIDDEN` `TOOL_LOCKED` `TOOL_ONLY` `LEVER_LOCKED` `SYSTEM_LOCKED` `LEGACY_NO_API` `DATA_SCREEN_ONLY` `ARCHIVE_LOCKED` `NOT_PRACTICE` `CHAT_SCREEN_ONLY` `CHAT_API_LOCKED` `DISPUTE_SCREEN_ONLY` `DISPUTE_LOCKED` `FEEDBACK_CLOSED` `NO_RECORD` `NOT_STARTED` `WRITE_LOCKED` `YEARS_CLOSED` `RULES_FROZEN` `LOCKED` `NO_RUNS_LEFT` `CHAT_LIMIT` `CHAT_CLOSED` `CHAT_OFF` `PERSON_AWAY` `DISPUTE_DONE` `DISPUTE_TRIES` `AGENT_ELSEWHERE` `CONFIG_MISSING` `HEADS_SCREEN_ONLY` `HEADS_NOT_READY` `HEADS_NOT_OPEN` `HEADS_CLOSED` `HEADS_LIMIT` `NOTHING_TO_ACCEPT` `NOTHING_TO_END` `NOTHING_TO_JUDGE` `CODE_NO_GRANT` `CODE_LEVEL` `CODE_DONE` `CODE_CLOSED` |

`LEVER_LOCKED`가 오면 승인을 받지 않은 그 정책만 빼고 나머지를 보냅니다. `CHANGED_BY_TEAMMATE`는 저장할 때 본 값(`base`)과 달리 그사이 팀원이 그 정책을 바꾼 경우이며, 본문의 지금 값을 확인한 뒤 다시 정합니다. `TURN_NOT_YET`은 인계 후 시즌의 턴이 시계에 맞춰 닫히기 때문에 오며, 스타터는 Retry-After만큼 기다렸다가 같은 요청 id로 다시 보냅니다. 429 가운데 `NO_RUNS_LEFT`와 `CHAT_LIMIT`은 다시 보내도 같은 오류가 옵니다.
