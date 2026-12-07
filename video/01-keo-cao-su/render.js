const {chromium}=require('playwright');(async()=>{
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('http://localhost:8765/index.html');await p.waitForFunction('window.ready');
const T=await p.evaluate('TOTAL'),fps=30,only=process.argv[2];
const n=Math.ceil(T*fps);
for(let i=0;i<n;i++){ if(only&&i%Math.round(fps*+only))continue;
 await p.evaluate(t=>renderAt(t),i/fps);
 await p.screenshot({path:`f/${String(i).padStart(5,'0')}.jpg`,quality:90,type:'jpeg'});}
await b.close();})();
