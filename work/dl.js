const fs=require("fs");
const url="https://www.sz.gov.cn/attachment/1/1573/1573409/12130039.xlsx";
(async()=>{try{
 const r=await fetch(url,{headers:{"User-Agent":"Mozilla/5.0"}});
 console.log("status",r.status);
 const b=Buffer.from(await r.arrayBuffer());
 fs.writeFileSync("work/alevel_2025_1.xlsx",b);
 console.log("bytes",b.length);
}catch(e){console.log("ERR",e.name,e.message,e.cause&&e.cause.message);}})();
