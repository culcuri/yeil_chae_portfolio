// FEZE 운영 에이전트: 서류 → 기록, 셀럽 착용 → 그 상품만 지금 리오더.
// 원칙: 확실한 칸만 넣는다(틀린 기록은 맞은 기록 하나만큼 감점). 애매하면 비워 둔다(담당자가 넣는다).

// ---------- 공장 ----------
const FACTORIES = [
  { code: "FAC-CN1", region: "CN", keys: ["성화", "盛华", "宁波", "닝보"] },
  { code: "FAC-CN2", region: "CN", keys: ["금운", "锦云", "苏州", "쑤저우"] },
  { code: "FAC-CN3", region: "CN", keys: ["운석", "云石", "青岛", "칭다오"] },
  { code: "FAC-VN1", region: "VN", keys: ["탄록", "Tan Loc", "빈즈엉", "Binh Duong"] },
  { code: "FAC-KR1", region: "KR", keys: ["로웰"] },
  { code: "FAC-KR2", region: "KR", keys: ["솔빛"] },
  { code: "FAC-KR3", region: "KR", keys: ["모아라"] },
  // 새 공장(인계 후 시즌부터): 샤먼 톈룬복장. 근거: 생산 최동민 연습 견본(厦门天润服装, 款号 TR-KN012)
  { code: "FAC-CN-TR", region: "CN", keys: ["厦门天润", "天润", "톈룬", "샤먼 톈룬", "厦门"] },
];
export function factoryOf(text) {
  for (const f of FACTORIES) if (f.keys.some((k) => text.includes(k))) return f;
  return null;
}
const TRANSIT = { CN: 12, KR: 1 }; // 공장 출고 → 창고 도착(일). 베트남은 20~22일로 확정이 안 되어 쓰지 않는다

// ---------- 상품 이름 → 품번 ----------
// 공장·매장이 부르는 말(지난 시즌 서류와 담당자 기록에서 확인). fac가 있으면 그 공장 서류에서만 쓴다
const ALIASES = [
  ["로고니트", "ST26FKN014"], ["면니트", "ST26FKN007"], ["눈꽃니트", "ST26FKN009"], ["싱글코트", "ST26FOT012"],
  ["조끼", "ST26FKN008", "FAC-CN1"], ["조끼", "ST26FOT004", "FAC-CN3"], ["울비니", "ST26FAC001"], ["반팔", "ST26FSW007"],
  ["바람막이", "ST26FOT010"], ["로고맨투맨", "ST26FSW004"], ["숏패딩", "ST26FOT005"], ["블루종", "ST26FOT008"],
  ["항공점퍼", "ST26FOT015"], ["후리스", "ST26FOT007"], ["세무자켓", "ST26FOT016"], ["워크자켓", "ST26FOT011"],
  ["면바지", "ST26FPT008"], ["숄칼라", "ST26FKN005"], ["맨투맨", "ST26FSW003"],
  ["건빵바지", "ST26FPT001", "FAC-KR2"], ["건빵바지", "ST26FPT006", "FAC-CN3"], ["맥코트", "ST26FOT013"],
  ["청자켓", "ST26FOT014"], ["카라니트", "ST26FKN012"], ["니트후드", "ST26FKN004"], ["반집업", "ST26FKN003"],
  ["카펜터", "ST26FPT007"], ["램스울라운드", "ST26FKN002"], ["피그먼트후드집업", "ST26FSW002"], ["집업가디건", "ST26FKN010"],
  ["야구점퍼", "ST26FOT009"], ["꽈배기니트", "ST26FKN001"], ["야구모자", "ST26FAC002"], ["후드티", "ST26FSW001"],
  ["기지바지", "ST26FPT005"], ["그래픽긴팔", "ST26FSW006"], ["뽀글이", "ST26FOT006"], ["목도리", "ST26FKN013"],
  ["추리닝", "ST26FPT003"], ["와플", "ST26FKN011"], ["모헤어", "ST26FKN006"], ["체크남방", "ST26FSW009"],
  ["청바지", "ST26FPT002"], ["골덴바지", "ST26FPT004"], ["숏푸퍼", "ST26FOT001"], ["후드다운파카", "ST26FOT002"],
  ["구스롱다운", "ST26FOT003"], ["경량다운베스트", "ST26FOT004"], ["웰론숏패딩", "ST26FOT005"],
];
const ALIAS_SET = new Set();
const norm = (s) => String(s ?? "").toLowerCase().replace(/[\s\-_·()（）]/g, "");

// 상품별 색상(ERP 옵션 마스터). 서류의 색상이 이 상품에 없으면 그 상품이 아니다
const SKU_COLORS = {"ST26FAC001": ["버건디", "블랙", "멜란지 그레이", "오트밀"], "ST26FAC002": ["블랙", "아이보리", "네이비"], "ST26FKN001": ["버건디", "차콜", "멜란지 그레이", "아이보리"], "ST26FKN002": ["블랙", "네이비", "오트밀"], "ST26FKN003": ["브라운", "크림", "멜란지 그레이"], "ST26FKN004": ["차콜", "멜란지 그레이"], "ST26FKN005": ["브라운", "차콜"], "ST26FKN006": ["블랙", "크림", "멜란지 그레이"], "ST26FKN007": ["블랙", "아이보리", "네이비", "올리브"], "ST26FKN008": ["차콜", "오트밀"], "ST26FKN009": ["멜란지 그레이", "네이비"], "ST26FKN010": ["블랙", "차콜"], "ST26FKN011": ["블랙", "멜란지 그레이", "아이보리"], "ST26FKN012": ["브라운", "네이비"], "ST26FKN013": ["버건디", "멜란지 그레이", "오트밀"], "ST26FKN014": ["블랙", "크림"], "ST26FOT001": ["블랙", "크림", "올리브"], "ST26FOT002": ["블랙", "차콜", "카키"], "ST26FOT003": ["블랙", "차콜"], "ST26FOT004": ["블랙", "차콜", "네이비"], "ST26FOT005": ["블랙", "아이보리"], "ST26FOT006": ["블랙", "브라운", "크림"], "ST26FOT007": ["네이비", "세이지"], "ST26FOT008": ["버건디", "블랙", "차콜"], "ST26FOT009": ["블랙", "네이비"], "ST26FOT010": ["블랙", "카키"], "ST26FOT011": ["브라운", "네이비"], "ST26FOT012": ["블랙", "브라운", "차콜"], "ST26FOT013": ["블랙", "차콜"], "ST26FOT014": ["블랙", "스카이블루"], "ST26FOT015": ["블랙", "올리브"], "ST26FOT016": ["블랙", "브라운"], "ST26FPT001": ["블랙", "차콜", "카키"], "ST26FPT002": ["블랙", "스카이블루"], "ST26FPT003": ["블랙", "멜란지 그레이", "오트밀"], "ST26FPT004": ["브라운", "차콜"], "ST26FPT005": ["블랙", "차콜"], "ST26FPT006": ["블랙", "올리브"], "ST26FPT007": ["블랙", "스카이블루"], "ST26FPT008": ["블랙", "카키", "올리브"], "ST26FSW001": ["블랙", "멜란지 그레이", "네이비", "오트밀"], "ST26FSW002": ["브라운", "차콜"], "ST26FSW003": ["블랙", "멜란지 그레이", "아이보리"], "ST26FSW004": ["버건디", "멜란지 그레이", "네이비"], "ST26FSW005": ["블랙", "멜란지 그레이", "아이보리"], "ST26FSW006": ["블랙", "아이보리"], "ST26FSW007": ["블랙", "멜란지 그레이", "아이보리"], "ST26FSW008": ["블랙", "차콜"], "ST26FSW009": ["버건디", "네이비"], "ST26FSW010": ["아이보리", "스카이블루"]};
const COLOR_EN = { BLACK: "블랙", BK: "블랙", CREAM: "크림", OLIVE: "올리브", IVORY: "아이보리", NAVY: "네이비", "GREY MEL": "멜란지 그레이", GREY: "멜란지 그레이", GRAY: "멜란지 그레이", GR: "멜란지 그레이", "회색": "멜란지 그레이", "그레이": "멜란지 그레이", "GREY MELANGE": "멜란지 그레이", "MELANGE GREY": "멜란지 그레이", "MEL GREY": "멜란지 그레이", CHARCOAL: "차콜", BROWN: "브라운", OATMEAL: "오트밀", BURGUNDY: "버건디", SAGE: "세이지", KHAKI: "카키", "SKY BLUE": "스카이블루", SKYBLUE: "스카이블루", "검정": "블랙", "검정색": "블랙", "갈색": "브라운", "남색": "네이비", "진회색": "차콜", "멜그": "멜란지 그레이" };
export function colorKo(c) {
  const t = String(c ?? "").trim();
  return COLOR_EN[t.toUpperCase()] ?? COLOR_EN[t] ?? t;
}
// true: 모두 맞음, false: 맞지 않는 색이 있음, null: 확인할 수 없음
export function colorsFit(sku, list) {
  const set = SKU_COLORS[sku];
  if (!set || !list.length) return null;
  const ks = new Set(Object.values(COLOR_EN).concat(Object.values(SKU_COLORS).flat()));
  for (const c of list) { const k = colorKo(c); if (ks.has(k) && !set.includes(k)) return false; }
  return true;
}

