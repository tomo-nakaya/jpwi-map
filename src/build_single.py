"""Inline libraries and data into one HTML file. usage: build_single.py INDEX LIB_DIR DATA_DIR OUT"""
import sys,re,json,glob,base64,os
idx,lib,data,out=sys.argv[1:]
R=lambda p:open(p,encoding='utf-8').read()
emb={'stats':json.loads(R(f'{data}/stats.json')),'cities':json.loads(R(f'{data}/cities.json')),'towns':json.loads(R(f'{data}/towns.json')),**{'t_'+k:base64.b64encode(open(f'{data}/{k}.pmtiles','rb').read()).decode() for k in('jpwi','transit','plan','base')}}
for f in glob.glob(f'{data}/lookup/*.json'): emb['l'+os.path.basename(f)[:3]]=json.loads(R(f))
js=lambda s:'<script>'+re.sub(r'\n//# sourceMappingURL=.*','',s).replace('</script','<\\/script')+'</script>'
h=R(idx)
L='<style>'+R(f'{lib}/maplibre-gl.css')+'</style>'+js(R(f'{lib}/maplibre-gl.js'))+js(R(f'{lib}/pmtiles.js'))
h=re.sub(r'<!--LIB-->.*?<!--/LIB-->',lambda m:L,h,flags=re.S)
h=h.replace('<!--DATA-->','<script>window.EMBED='+json.dumps(emb,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')+'</script>')
open(out,'w',encoding='utf-8').write(h);print(len(h)/1e6,'MB')
