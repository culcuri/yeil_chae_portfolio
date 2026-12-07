import fs from 'fs';
const L=t=>JSON.parse(fs.readFileSync(`${process.env.DATA_DIR||'../company-data'}/data_${t}.json`));
const skus=L('skus'); const S=Object.fromEntries(skus.map(s=>[s.sku_id,s]));
const io=L('inventory_daily_option'), so=L('sales_daily_option'), ad=L('ad_daily'), inv=L('inventory_daily'), sm=L('size_mix'), sales=L('sales_daily');
// option out days and style-days with any option out (10/20~12/4)
const outOpt={}, styAny=new Set(); let optOutDays=0;
for(const r of io){ if(r.on_hand<=0){optOutDays++; styAny.add(r.date+'|'+r.sku_id); outOpt[r.sku_id]=(outOpt[r.sku_id]||0)+1;} }
let adAll=0, adPart=0; const adPartBy={};
for(const a of ad){ if(a.date<'2026-10-20') continue; adAll+=a.spend; if(styAny.has(a.date+'|'+a.sku_id)){adPart+=a.spend; adPartBy[a.sku_id]=(adPartBy[a.sku_id]||0)+a.spend;} }
console.log('option out-days',optOutDays,'style-days w/ some option out',styAny.size);
console.log('ad since 10/20',adAll,'on days with some size/color out',adPart,(adPart/adAll*100).toFixed(1)+'%');
// size mismatch: |order-sales| weighted
const bySku={}; for(const r of sm){(bySku[r.sku_id]??=[]).push(r);}
const mis=[]; for(const [k,rows] of Object.entries(bySku)){ if(rows.length<2) continue; const gap=rows.reduce((a,r)=>a+Math.abs(r.order_ratio-r.sales_ratio_season),0)/2; mis.push([k,S[k]?.name,gap.toFixed(3),rows.map(r=>`${r.size}:o${r.order_ratio}/s${r.sales_ratio_season}/st${r.on_hand_today}`).join(' ')]); }
mis.sort((a,b)=>b[2]-a[2]); console.log('SIZE MISMATCH avg',(mis.reduce((a,m)=>a+ +m[2],0)/mis.length).toFixed(3)); console.log(mis.slice(0,8).map(m=>m.join(' | ')).join('\n'));
// days of cover per core sku: last-7d avg units vs on_hand 12/4 ; reorder ETA = 11/18 + 7(approval) + lead + ~? 
const last=inv.filter(r=>r.date==='2026-12-04'); const L7={}; for(const s of sales){ if(s.date>='2026-11-28') L7[s.sku_id]=(L7[s.sku_id]||0)+s.units/7; }
const re=L('reorders'); const reBy={}; for(const r of re){(reBy[r.sku_id]??=[]).push(r);}
console.log('\nCORE COVER (sku, name, onhand, 7d avg/day, cover days, reorder qty, ETA est (decide+7+lead))');
const rows=[]; for(const r of last){ const s=S[r.sku_id]; if(s?.line!=='core') continue; const v=L7[r.sku_id]||0; const cov=v?r.on_hand/v:999; const rr=(reBy[r.sku_id]||[]).map(x=>{const eta=new Date(new Date(x.decision_date).getTime()+(7+s.factory_leadtime_days)*864e5).toISOString().slice(5,10); return `${x.qty}@${eta}`}).join(','); rows.push([r.sku_id,s.name,r.on_hand,v.toFixed(0),cov.toFixed(0),rr,s.is_bestseller?'BEST':'']); }
rows.sort((a,b)=>a[4]-b[4]); console.log(rows.map(r=>r.join(' | ')).join('\n'));