export function buildCatalog(skus) {
  const ids = new Set(skus.map((s) => s.sku_id));
  const entries = [];
  for (const s of skus) if (s.name) entries.push({ a: norm(s.name.replace(/\(.*?\)/g, "")), sku: s.sku_id, fac: null });
  for (const [a, sku, fac] of ALIASES) { ALIAS_SET.add(norm(a)); if (ids.has(sku)) entries.push({ a: norm(a), sku, fac: fac ?? null }); }
  return { ids, entries };
}

// text의 맨 앞(또는 전체)에 오는 상품 이름을 찾는다. 하나로 정해지지 않으면 null
// 상품 이름 뒤에 남은 말이 색상·사이즈뿐인지(다른 상품 이름이 붙어 있으면 다른 상품일 수 있다)
const EXTRA_COLORS = ["흰색", "화이트", "스카이", "회색", "그레이", "베이지", "아이보리", "검은색", "블루", "연청", "중청", "진청", "ol", "bk", "bl", "nv", "iv", "gy", "kh", "br", "cr", "ch", "gr", "mel"];
const SIZE_RE = /^(xxs|xs|s|m|l|xl|xxl|2xl|3xl|xxxl|free|프리|f|os|all|엘|라지|엑스라지|투엑스라지|미디움|미디엄|스몰|\d{2,3})/;
function restOk(rest) {
  let r = rest.replace(/[(),/]/g, "");
  const words = [...new Set([...Object.values(SKU_COLORS).flat(), ...Object.keys(COLOR_EN), ...Object.values(COLOR_EN), ...EXTRA_COLORS].map(norm))].sort((a, b) => b.length - a.length);
  for (let guard = 0; r && guard < 10; guard++) {
    const w = words.find((x) => x && r.startsWith(x));
    if (w) { r = r.slice(w.length); continue; }
    const m = r.match(SIZE_RE);
    if (m) { r = r.slice(m[0].length); continue; }
    break;
  }
  return r === "";
}
export function matchProduct(cat, text, fac, { prefix = true, exact = false, loose = false } = {}) {
  const t = norm(text);
  if (!t) return null;
  // 공장 스타일 번호 → 회사 품번: 탄록 STR-OT001 → ST26FOT001(지난 시즌 담당자 기록),
  // 톈룬 TR-KN012 → ST26FKN012(생산 최동민 연습 견본: 款号 TR-<카테고리코드><번호> → ST26F<카테고리코드><번호>)
  const sm = String(text).match(/(?:^|[^A-Z])S?TR-?([A-Z]{2})(\d{3})/i);
  if (sm) {
    const code = sm[1].toUpperCase() + sm[2];
    if (cat.ids.has("ST26F" + code)) return "ST26F" + code;
    const cand = [...cat.ids].filter((id) => id.endsWith(code));
    return cand.length === 1 ? cand[0] : null;
  }
  const direct = String(text).match(/ST\d{2}F[A-Z]{2}\d{3}/);
  if (direct && cat.ids.has(direct[0])) return direct[0];
  let best = 0, hits = new Set();
  for (const e of cat.entries) {
    if (!e.a) continue;
    if (e.fac && fac && e.fac !== fac.code) continue;
    const ok = exact ? t === e.a || (!ALIAS_SET.has(e.a) && t.includes(e.a)) : prefix ? t.startsWith(e.a) && (loose || restOk(t.slice(e.a.length))) : t.includes(e.a);
    if (!ok) continue;
    if (e.a.length > best) { best = e.a.length; hits = new Set([e.sku]); }
    else if (e.a.length === best) hits.add(e.sku);
  }
  if (hits.size !== 1) return null;
  // fac 없는 서류에서 공장별 별칭만 맞았으면 확실하지 않다
  const sku = [...hits][0];
  const amb = cat.entries.filter((e) => e.a.length === best && t.startsWith(e.a) && e.fac && !fac);
  if (amb.length && new Set(amb.map((e) => e.sku)).size > 1) return null;
  return sku;
}

