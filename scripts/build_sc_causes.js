// South Carolina official resident-data tables. Each tuple is code, cause, <1 day, 1–6 days, 7–27 days.
const fs = require('node:fs');
const raw = {
  2022: {
    source:'https://dph.sc.gov/sites/scdph/files/Library/CR-012142-2022.pdf#page=22',
    totals:[130,59,67], rows:[
      ['Q00–Q99','先天畸形及染色體異常',21,19,16],['P07','短孕期及低出生體重',57,5,1],
      ['V01–X59,Y85–Y86','意外事故',0,2,4],['R95','嬰兒猝死症候群',0,1,0],
      ['P01','母體妊娠併發症影響新生兒',16,2,2],['P36','新生兒細菌性敗血症',2,2,9],
      ['P20–P21','子宮內缺氧及出生窒息',2,5,4],['P02','胎盤、臍帶及胎膜併發症',8,1,1],
      ['P22','新生兒呼吸窘迫',2,5,1],['P28.0–P28.1','肺不張',3,2,2],
      ['P77','新生兒壞死性腸炎',0,1,5],['OTHER','其他死因',19,14,22]
    ]
  },
  2023: {
    source:'https://dph.sc.gov/sites/scdph/files/2025-11/VMS-2023.pdf#page=117',
    totals:[123,75,56], rows:[
      ['P07','短孕期及低出生體重',54,10,2],['Q00–Q99','先天畸形及染色體異常',12,15,13],
      ['R95','嬰兒猝死症候群',0,2,3],['V01–X59,Y85–Y86','意外事故',0,1,3],
      ['P01','母體妊娠併發症影響新生兒',18,3,1],['P36','新生兒細菌性敗血症',0,8,10],
      ['I00–I99','循環系統疾病',0,0,1],['P02','胎盤、臍帶及胎膜併發症',7,3,1],
      ['P28.0–P28.1','肺不張',4,3,2],['X85–Y09,Y87.1','他人加害（殺人）',0,0,1],
      ['OTHER','其他死因',28,30,19]
    ]
  },
  2024: {
    source:'https://dph.sc.gov/sites/scdph/files/2026-08/VMS_2024.pdf#page=117',
    totals:[135,88,65], rows:[
      ['Q00–Q99','先天畸形及染色體異常',25,20,15],['P07','短孕期及低出生體重',50,9,2],
      ['V01–X59,Y85–Y86','意外事故',0,1,7],['R95','嬰兒猝死症候群',0,1,3],
      ['P01','母體妊娠併發症影響新生兒',21,3,0],['P02','胎盤、臍帶及胎膜併發症',10,3,2],
      ['P36','新生兒細菌性敗血症',2,3,9],['P22','新生兒呼吸窘迫',5,4,3],
      ['I00–I99','循環系統疾病',0,0,2],['P20–P21','子宮內缺氧及出生窒息',2,6,1],
      ['P28.0–P28.1','肺不張',6,3,0],['OTHER','其他死因',14,35,21]
    ]
  }
};
const years = {};
for (const [year, data] of Object.entries(raw)) {
  years[year] = {
    status:'ok', source_kind:'SC_DPH', source:data.source,
    source_note:`南卡羅來納州 ${year} 年居民死亡登記；來源以母親居住地統計，依該年嬰兒主要死因分組。0–27 天數值由各日齡欄加總，其他死因為合併類別。`,
    age_note:'資料列出未滿 1 天、1–6 天及 7–27 天；不能將 7–27 天推算為三個每週區間。',
    source_links:[{title:'南卡羅來納州官方報告：嬰兒死因與死亡日齡表',url:data.source}],
    age_totals:data.totals,
    age_rows:data.totals.map((value,i)=>({cause:['出生當天','出生後 1–6 天','出生後 7–27 天'][i],value})),
    rows:data.rows.map(([code,cause,a,b,c])=>({code,cause,age_values:[a,b,c],value:a+b+c,age:`當天：${a}；1–6 天：${b}；7–27 天：${c}`,low:null,high:null}))
  };
}
const path = 'static/provincial-causes.json';
const existing = fs.existsSync(path) ? JSON.parse(fs.readFileSync(path, 'utf8')) : {};
existing.USA ||= {};
existing.USA['US-SC'] = years;
fs.writeFileSync(path,JSON.stringify(existing,null,2));
