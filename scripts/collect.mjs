// Normalize Markdown bundles, preserve Hugo-era URLs and optimize only published media.
import {readdirSync,readFileSync,writeFileSync,mkdirSync,cpSync,existsSync,rmSync} from 'node:fs';
import {join,dirname,basename,relative} from 'node:path';
import yaml from 'yaml';
import sharp from 'sharp';

const out='generated/static', origin='https://www.takatohorii.jp';
const read=p=>readFileSync(p,'utf8');
const save=(p,v)=>{mkdirSync(dirname(p),{recursive:true});writeFileSync(p,v)};
const esc=t=>t.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
const slug=t=>t.trim().toLowerCase().normalize('NFD').replace(/\p{Mn}/gu,'').replace(/\s+/g,'-').replace(/[^\p{L}\p{M}\p{N}_-]/gu,'');
const lib=JSON.parse(read('data/library.json'));
const alt=yaml.parse(read('data/figure_alt.yaml'));
const me=yaml.parse(read('data/authors/me.yaml'));
const bios={ja:me,en:{...me,...yaml.parse(read('data/en/authors/me.yaml'))}};
const paths={}, redirects={ja:''};
const today=new Date().toISOString().slice(0,10);
const articles={};
rmSync(out,{recursive:true,force:true});
cpSync('static',out,{recursive:true});
cpSync('assets/horii/mark.svg',out+'/mark.svg');
async function image(source,target,width){
  const path=out+'/'+target+'.webp';
  mkdirSync(dirname(path),{recursive:true});
  const size=await sharp(source).rotate().resize({width,withoutEnlargement:true}).webp({quality:86}).toFile(path);
  return {url:'/'+target+'.webp',width:size.width,height:size.height};
}
const portrait=await image('assets/media/authors/me.jpg','profile',420);
const pictures={
  seated:await image('assets/horii/seated.jpg','seated',1360),
  'lip-llm':await image('assets/horii/lip-llm.png','lip-llm',860),
  landscape:await image('generated/content/ja/blog/cobeha-emotion-embodied-predictive-processing/featured.jpg','emotion',1280)
};
const xml=(name,rows)=>'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>'+esc(name)+'</title><link>'+origin+'/</link><description>'+esc(name)+'</description>'+rows.map(a=>'<item><title>'+esc(a.title)+'</title><link>'+origin+a.href+'</link><guid>'+origin+a.href+'</guid></item>').join('')+'</channel></rss>';
for(const lang of ['ja','en']){
  const ja=lang==='ja', prefix=ja?'':'en/',root='generated/content/'+lang;
  const rows=[], tags=new Map(), entries=lib[lang];
  const order=(a,b)=>(b.date||'').localeCompare(a.date||'')||a.title.localeCompare(b.title,lang);
  for(const filename of readdirSync(root,{recursive:true}).filter(x=>x.endsWith('.md')).sort()){
    const file=join(root,filename);
    const match=read(file).match(/^---\n([\s\S]*?)\n---\s*(?:\n|$)([\s\S]*)/);
    if(!match)throw Error('Front matter: '+file);
    const meta=yaml.parse(match[1],{uniqueKeys:true});
    if(meta.draft||meta.build?.render==='never'||String(meta.publishDate||meta.date||'').slice(0,10)>today)continue;
    const path=filename.replace(/(^|\/)_?index\.md$/,'').replace(/\.md$/,'');
    const section=path.split('/')[0],id=basename(path),page=!!path.includes('/');
    const href='/'+prefix+(path?path+'/':'');
    const article={...meta,tagLinks:(meta.tags||[]).map(t=>({name:t,path:'/'+prefix+'tags/'+slug(t)+'/'})),date:String(meta.date||'').slice(0,10),lang,section,id,page,path,href,body:match[2],tags:meta.tags||[]};
    if(page){
      const photo=readdirSync(dirname(file)).find(n=>/^featured\.(png|jpe?g|webp)$/i.test(n));
      if(photo){
        const dest=prefix+path+'/featured';
        article.image=await image(join(dirname(file),photo),dest,1408);
        article.image.alt=meta.image_alt||alt[id]?.[lang]||meta.title;
        // Preserve original resource paths already linked by third parties.
        cpSync(join(dirname(file),photo),out+href+photo);
      }
      for(const tag of article.tags){
        const name=slug(tag);
        if(!tags.has(name))tags.set(name,{name,tag,keys:[]});
        tags.get(name).keys.push(path);
      }
    }
    rows.push(article);
  }
  rows.sort(order);
  const byKey=Object.fromEntries(rows.map(a=>[a.path,a]));
  articles[lang]=byKey;
  function add(path,props){
    const key=(prefix+path).replace(/\/$/,'');
    if(Object.hasOwn(paths,key))throw Error('Duplicate URL '+key);
    paths[key]={...props,lang};
  }
  function pages(path,keys,title){
    const size=10, links=Array.from({length:Math.max(1,Math.ceil(keys.length/size))},(_,i)=>path+(i?'/page/'+(i+1):''));
    for(const [i,link] of links.entries())add(link,{key:path,title,keys:keys.slice(i*size,(i+1)*size),links});
    redirects[prefix+path+'/page/1']=prefix+path;
  }
  const regular=k=>rows.filter(a=>a.page&&a.section===k);
  for(const a of rows){
    if(['blog','completed-projects','events'].includes(a.path))pages(a.path,regular(a.path).map(x=>x.path),a.title);
    else add(a.path,{key:a.path});
  }
  for(const {name,tag,keys} of tags.values())pages('tags/'+name,keys,tag);
  const tagList=[...tags.values()].sort((a,b)=>a.tag.localeCompare(b.tag,lang));
  add('tags',{key:'tags',title:ja?'タグ':'Tags',terms:tagList});
  const pub=regular('publications');
  pages('publication_types/article-journal',pub.map(a=>a.path),ja?'学術雑誌論文':'Journal articles');
  add('publication_types',{key:'publication_types',title:ja?'論文種別':'Publication types',terms:[{name:'article-journal',tag:ja?'学術雑誌論文':'Journal articles',keys:pub}]});
  const search=rows.map(a=>({url:a.href,title:a.title,section:a.section,text:[
    a.summary,a.abstract,a.lead,a.paper_authors?.join(' '),a.tags.join(' '),a.body,
    ...(a.sections||[]).map(s=>(s.content?.text||'')+' '+(s.content?.title||'')),
    ...(a.funding||[]).map(f=>f.title),a.path==='publications'?entries.search:'',a.path==='experience'?bios[lang].bio:''
  ].join(' ')}));
  save(out+'/'+prefix+'index.json',JSON.stringify(search));
  save(out+'/'+prefix+'index.xml',xml(bios[lang].name.display,regular('blog')));
  for(const a of rows.filter(a=>!a.page&&a.path))save(out+a.href+'index.xml',xml(a.title,regular(a.path)));
  save(out+'/'+prefix+'sitemap.xml','<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+rows.map(a=>'<url><loc>'+origin+encodeURI(a.href)+'</loc></url>').join('')+'</urlset>');
  if(ja)cpSync(out+'/sitemap.xml',out+'/ja/sitemap.xml');
}
for(const [from,to] of Object.entries(redirects)){
  const url='/'+(to?encodeURI(to)+'/':'');
  save(out+'/'+from+'/index.html','<!doctype html><html lang="'+(from.startsWith('en/')?'en':'ja')+'"><head><meta charset="utf-8"><title>Takato Horii</title><meta http-equiv="refresh" content="0; url='+url+'"><link rel="canonical" href="'+origin+url+'"></head><body><a href="'+url+'">Takato Horii</a></body></html>');
}
save(out+'/sitemap.xml','<?xml version="1.0" encoding="UTF-8"?><sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+['ja','en'].map(l=>'<sitemap><loc>'+origin+'/'+l+'/sitemap.xml</loc></sitemap>').join('')+'</sitemapindex>');
save(out+'/robots.txt','User-agent: *\nAllow: /\nSitemap: '+origin+'/sitemap.xml\n');
save('generated/site.json',JSON.stringify({paths,articles,bios,pictures,portrait}));
console.log(Object.keys(paths).length+' routes + '+Object.keys(redirects).length+' redirects');