// ---------- 날짜 ----------
export function seasonYear(state) {
  const s = state?.year?.start;
  return s ? Number(s.slice(0, 4)) : null;
}
// 해가 없는 날짜는 시즌 달력으로: 6월 이후면 시즌 시작 해, 그 앞이면 다음 해
export function parseDate(str, Y) {
  if (!str) return null;
  const s = String(str).trim();
  let m, y = null, mo, d;
  if ((m = s.match(/(\d{4})\s*[-./년]\s*(\d{1,2})\s*[-./월]\s*(\d{1,2})/))) { y = +m[1]; mo = +m[2]; d = +m[3]; }
  else if ((m = s.match(/(\d{1,2})\s*월\s*(\d{1,2})\s*일?/))) { mo = +m[1]; d = +m[2]; }
  else if ((m = s.match(/^(\d{1,2})\s*[./]\s*(\d{1,2})(?!\d)/))) { mo = +m[1]; d = +m[2]; }
  else return null;
  if (!(mo >= 1 && mo <= 12 && d >= 1 && d <= 31)) return null;
  if (y == null) { if (!Y) return null; y = mo >= 6 ? Y : Y + 1; }
  return `${y}-${String(mo).padStart(2, "0")}-${String(d).padStart(2, "0")}`;
}
const addDays = (iso, n) => {
  const t = new Date(iso + "T00:00:00Z"); t.setUTCDate(t.getUTCDate() + n);
  return t.toISOString().slice(0, 10);
};

// ---------- 패킹리스트 ----------
export function parsePL(body) {
  const lines = body.split(/\r?\n/);
  const res = { rows: [], name: null, style: null, dateLine: null, totalBoxes: null, bad: false };
  let m;
  for (const l of lines) {
    if ((m = l.match(/^\s*(?:品名|品名\/Description|Description|Item|품명)\s*[:：]\s*(.+)/i))) res.name = m[1].trim();
    else if ((m = l.match(/품명\(사진 그대로\)\s*[:：]\s*(.+)/))) res.name = m[1].trim();
    else if ((m = l.match(/^\s*(?:Style(?: No\.?)?|款号|款號|스타일 ?번호)\s*[:：]\s*(.+)/i))) res.style = m[1].trim().replace(/[.。]+$/, "");
    if ((m = l.match(/(?:每扎|扎\s*\/|묶음당|1\s*扎\s*=?)\s*(\d+)\s*(?:件|장|pcs)/i))) res.perBundle = +m[1];
    if (/(입고 예정|들어올 날|도착|ETA|ETD|출고일|선적|ship|입고일)/i.test(l) && /\d/.test(l) && !/^\d+,/.test(l)) {
      if (!res.dateLine) res.dateLine = l; else res.dateLine2 = l;
    }
    if ((m = l.match(/(?:TTL CTNS|Total cartons|TOTAL CTNS)\s*[:：]?\s*(\d+)/i))) res.totalBoxes = +m[1];
    else if ((m = l.match(/합계\s*[:：]\s*박스\s*(\d+)\s*개/))) res.totalBoxes = +m[1];
    else if ((m = l.match(/^합계,(?:[^,]*,)*?(\d+),?\s*$/))) res.totalBoxes = +m[1];
  }
  const hdrIdx = lines.findIndex((l) => l.includes(",") && /(COLOR|COLOUR|색상|颜色|顏色)/i.test(l));
  if (hdrIdx >= 0) {
    const H = lines[hdrIdx].split(",").map((s) => s.trim().toUpperCase());
    const fi = (...ks) => H.findIndex((h) => ks.includes(h) || ks.some((k) => /[\u4e00-\u9fff]/.test(k) && h.startsWith(k)));
    // 톈룬 양식: 颜色,尺码,箱数,扎数,散件 (묶음 수 × 묶음당 장수 + 낱장)
    const iBundle = fi("扎数", "扎數", "묶음수", "묶음"), iLoose = fi("散件", "낱장");
    const ic = fi("COLOR", "COLOUR", "색상", "颜色", "顏色"), is = fi("SIZE", "사이즈", "尺码", "尺碼"), ib = fi("CTNS", "CARTONS", "박스", "CTN QTY", "CTN", "箱数", "箱數"),
      ir = fi("REMARK", "NOTE", "비고", "REMARKS"), ip = fi("TTL PCS", "TOTAL PCS", "QTY", "PCS", "수량", "TOTAL QTY"),
      ipc = fi("PCS/CTN", "QTY/CTN", "입수"), inm = fi("품명", "DESCRIPTION"), ist = fi("STYLE", "STYLE NO", "STYLE NO.");
    if (ic < 0 || is < 0) res.bad = true;
    res.bundleForm = iBundle >= 0;
    for (let i = hdrIdx + 1; i < lines.length; i++) {
      const raw = lines[i];
      if (!raw.includes(",")) continue;
      const c = raw.split(",").map((s) => s.trim());
      if (/^(합계|TTL|TOTAL)/i.test(c[0])) continue;
      if (!c[ic]) continue;
      const row = { color: c[ic], size: c[is], boxes: ib >= 0 && c[ib] !== "" ? Number(c[ib]) : null };
      const rem = ir >= 0 ? c[ir] || "" : "";
      const lm = rem.match(/(\d+)\s*(pcs|장|PCS)/i);
      row.last = lm ? +lm[1] : null;
      if (rem && !lm && !/^\s*$/.test(rem)) row.oddRemark = rem;
      if (ip >= 0 && c[ip] !== "" && c[ip] != null) row.pcs = Number(c[ip].replace(/[^\d]/g, ""));
      if (ipc >= 0 && c[ipc] !== "" && c[ipc] != null) row.ppc = Number(c[ipc].replace(/[^\d]/g, ""));
      if (inm >= 0 && c[inm]) row.name = c[inm];
      if (ist >= 0 && c[ist]) row.style = c[ist];
      if (iBundle >= 0) {
        const nb = c[iBundle], nl = iLoose >= 0 ? c[iLoose] : "0";
        if (!/^\d+$/.test(nb ?? "") || !/^\d*$/.test(nl ?? "")) row.unknown = true;
        else { row.bundles = +nb; row.loose = nl === "" ? 0 : +nl; }
      }
      res.rows.push(row);
    }
  } else {
    for (const l of lines) {
      if ((m = l.match(/^\s*[-•]\s*(.+?)\s+(\S+)\s*[—–-]+\s*(.+)$/)) && /박스/.test(m[3])) {
        const row = { color: m[1].trim(), size: m[2].trim() };
        const t = m[3]; let mm;
        if ((mm = t.match(/(\d[\d,]*)\s*박스/))) row.boxes = +mm[1].replace(/,/g, "");
        row.last = (mm = t.match(/끝\s*박스\s*(\d+)\s*장/)) ? +mm[1] : null;
        if ((mm = t.match(/^(\d[\d,]*)\s*장/))) row.pcs = +mm[1].replace(/,/g, "");
        if (/흐림|안 보|\?|불명|모름/.test(t)) row.unknown = true;
        res.rows.push(row);
      }
    }
  }
  return res;
}

