const fs=require('fs');
const sharp=require('/Users/hamza/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp');
const dir=__dirname+'/v9_figures';fs.mkdirSync(dir,{recursive:true});
const boxes=[
[20,20,300,100,'Camera and vest evidence',['QR sightings and telemetry'],'#e0f2fe'],
[380,20,300,100,'Identity and zone',['Registered worker and location'],'#e0f2fe'],
[740,20,300,100,'Tracked movement',['Image-space person tracking'],'#e0f2fe'],
[20,250,300,115,'Presence records',['Check-in at first evidence','Check-out at last sighting'],'#ecfdf5'],
[380,250,300,115,'Idle intervals',['Movement below threshold','Configured timeout'],'#ecfdf5'],
[740,250,300,115,'Inactivity alert',['Confirmed by tracking rule','Live clients and notifications'],'#fff7ed'],
[270,500,520,110,'Stored activity and incident records',['Web worker timelines and report attendance','Mobile client shows worker status'],'#eef2ff']];
let s='<svg xmlns="http://www.w3.org/2000/svg" width="1060" height="700" viewBox="0 0 1060 700"><rect width="1060" height="700" fill="white"/><defs><marker id="a" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8" fill="#475569"/></marker></defs>';
for(const [x,y,w,h,title,lines,fill] of boxes){s+=`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="10" fill="${fill}" stroke="#475569" stroke-width="2"/><text x="${x+w/2}" y="${y+30}" text-anchor="middle" font-family="Arial" font-size="20" font-weight="bold">${title}</text>`;lines.forEach((v,i)=>s+=`<text x="${x+w/2}" y="${y+60+i*24}" text-anchor="middle" font-family="Arial" font-size="17">${v}</text>`);}
for(const p of ['M320 70 H380','M680 70 H740','M170 120 V250','M530 120 V250','M890 120 V250','M170 365 V440 H400 V500','M530 365 V500','M890 365 V440 H660 V500']) s+=`<path d="${p}" fill="none" stroke="#475569" stroke-width="2" marker-end="url(#a)"/>`;
s+='<text x="530" y="660" text-anchor="middle" font-family="Arial" font-size="17" fill="#475569">Observed idleness is not proof of a break or distress.</text></svg>';
fs.writeFileSync(dir+'/fig_activity_pipeline.svg',s);
sharp(Buffer.from(s)).png().toFile(dir+'/fig_activity_pipeline.png');
