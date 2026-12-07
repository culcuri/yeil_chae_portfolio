# 데모 재현

에이전트 구현은 [team-repo](../team-repo)에 있습니다(원본 https://github.com/yunsulee2/fde-hackathon). 아래 명령은 `team-repo/participant-kit/starter`에서 실행합니다. 서버에는 아무것도 보내지 않습니다.

```bash
node agent.mjs dry <입력 파일>   # 운영 로그의 서류 한 줄을 넣은 입력 파일
node feze-samples.test.mjs       # 새 공장 패킹리스트와 CS 재분류 견본 시험
```

## 판단이 나오는 곳 (`feze.mjs`)

| 판단 | 코드 위치 |
|---|---|
| 공장 이름 통일 | `FACTORIES` |
| 새 공장 묶음 양식 수량 | `bundleQty`, `PCS_PER_BUNDLE` |
| 표시와 실제 사양이 다른 상품의 CS 불량 재분류 | `SPEC_MISMATCH`, `specDefect` |
| 셀럽·협찬 상품만 지금 리오더 + 검품 우선 + 기획전 제외 | 셀럽 `reorder_now` 규칙 |
| 확신 없는 서류는 넣지 않음 | 각 파서의 skip 분기 |

지금 리오더 수량은 하루 판매 × 판매일 × 1.2 − 보유로 계산하고, 최대 5,000장, 최소 발주량 이상으로 제한합니다.