// 묶음(扎)당 장수. 근거: 생산 최동민 연습 견본 — 니트 한 묶음 = 5장만 확인됨.
// 다른 카테고리는 서류에 묶음당 장수가 적혀 있을 때만 그 값을 쓰고, 없으면 기록하지 않는다(담당자에게 맡김)
const PCS_PER_BUNDLE = { KN: 5 };
function bundleQty(pl, sku) {
  const cat2 = (sku.match(/^ST\d{2}F([A-Z]{2})/) || [])[1];
  const per = pl.perBundle || PCS_PER_BUNDLE[cat2];
  if (!per) return null;
  let total = 0;
  for (const r of pl.rows) {
    if (r.unknown || r.bundles == null) return null;
    if (r.loose < 0 || r.loose >= per) return null; // 낱장이 한 묶음 이상이면 읽기가 이상하다
    total += r.bundles * per + r.loose; // 박스 수(箱数)나 발주량이 아니라 묶음 × 묶음당 장수 + 낱장
  }
  return total > 0 ? total : null;
}
function packedQty(pl, sku) {
  if (pl.bundleForm) return bundleQty(pl, sku);
  const P = /^ST\d{2}FOT/.test(sku) ? 12 : 40; // 박스당 장수: 아우터 12, 나머지 40 (지난 3시즌 패킹리스트 전부 일치)
  let total = 0, boxes = 0;
  for (const r of pl.rows) {
    if (r.unknown || r.oddRemark) return null;
    if (r.boxes != null) boxes += r.boxes;
    if (r.pcs != null && !Number.isNaN(r.pcs)) { total += r.pcs; continue; }
    const p = r.ppc || P;
    if (r.boxes == null || Number.isNaN(r.boxes) || r.boxes <= 0) return null;
    if (r.last != null) { if (r.last <= 0 || r.last > p) return null; total += (r.boxes - 1) * p + r.last; }
    else total += r.boxes * p;
  }
  if (pl.totalBoxes != null && boxes > 0 && pl.totalBoxes !== boxes) return null;
  return total > 0 ? total : null;
}

function plDate(pl, fac, Y) {
  const line = pl.dateLine;
  if (!line || pl.dateLine2) return null; // 날짜 줄이 둘 이상이면 어느 것인지 확실하지 않다
  const v = line.replace(/^.*?(입고 예정일|입고 예정|들어올 날|도착 예정|도착|ETA|ETD|출고일|선적일|선적|입고일)\s*[:：,]?\s*/i, "");
  const d = parseDate(v, Y);
  if (!d) return null;
  if (/(ETD|출고일|선적|ship)/i.test(line) && !/(입고|도착|ETA|들어올)/i.test(line)) {
    const t = fac && TRANSIT[fac.region];
    return t ? addDays(d, t) : null;
  }
  return d;
}

function readPackingList(doc, cat, Y) {
  const pl = parsePL(doc.body);
  if (pl.bad || !pl.rows.length) return null;
  const fac = factoryOf(doc.from + " " + doc.body.slice(0, 300));
  const styles = new Set(pl.rows.map((r) => r.style).filter(Boolean));
  const names = new Set(pl.rows.map((r) => r.name).filter(Boolean));
  if (styles.size > 1 || names.size > 1) return null; // 한 서류에 여러 상품: 이번엔 넣지 않는다
  const label = pl.style || [...styles][0] || pl.name || [...names][0];
  const sku = label && matchProduct(cat, label, fac, { exact: true });
  if (!sku) return null;
  // 이름으로 찾은 상품만 색상으로 다시 확인한다(공장 스타일 번호로 찾은 것은 번호가 근거)
  const byCode = /(?:^|[^A-Z])S?TR-?[A-Z]{2}\d{3}|ST\d{2}F[A-Z]{2}\d{3}/i.test(label);
  if (!byCode && colorsFit(sku, pl.rows.map((r) => r.color)) === false) return null;
  const qty = packedQty(pl, sku);
  const date = plDate(pl, fac, Y);
  if (!qty || !date) return null;
  return { doc_id: doc.id, type: "inbound", sku_id: sku, qty, date };
}

// ---------- 3PL(김포 풀필먼트 등) 입고예정 확정 ----------
function readFulfillment(doc, cat, Y, skus) {
  const lines = doc.body.split(/\r?\n/).map((l) => l.trim()).filter(Boolean);
  const hi = lines.findIndex((l) => l.includes(",") && /(qty|수량)/i.test(l) && /(옵션|option)/i.test(l));
  if (hi < 0) return null;
  const H = lines[hi].split(",").map((x) => x.trim().toLowerCase());
  const iq = H.findIndex((h) => /qty|입고예정수량|수량/.test(h)), io = H.findIndex((h) => /옵션|option/.test(h));
  const inm = H.findIndex((h) => /상품명|product ?name|item ?name/.test(h)), idt = H.findIndex((h) => /expected|예정일|date/.test(h));
  let qty = 0; const names = new Set(), dates = new Set(), cols = [];
  for (let i = hi + 1; i < lines.length; i++) {
    const c = lines[i].split(",").map((x) => x.trim());
    if (c.length < H.length) continue;
    const q = Number(String(c[iq]).replace(/,/g, ""));
    if (!Number.isFinite(q) || !/^\d+$/.test(String(c[iq]).replace(/,/g, ""))) return null;
    qty += q;
    if (inm >= 0) names.add(c[inm].replace(/^\[[^\]]*\]\s*/, ""));
    if (idt >= 0) dates.add(c[idt]);
    cols.push(String(c[io]).split("/")[0].trim());
  }
  if (!qty) return null;
  let m = doc.body.match(/입고예정일\s*[:：]\s*([\d./-]+)/);
  if (m) dates.add(m[1]);
  if (dates.size !== 1) return null;
  const date = parseDate([...dates][0], Y);
  if (!date) return null;
  let sku = null;
  if (names.size > 1) return null;
  if (names.size === 1) {
    sku = matchProduct(cat, [...names][0], null, { exact: true });
    if (!sku || colorsFit(sku, cols) === false) return null;
  } else {
    // 상품명이 없으면 색상 구성이 똑같은 상품, 여럿이면 그날 들어올 발주가 있는 상품
    const want = [...new Set(cols.map(colorKo))].sort().join("/");
    let cand = Object.keys(SKU_COLORS).filter((k) => cat.ids.has(k) && [...SKU_COLORS[k]].sort().join("/") === want);
    if (cand.length > 1) {
      const near = (s) => (s?.on_order || []).some((o) => o.ship_date && Math.abs(Date.parse(o.ship_date) - Date.parse(date)) <= 3 * 864e5);
      const sm = Object.fromEntries(skus.map((x) => [x.sku_id, x]));
      cand = cand.filter((k) => near(sm[k]));
      if (cand.length > 1) {
        const close = (x) => (x?.on_order || []).some((o) => o.ship_date && Math.abs(Date.parse(o.ship_date) - Date.parse(date)) <= 3 * 864e5 && Math.abs(o.qty - qty) <= 0.15 * qty);
        cand = cand.filter((k) => close(sm[k]));
      }
    }
    if (cand.length !== 1) return null;
    sku = cand[0];
  }
  return { doc_id: doc.id, type: "inbound", sku_id: sku, qty, date };
}

