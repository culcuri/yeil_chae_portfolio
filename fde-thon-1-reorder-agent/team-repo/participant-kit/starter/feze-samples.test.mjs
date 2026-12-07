// 담당자 연습 견본 회귀 시험(서버에 보내지 않음): node feze-samples.test.mjs
// 견본은 연습용이라 실제 기록으로 넣지 않는다. 여기서는 handle의 판단만 확인한다
import { decide } from "./feze.mjs";
const skus = ["ST26FKN012", "ST26FKN006", "ST26FKN007", "ST26FOT003"].map((sku_id) => ({ sku_id, name: { ST26FKN012: "니트 폴로", ST26FKN006: "모헤어 터치 니트", ST26FKN007: "에센셜 코튼 니트", ST26FOT003: "구스 롱 다운" }[sku_id], factory_leadtime_days: 60, on_order: [] }));
const state = { year: { start: "2026-12-05" }, actions: [] };
const run = (docs) => decide({ round: { index: 0, day: 0 }, state, skus, base: skus, inbox: { docs }, fresh: docs, memory: null }).records;
let fail = 0;
const check = (name, got, want) => { const ok = JSON.stringify(got) === JSON.stringify(want); if (!ok) fail++; console.log(ok ? "통과" : "실패", name, ok ? "" : `\n  받은 값 ${JSON.stringify(got)}\n  기대 값 ${JSON.stringify(want)}`); };

// 1) 생산 최동민 견본: 새 공장(샤먼 톈룬복장) 패킹리스트. 묶음(扎) × 5장 + 낱장(散件)
const pl = { id: "P1", round: 0, from: "厦门天润服装", subject: "PACKING LIST", body: "연습용 PACKING LIST\n供应商: 厦门天润服装.\n款号: TR-KN012.\n颜色,尺码,箱数,扎数,散件 순서\nGREY,M,3,12,3\nGREY,L,2,8,2\n물류팀 메모: 3PL 입고 예정 2027/01/15." };
check("톈룬 패킹리스트(니트)", run([pl]), [{ doc_id: "P1", type: "inbound", sku_id: "ST26FKN012", qty: 105, date: "2027-01-15" }]);
// 니트가 아니고 묶음당 장수가 없으면 비워 둔다
check("톈룬 패킹리스트(아우터, 묶음당 장수 없음)", run([{ ...pl, id: "P2", body: pl.body.replace("TR-KN012", "TR-OT003") }]), []);
// 서류에 묶음당 장수가 적혀 있으면 그 값
check("톈룬 패킹리스트(아우터, 每扎4件)", run([{ ...pl, id: "P3", body: pl.body.replace("TR-KN012.", "TR-OT003.\n每扎4件").replace("GREY,M,3,12,3", "GREY,M,3,12,3").replace("GREY,L,2,8,2", "GREY,L,2,8,2") }]), [{ doc_id: "P3", type: "inbound", sku_id: "ST26FOT003", qty: 12 * 4 + 3 + 8 * 4 + 2, date: "2027-01-15" }]);

// 2) 물류·CS 김은솔 견본 규칙: 표시≠실제(모헤어 GR, 8/4 이후 입고분)만 불량. 그 밖의 촉감 불만은 단순 변심
const inb = { id: "I1", round: 0, from: "닝보 성화편직", subject: "PACKING LIST", body: "PACKING LIST\n品名: 모헤어\nCTN NO.,COLOR,SIZE,CTNS,REMARK,G.W(KG)\n1-10,GREY MEL,M,10,,100\nTTL CTNS: 10\n물류팀 메모: 3PL 입고 예정 10/19" };
const ticket = (id, prod, date, memo) => ({ id, round: 0, from: "CS 상담 툴", subject: "상담 티켓 " + id, body: `티켓번호: ${id}\n접수일시: ${date} 10:00\n판매처: 무신사\n상품: ${prod}\n문의유형: 반품\n사유코드: 단순 변심\n상담메모: ${memo}\n처리상태: 접수완료` });
const cs = run([inb, ticket("T1", "모헤어 터치 니트 멜란지 그레이 M", "2026-11-02", "작년에 산 거랑 촉감이 다름"), ticket("T2", "모헤어 터치 니트 블랙 M", "2026-11-02", "작년에 산 거랑 촉감이 다름"), ticket("T3", "모헤어 멜그 엘", "2026-10-01", "촉감이 다름"), ticket("T4", "에센셜 코튼 니트 블랙 M", "2026-11-02", "원하는 촉감이 아님")]).filter((r) => r.type === "cs");
check("CS 재분류(가: GR 입고 뒤=불량, 나: 다른 컬러·입고 전·순면=기록 없음)", cs, [{ doc_id: "T1", type: "cs", sku_id: "ST26FKN006", issue: "defect" }]);
process.exit(fail ? 1 : 0);
