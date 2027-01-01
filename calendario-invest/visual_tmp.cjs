const {chromium}=require('playwright');
const fs=require('fs');
const dir='visual_tmp/';
let dados=JSON.parse(fs.readFileSync(dir+'dados.json'));
const erros=[];
(async()=>{
 const b=await chromium.launch();
 try{
 const p=await b.newPage();
 p.setDefaultTimeout(4000);
 p.on('pageerror',e=>erros.push(e.message));
 await p.route('**/*',r=>{
 const u=new URL(r.request().url()),c=u.pathname.slice(1);
 if(c.startsWith('static/'))return r.fulfill({path:c});
 if(c.startsWith('api/')){
 if(c.endsWith('/selecionar'))dados.meta_ativa=dados.metas.find(x=>x.id===c.split('/')[2]);
 return r.fulfill({json:dados});
 }
 if(c.startsWith('tutorial/'))return r.fulfill({path:'docs/VIDEO-TUTORIAL/capturas/'+c.split('/').pop()});
 if(!fs.existsSync(dir+(c||'inicio')+'.html'))return r.fulfill({status:404,body:''});
 return r.fulfill({path:dir+(c||'inicio')+'.html'});
 });
 async function ir(nome,width,tema='claro'){
 await p.setViewportSize({width,height:width<500?864:940});
 await p.goto('http://localhost/'+nome,{waitUntil:'domcontentloaded'});
 await p.evaluate(t=>{localStorage.setItem('calendario-tema',t);dispatchEvent(new Event('pageshow'))},tema);
 await p.evaluate(async()=>{await document.fonts.ready;await Promise.all([...document.images].filter(x=>x.loading!=='lazy'&&x.getAttribute('src')).map(el=>el.decode().catch(()=>{})))});
 if(['admin','painel','simular'].includes(nome))await p.locator('#depositGrid button').first().waitFor({state:'attached'});
 }
 async function foto(nome,w){
 const overflow=await p.evaluate(()=>[document.documentElement.scrollWidth-innerWidth,...Array.from(document.querySelectorAll('button:not([hidden]),.indicadores strong,.guardado strong')).filter(el=>el.scrollWidth>el.clientWidth+3&&el.clientWidth).map(el=>el.outerHTML.slice(0,65))]);
 if(overflow[0]>0||overflow.length>1)console.log(nome,w,overflow.slice(0,3));
 await p.screenshot({path:dir+nome+'-'+w+'.png',fullPage:true,animations:'disabled'});
 }

const assert=require('node:assert/strict');
const dest='docs/VIDEO-TUTORIAL/capturas/';
const lista=fs.readdirSync(dest).filter(f=>f.endsWith('.png')).sort();
const capturas=dir+'tutorial/';
fs.mkdirSync(capturas,{recursive:true});
const salvar=async numero=>{
 await p.evaluate(()=>document.fonts.ready);
 await p.mouse.move(0,0);
 await p.screenshot({path:capturas+lista[numero-1],animations:'disabled'});
};
const tipo=async(num)=>{await p.keyboard.press('Escape');await p.waitForTimeout(110);};
await ir('entrar',1366);await salvar(1);
await ir('cadastro',1366);await p.fill('[name=nome]','Conta de exemplo');await p.fill('[name=email]','exemplo@example.org');await salvar(2);
let original=structuredClone(dados);
const primeira=structuredClone(dados.meta_ativa);
primeira.nome='Minha primeira meta';
primeira.categoria='';
primeira.depositos={};
primeira.total=0;
primeira.restante=primeira.meta;
primeira.concluido=0;
primeira.situacao='Não iniciada';
dados={meta_ativa:primeira,metas:[primeira],bancos:[]};
await ir('painel',1366);
await p.waitForSelector('#emptyBanks');
await salvar(3);
dados.bancos=structuredClone(original.bancos);dados.bancos[0].nome='Banco da Meta';
await ir('painel',1366);
await p.click('#manageBanks');await p.waitForSelector('#banksModal[open]');await salvar(4);
await tipo();
await p.click('#newGoal');
await p.fill('#goalName','Minha reserva de tranquilidade');
await p.fill('#goalValue','3600');
await p.locator('#categoriaMeta').selectOption({index:7});
await salvar(5);await tipo();
const meta={...primeira,id:'meta_54',nome:'Minha reserva de tranquilidade',meta:3600,restante:3600,quantidade:85,categoria:await p.locator('#categoriaMeta').inputValue(),situacao:'Não iniciada'};
dados.metas=[primeira,meta];dados.meta_ativa=meta;
await ir('painel',1366);
await salvar(6);
await p.locator('.deposit[data-numero="1"]').click();
await p.waitForSelector('#depositModal[open]');
await p.selectOption('#banco',{index:1});
await p.fill('#data','2026-12-31');
await p.locator('#data').blur();await salvar(7);
await tipo();
Object.assign(meta,{situacao:'Em andamento',total:1,restante:3599,concluido:1,depositos:{'1':{valor:1,metodo:'Pix',data:'2026-12-31',banco_id:dados.bancos[0].id,banco:dados.bancos[0].nome}}});
await ir('painel',1366);await salvar(8);
dados=original;
await ir('admin',320);await foto('admin',320);
await ir('inicio',320);await foto('inicio',320);
await ir('simular',320);await foto('simular',320);
await ir('despesas',390);await foto('despesas',390);
await ir('painel',390,'escuro');await foto('escuro',390);
await ir('cadastro',1280);await foto('cadastro',1280);
for(const [n,w,t] of [['inicio',1280,'claro'],['inicio',390,'claro'],['entrar',390,'claro'],['simular',390,'claro'],['admin',390,'claro'],['painel',1280,'claro'],['painel',390,'claro'],['despesas',1280,'claro'],['usuarios',390,'claro'],['usuarios',1280,'claro']]){
 await ir(n,w,t);await foto(n,w);
}
await ir('inicio',1280);
await p.evaluate(async()=>{const form=document.querySelector('.tutorial-grade'); const escopo=document.querySelector('.topbar'); const elts=[...document.querySelectorAll('.inicio-destaque,.inicio-cta,.marca-invest,.tutorial-topo h2,.tutorial-cartao-titulo')]; console.log(getComputedStyle(escopo).display)});
await ir('painel',390);
await p.click('#alternarMetas');await foto('minhas-metas',390);
await ir('painel',1280);
await p.locator('.deposit[data-numero="2"]').click();
await p.waitForSelector('#depositModal[open]');await p.fill('#data','2026-12-31');await p.locator('#data').blur();
await foto('deposito',1280);

console.log('concluido',erros,lista.length);
}finally{await b.close()}
})();