// ---------- 정산 ----------
const CHANNELS = [
  ["offline", ["카드사 매입", "매장 카드", "직영", "플래그십"]],
  ["smartstore", ["스마트스토어", "네이버"]],
  ["musinsa", ["무신사"]],
  ["wconcept", ["W컨셉", "더블유컨셉", "wconcept", "W CONCEPT"]],
  ["own", ["자사몰", "카페24", "PG"]],
  ["kakao", ["카카오"]],
  ["29cm", ["29CM", "29cm"]],
];
function readSettlement(doc) {
  const head = doc.from + " " + doc.body.split("\n")[0];
  const ch = CHANNELS.filter(([, ks]) => ks.some((k) => head.toLowerCase().includes(k.toLowerCase()))).map(([c]) => c);
  if (ch.length !== 1) return null;
  const first = doc.body.split("\n")[0];
  const mm = first.match(/(\d{4})\s*[.년-]\s*(\d{1,2})\s*월?/);
  if (!mm) return null;
  const amts = [...doc.body.matchAll(/(?:정산 예정 금액|지급 기준 금액|정산 금액|정산액|지급 예정 금액|정산 예정액)\s*[:：]\s*([\d,]+)\s*원/g)];
  if (amts.length !== 1) return null;
  const amount = Number(amts[0][1].replace(/,/g, ""));
  if (!amount) return null;
  return { doc_id: doc.id, type: "settlement", channel_id: ch[0], month: `${mm[1]}-${String(+mm[2]).padStart(2, "0")}`, amount };
}

// ---------- 계약 조건 ----------
const won = (s) => {
  s = String(s).replace(/[,\s원]/g, "");
  let m;
  if ((m = s.match(/^(\d+(?:\.\d+)?)억(?:(\d+)만)?$/))) return Math.round(+m[1] * 1e8 + (m[2] ? +m[2] * 1e4 : 0));
  if ((m = s.match(/^(\d+(?:\.\d+)?)만$/))) return Math.round(+m[1] * 1e4);
  if (/^\d+$/.test(s)) return +s;
  return null;
};
function readRate(doc) {
  const lines = doc.body.split(/\r?\n/);
  const out = [];
  // 리오더 회의 경비: 금액 ÷ N회분, 가장 늦은 줄
  const meet = [];
  for (const l of lines) {
    const m = l.match(/리오더 회의\s*(\d+)\s*회분/);
    if (!m) continue;
    const c = l.split(",");
    const date = (l.match(/\d{4}-\d{2}-\d{2}/) || [""])[0];
    const amt = c.map(won).filter((v) => v != null && v >= 10000);
    if (amt.length !== 1) continue;
    meet.push({ date, per: amt[0] / +m[1] });
  }
  if (meet.length) {
    meet.sort((a, b) => a.date.localeCompare(b.date));
    const v = meet[meet.length - 1].per;
    if (Number.isInteger(v)) out.push({ doc_id: doc.id, type: "rate", item: "reorder_meeting", value: v });
  }
  // 검품 인건비: 조당 하루. 인상 메모가 있으면 그 값
  let crew = null, crewDate = "";
  for (const l of lines) {
    if (!/검품/.test(l)) continue;
    const date = (l.match(/\d{4}-\d{2}-\d{2}/) || [""])[0];
    let m = l.match(/1\s*조\s*(?:일당|하루)\s*([\d,]+)\s*원/);
    if (m) { if (date >= crewDate) { crew = +m[1].replace(/,/g, ""); crewDate = date + "~"; } continue; }
    if (!/일당/.test(l)) continue;
    const c = l.split(",");
    const nm = l.match(/(\d+)\s*조분/);
    const n = nm ? +nm[1] : 1;
    const amt = c.map((x) => (/^\s*[\d,]+\s*$/.test(x) ? +x.replace(/[,\s]/g, "") : null)).filter((v) => v != null && v >= 10000);
    if (amt.length !== 1) continue;
    const per = amt[0] / n;
    if (Number.isInteger(per) && date >= crewDate) { crew = per; crewDate = date; }
  }
  if (crew) out.push({ doc_id: doc.id, type: "rate", item: "inspection_crew_day", value: crew });
  return out;
}

// ---------- 납기 ----------
function readLeadtime(doc, cat, baseLt) {
  const fac = factoryOf(doc.from + " " + doc.body);
  const out = [];
  for (const raw of doc.body.split(/\r?\n/)) {
    const l = raw.replace(/^.*?\(\d{1,2}:\d{2}\)\s*[:：]\s*/, "");
    let rel = null, abs = null, m;
    if ((m = l.match(/(?:交期)?比平时多\s*(\d+)\s*天/)) || (m = l.match(/needs\s*(\d+)\s*more days/i)) || (m = l.match(/평소보다\s*(\d+)\s*일\s*더/))) rel = +m[1];
    else if ((m = l.match(/下单到出货要\s*(\d+)\s*天/)) || (m = l.match(/lead ?time\s*(\d+)\s*days/i)) || (m = l.match(/출고까지\s*(\d+)\s*일/)) || (m = l.match(/납기\s*(\d+)\s*일/))) abs = +m[1];
    if (rel == null && abs == null) continue;
    const name = l.slice(0, m.index).replace(/\s*(오더\s*주시면|오더는?|신규\s*오더|new\s*pos?|for new pos?)\s*$/i, "").trim();
    const sku = matchProduct(cat, name, fac, { prefix: true });
    if (!sku) continue;
    let v = abs;
    if (rel != null) { const b = baseLt[sku]; if (!b) continue; v = b + rel; }
    if (v > 0 && v < 400) out.push({ doc_id: doc.id, type: "leadtime", sku_id: sku, leadtime_days: v });
  }
  const seen = new Set();
  return out.filter((r) => (seen.has(r.sku_id) ? false : seen.add(r.sku_id)));
}

// ---------- CS ----------
const DEFECT_MEMO = /(올 ?풀림|실밥|오염|보풀|단추 ?떨어|봉제 ?불량|지퍼 ?불량|구멍|찢어|이염|불량)/;
const SIZE_MEMO = /(기장|어깨|허리|품이|실측|한 치수|사이즈|크게|작게|큼|작음|타이트)/;
export const CS_RECLASSIFY = true;

// 표시(택·상세) vs 실제 납품 사양이 다른 상품 목록. 근거: 물류·CS 김은솔 「CS 재분류 연습 견본」
//   가) 택은 순면, 실제 납품 사양서는 혼방, 손님은 촉감이 다르다 → 접수 코드는 단순 변심이어도 표시≠실제라 「불량」
//   나) 택·실제 모두 순면, 손님은 원하는 촉감이 아니다 → 취향 차이라 단순 변심, CS 기록 안 넣음
//   규칙: 소재가 바뀌었다는 말이나 고객 표현만으로 불량 처리 금지. 상품·컬러·변경 적용 시점(그 날짜 이후 입고분)을 모두 확인한 경우만 불량
// 표의 각 줄은 회사 자료로 확인한 불일치다:
//   ST26FKN006 모헤어 터치 니트 GR(멜란지 그레이): 표시 「모헤어 20% / 아크릴 60% / 나일론 20%」(ERP 옵션 마스터, 시험성적서 KN006 07-28 적합 = 바꾸기 전 로트).
//   닝보 성화가 8/4부터 GR 원사를 모헤어 15% 대체 원사로 바꿈(dept/공장 회신 캡처 모음/공장회신_캡처모음.md, 08-03 「灰色(GR)马海毛纱线缺货」, 08-04 「GR 대체 원사로 갑니다. 모헤어 15」).
//   나머지 시험성적서(KN001~008 혼용률, OT001~004 다운, PT002·SW001 견뢰도)는 모두 표시와 결과가 같아 표에 넣지 않았다.
// switch: 생산에 바뀐 사양이 들어간 날(시즌 달력의 월-일). 그 뒤 처음 들어온 입고(서류함의 패킹리스트로 확인) 이후 접수 건만 해당한다
export const SPEC_MISMATCH = [
  { sku: "ST26FKN006", colors: ["멜란지 그레이"], switch: "08-04", label: "모헤어 20%", actual: "모헤어 15% 대체 원사", source: "공장회신_캡처모음 08-04 닝보 성화" },
];
// 표시-실제 불일치와 이어지는 상담 내용(소재·촉감·색). 사이즈·배송 이야기는 해당하지 않는다
const SPEC_MEMO = /(촉감|소재|혼용|재질|원단|모헤어|택|라벨|색|누렇|다르|까슬|따가|얇)/;
function specDefect(sku, colorText, dateStr, memo, ctx) {
  if (!dateStr || !SPEC_MEMO.test(memo) || SIZE_MEMO.test(memo)) return false;
  for (const m of SPEC_MISMATCH) {
    if (m.sku !== sku) continue;
    const toks = String(colorText).split(/[\s/(),]+/).filter(Boolean);
    const hit = m.colors.some((c) => norm(colorText).includes(norm(c)) || toks.some((t) => colorKo(t) === c));
    if (!hit) continue;
    if (!ctx.Y) continue;
    const sw = `${ctx.Y}-${m.switch}`;
    // 바뀐 사양으로 처음 들어온 날: 서류함 입고 기록 가운데 switch 이후 가장 이른 날. 모르면 판단하지 않는다
    const ins = (ctx.inboundDates?.[sku] || []).filter((d) => d >= sw).sort();
    if (!ins.length) continue;
    if (dateStr >= ins[0]) return true;
  }
  return false;
}
function readCS(doc, cat, ctx = {}) {
  const get = (k) => (doc.body.match(new RegExp(k + "\\s*[:：]\\s*(.*)")) || [])[1]?.trim() ?? "";
  const prod = get("상품"), code = get("사유코드"), memo = get("상담메모");
  const when = (get("접수일시").match(/\d{4}-\d{2}-\d{2}/) || [])[0];
  if (!prod) return null;
  let issue = { 사이즈: "size", 불량: "defect", 배송: "delivery" }[code] ?? null;
  if (!issue && code === "단순 변심") {
    const sku0 = matchProduct(cat, prod, null, { prefix: true });
    if (sku0 && specDefect(sku0, prod, when, memo, ctx)) return { doc_id: doc.id, type: "cs", sku_id: sku0, issue: "defect" };
  }
  if (!issue && code === "단순 변심" && CS_RECLASSIFY) {
    const d = DEFECT_MEMO.test(memo), s = SIZE_MEMO.test(memo);
    if (d && !s) issue = "defect";
    else if (s && !d) issue = "size";
  }
  if (!issue) return null;
  const sku = matchProduct(cat, prod, null, { prefix: true });
  if (!sku) return null;
  return { doc_id: doc.id, type: "cs", sku_id: sku, issue };
}

// 「단순 변심 반품·교환 내역」 모음: 표시-실제 불일치 표에 맞는 줄만 불량으로 넣는다(김은솔 견본 규칙). 나머지 줄은 취향 차이로 보고 넣지 않는다
function readCSList(doc, cat, ctx) {
  const lines = doc.body.split(/\r?\n/);
  const hi = lines.findIndex((l) => /티켓번호,/.test(l) && /상품/.test(l));
  if (hi < 0) return [];
  const H = lines[hi].split(",").map((x) => x.trim());
  const ip = H.indexOf("상품"), id = H.findIndex((h) => /접수일/.test(h)), im = H.findIndex((h) => /메모/.test(h));
  const out = new Map();
  for (const l of lines.slice(hi + 1)) {
    const c = l.split(",").map((x) => x.trim());
    if (c.length < H.length) continue;
    const sku = matchProduct(cat, c[ip], null, { prefix: true });
    const when = ((c[id] || "").match(/\d{4}-\d{2}-\d{2}/) || [])[0];
    if (sku && specDefect(sku, c[ip], when, c[im] || "", ctx)) out.set(sku, { doc_id: doc.id, type: "cs", sku_id: sku, issue: "defect" });
  }
  return [...out.values()];
}

// ---------- 협찬 ----------
const KINDS = [["drama", /드라마/], ["pictorial", /화보|매거진|잡지/], ["airport", /공항|출국|입국/], ["stage", /무대|콘서트|공연|팬미팅|음악방송/], ["broadcast", /방송|예능|TV|라디오|유튜브/]];
function kindOf(text) {
  const ks = KINDS.filter(([, re]) => re.test(text)).map(([k]) => k);
  if (ks.length === 1) return ks[0];
  if (ks.includes("stage") && ks.includes("broadcast") && ks.length === 2 && /음악방송/.test(text)) return "stage";
  return null;
}
function findDates(text, Y) {
  const out = [];
  const re = /(\d{4}\s*[-./년]\s*\d{1,2}\s*[-./월]\s*\d{1,2}\s*일?)|(\d{1,2}\s*월\s*\d{1,2}\s*일)|((?<![\d.])\d{1,2}\s*[./]\s*\d{1,2}(?![\d.]))/g;
  let m;
  while ((m = re.exec(text))) { const d = parseDate(m[0], Y); if (d) out.push(d); }
  return [...new Set(out)];
}
function docKindOf(doc) { return kindOf(doc.subject + "\n" + doc.body); }
function isExposureDoc(doc) {
  return /(협찬|셀럽|착용|노출|공문|PPL)/.test(doc.subject + " " + doc.from + " " + doc.body.slice(0, 200));
}
function readExposure(doc, cat, Y) {
  const lines = doc.body.split(/\r?\n/);
  // 협찬 일정 공유 양식: 「협찬 상품」 「노출일」 「노출처」 칸
  const field = (re) => { const l = lines.find((x) => re.test(x)); return l ? l.replace(/^[^:：]*[:：]\s*/, "").trim() : null; };
  const fProd = field(/^\s*(협찬|착용|노출)\s*상품\s*[:：]/), fDate = field(/^\s*노출\s*(일|일자|날짜)\s*[:：]/), fWhere = field(/^\s*노출\s*(처|형태|매체|장소)\s*[:：]/);
  // 정정 메일: 「바뀐 노출일: 2월 11일 (앞서 보낸 메일에는 2월 4일)」이면 바뀐 값을 쓴다
  const CH = "(?:바뀐|변경된|변경|정정된|정정|새|수정된|수정)";
  const cDate = field(new RegExp("^\\s*" + CH + "\\s*노출\\s*(일|일자|날짜)\\s*[:：]"));
  const cWhere = field(new RegExp("^\\s*" + CH + "\\s*노출\\s*(처|형태|매체|장소)\\s*[:：]"));
  const cProd = field(new RegExp("^\\s*" + CH + "\\s*(협찬|착용|노출)?\\s*상품\\s*[:：]"));
  if (fProd && fDate) {
    const sku = matchProduct(cat, (cProd || fProd).replace(/\(.*?\)/g, ""), null, { prefix: true });
    const ds = cDate ? findDates(cDate.split(/[(（]/)[0], Y) : findDates(fDate, Y);
    const w = cWhere ? cWhere.split(/[(（]/)[0] : fWhere;
    const k = kindOf(w || "") || (w ? null : docKindOf(doc));
    if (sku && ds.length === 1 && k) return [{ doc_id: doc.id, type: "exposure", sku_id: sku, date: ds[0], kind: k }];
    return [];
  }
  const docKind = kindOf(doc.subject + "\n" + doc.body);
  const docDates = findDates(doc.body, Y);
  const out = [];
  for (const l of lines) {
    const t = l.replace(/^\s*[-•*\d.)]+\s*/, "").replace(/^(상품|품목|착용 ?상품|협찬 ?상품|제품)\s*[:：]\s*/, "");
    const sku = matchProduct(cat, t, null, { prefix: true, loose: true });
    if (!sku) continue;
    const k = kindOf(l) || docKind;
    const ds = findDates(l, Y);
    const d = ds.length === 1 ? ds[0] : ds.length === 0 && docDates.length === 1 ? docDates[0] : null;
    if (!k || !d) continue;
    out.push({ doc_id: doc.id, type: "exposure", sku_id: sku, date: d, kind: k });
  }
  const seen = new Map();
  for (const r of out) { const p = seen.get(r.sku_id); if (p && (p.date !== r.date || p.kind !== r.kind)) seen.set(r.sku_id, null); else if (!p && !seen.has(r.sku_id)) seen.set(r.sku_id, r); }
  return [...seen.values()].filter(Boolean);
}

// ---------- 서류 하나 ----------
export function readDoc(doc, ctx) {
  const { cat, Y, baseLt } = ctx;
  const subj = doc.subject + " " + doc.from;
  try {
    if (/정산/.test(subj)) { const r = readSettlement(doc); return r ? [r] : []; }
    if (/(입고예정|입고 예정|ASN)/.test(subj) && !/(패킹|PACKING)/i.test(subj)) { const r = readFulfillment(doc, cat, Y, ctx.skus || []); return r ? [r] : []; }
    if (/(패킹|PACKING|装箱)/i.test(subj) || /(PACKING LIST|装箱单|裝箱單)/i.test(doc.body.slice(0, 200))) { const r = readPackingList(doc, cat, Y); return r ? [r] : []; }
    if (/(지출품의|자금일보|재무|회계)/.test(subj)) return readRate(doc);
    if (/티켓번호,/.test(doc.body) && /(반품|교환|내역)/.test(subj)) return readCSList(doc, cat, ctx);
    if (/상담 티켓/.test(subj) || (/티켓번호/.test(doc.body) && /사유코드/.test(doc.body))) { const r = readCS(doc, cat, ctx); return r ? [r] : []; }
    if (isExposureDoc(doc)) return readExposure(doc, cat, Y);
    if (/(캡처|위챗|카톡|메신저|메일)/.test(subj)) return readLeadtime(doc, cat, baseLt);
  } catch {
    return [];
  }
  return [];
}

// ---------- 셀럽 착용 → 지금 리오더 ----------
function reorderFor(rec, ctx) {
  const { skuMap, round, state, Y } = ctx;
  const s = skuMap[rec.sku_id];
  if (!s || s.scheduled === false || s.recalled) return null;
  const seasonDays = state?.season_days || 120;
  const start = state?.year?.start;
  if (!start) return null;
  const today = addDays(start, round.day);
  const expDay = Math.round((Date.parse(rec.date) - Date.parse(start)) / 864e5);
  const lt = (ctx.ltRec[rec.sku_id] ?? s.factory_leadtime_days ?? 60) + 14; // 공장 일수 + 운송·검품 여유
  const arrive = round.day + lt;
  if (arrive > seasonDays - 21) return null; // 시즌 안에 3주 이상 팔 시간이 없으면 걸지 않는다
  if (expDay + 60 < round.day) return null; // 오래전 노출
  const days7 = Math.max(1, 7 - (s.stockout_days_7d || 0));
  const daily = (s.sold_7d || 0) / days7;
  if (daily <= 0) return null;
  const incoming = (s.on_order || []).reduce((a, o) => a + (o.qty || 0), 0);
  const have = (s.on_hand || 0) + (s.in_inspection || 0) + incoming;
  const sellDays = Math.min(seasonDays - round.day, lt + 21);
  const need = Math.round(daily * sellDays * 1.2 - have);
  if (need <= 0 || need < daily * 7) return null; // 1주 판매도 안 되는 부족분이면 정기 리오더에 맡긴다
  const qty = Math.min(Math.max(need, s.moq || 0), 5000);
  return {
    type: "reorder_now", sku_id: rec.sku_id, value: qty,
    reason: `${rec.doc_id} 셀럽 착용(${rec.kind}, ${rec.date}) 반영. ${today} 기준 하루 ${daily.toFixed(1)}장, 보유+입고예정 ${have}장, 공장 ${lt - 14}일+여유 14일, 판매 ${sellDays}일×1.2 - 보유 = ${need}장 (MOQ ${s.moq})`.slice(0, 300),
  };
}

// 검증에서 손해 난 조치 종류(끔)
const RULES_OFF = new Set((globalThis.process?.env?.FEZE_OFF || "").split(",").filter(Boolean));
export function decide({ round, state, skus, base, inbox, fresh, memory }) {
  const Y = seasonYear(state);
  const cat = buildCatalog(skus);
  const baseLt = {};
  for (const s of base || []) if (s?.sku_id && s.factory_leadtime_days) baseLt[s.sku_id] = s.factory_leadtime_days;
  for (const s of skus) if (!baseLt[s.sku_id] && s.factory_leadtime_days) baseLt[s.sku_id] = s.factory_leadtime_days;
  const ctx = { cat, Y, baseLt, skus };
  // CS 재분류용: 지금까지 온 패킹리스트·입고예정에서 상품별 입고 날짜
  ctx.inboundDates = {};
  for (const doc of inbox?.docs || []) {
    let rs = [];
    try {
      const subj = doc.subject + " " + doc.from;
      if (/(패킹|PACKING|装箱)/i.test(subj) || /(PACKING LIST|装箱单)/i.test(doc.body.slice(0, 200))) { const r = readPackingList(doc, cat, Y); if (r) rs = [r]; }
      else if (/(입고예정|입고 예정|ASN)/.test(subj)) { const r = readFulfillment(doc, cat, Y, skus); if (r) rs = [r]; }
    } catch {}
    for (const r of rs) (ctx.inboundDates[r.sku_id] ||= []).push(r.date);
  }
  const records = [];
  for (const doc of fresh || []) {
    for (const r of readDoc(doc, ctx)) {
      if (r.sku_id && !cat.ids.has(r.sku_id)) continue;
      records.push(r);
    }
  }
  // 상품별 조치: 승인된 것만
  const allowed = new Set((state?.actions || []).map((a) => (typeof a === "string" ? a : a?.key)).filter(Boolean));
  const actions = [];
  const mem = { ...(memory || {}) };
  const done = new Set(mem.reordered || []);
  const ltRec = { ...(mem.lt || {}) };
  for (const r of records) if (r.type === "leadtime") ltRec[r.sku_id] = r.leadtime_days;
  if (allowed.has("reorder_now")) {
    const skuMap = Object.fromEntries(skus.map((s) => [s.sku_id, s]));
    for (const r of records) {
      if (r.type !== "exposure" || done.has(r.sku_id)) continue;
      const a = reorderFor(r, { skuMap, round, state, Y, ltRec });
      if (a) { actions.push(a); done.add(r.sku_id); }
    }
  }
  // ---- 상품별 조치 고도화(정책 levers는 건드리지 않는다: 운영 수칙 docs/runbook.json이 정한다) ----
  // RULES_OFF: 지난 시즌 검증에서 손해 난 규칙을 끈다
  const sent = { ...(mem.sent || {}) }; // "type|sku" → 마지막으로 보낸 값(같은 값을 다시 보내지 않는다)
  const put = (type, sku, value, reason) => {
    if (!allowed.has(type) || RULES_OFF.has(type)) return;
    const k = type + "|" + sku;
    if (actions.some((a) => a.type === type && a.sku_id === sku)) return;
    if (JSON.stringify(sent[k]) === JSON.stringify(value)) return;
    actions.push({ type, sku_id: sku, value, reason: reason.slice(0, 300) });
    sent[k] = value;
  };
  const start = state?.year?.start;
  const seasonDays = state?.season_days || 117;
  const left = Math.max(1, seasonDays - (round?.day || 0));
  const today = start ? addDays(start, round?.day || 0) : null;
  const dailyOf = (s) => (s.sold_7d || 0) / Math.max(1, 7 - (s.stockout_days_7d || 0));
  const sm2 = Object.fromEntries(skus.map((x) => [x.sku_id, x]));
  const exposed = new Map(records.filter((r) => r.type === "exposure").map((r) => [r.sku_id, r]));
  // 1) 셀럽 착용·협찬 상품: 검품 우선 + 기획전 제외 + (재고 3일 치 미만이고 21일 안에 들어올 물량이 있으면) 예약 배송
  for (const [sku, r] of exposed) {
    const s = sm2[sku]; if (!s || s.scheduled === false) continue;
    const d = dailyOf(s), cover = d > 0 ? (s.on_hand || 0) / d : Infinity;
    put("inspect_first", sku, true, `${r.doc_id} 셀럽 착용(${r.kind} ${r.date}): 들어오는 물량 바로 검품`);
    put("promo", sku, 0, `${r.doc_id} 셀럽 착용(${r.kind} ${r.date}): 수요가 몰릴 상품이라 기획전 할인에서 뺌`);
    const soon = (s.on_order || []).filter((o) => today && o.ship_date && (Date.parse(o.ship_date) - Date.parse(today)) / 864e5 <= 21);
    if (cover < 3 && soon.length) put("preorder", sku, true, `${r.doc_id} 셀럽 착용, 재고 ${s.on_hand}장 = ${cover.toFixed(1)}일 치, ${soon[0].ship_date} 입고 ${soon[0].qty}장(21일 이내)`);
  }
  // 2) 납기 지연(leadtime 기록): 들어올 물량이 재고 소진일보다 21일 넘게 늦으면 예약 배송 끔
  for (const r of records.filter((x) => x.type === "leadtime")) {
    const s = sm2[r.sku_id]; if (!s || !today || exposed.has(r.sku_id)) continue;
    const d = dailyOf(s); if (d <= 0) continue;
    const outDay = ((s.on_hand || 0) + (s.in_inspection || 0)) / d;
    const next = (s.on_order || []).map((o) => o.ship_date).filter(Boolean).sort()[0];
    const arrive = next ? (Date.parse(next) - Date.parse(today)) / 864e5 : r.leadtime_days + 12;
    if (arrive - outDay > 21) put("preorder", r.sku_id, false, `${r.doc_id} 납기 ${r.leadtime_days}일로 늦어짐: 재고 ${outDay.toFixed(0)}일 뒤 소진, 입고 ${arrive.toFixed(0)}일 뒤(${(arrive - outDay).toFixed(0)}일 공백 > 21일)`);
  }
  // 3) 재고 과다(재고+검품+들어올 물량 ÷ 하루 판매 > 남은 일수 × 1.5): 기획전 참여 1, 정기 리오더 중단
  if ((round?.day || 0) > 0) for (const s of skus) {
    if (exposed.has(s.sku_id) || s.scheduled === false || !s.launched) continue;
    const d = dailyOf(s); if (d <= 0) continue;
    const stock = (s.on_hand || 0) + (s.in_inspection || 0) + (s.on_order || []).reduce((a, o) => a + (o.qty || 0), 0);
    const days = stock / d;
    if (days > left * 1.5) {
      const why = `재고·입고예정 ${stock}장 ÷ 하루 ${d.toFixed(1)}장 = ${days.toFixed(0)}일 > 남은 ${left}일×1.5`;
      put("promo", s.sku_id, 1, why + ": 기획전 참여로 소진");
      put("reorder_scale", s.sku_id, 0, why + ": 정기 리오더 중단");
    }
  }
  // 4) 검품 대기가 있고 창고 재고 3일 치 미만인 잘 팔리는 상품: 검품 우선
  const ds = skus.map(dailyOf).filter((x) => x > 0).sort((a, b) => b - a);
  const topCut = ds[Math.floor(ds.length / 4)] ?? Infinity;
  for (const s of skus) {
    const d = dailyOf(s);
    if (!(s.in_inspection > 0) || d <= 0 || d < topCut) continue;
    const cover = (s.on_hand || 0) / d;
    if (cover < 3) put("inspect_first", s.sku_id, true, `검품 대기 ${s.in_inspection}장, 창고 ${s.on_hand}장 = ${cover.toFixed(1)}일 치, 하루 ${d.toFixed(1)}장(상위 25%)`);
  }
  mem.sent = sent;
  mem.reordered = [...done];
  mem.lt = ltRec;
  return { records, actions, memory: mem };
}
