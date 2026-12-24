from pathlib import Path
import sys,struct,re,hashlib,shutil,json
r=Path(__file__).resolve().parents[1]
if not __debug__:raise RuntimeError('Execute sem -O para preservar as verificações.')
for folder in ['Edicoes','Patches']:(r/folder).mkdir(exist_ok=True)
bins=list((r/'ROM').glob('*.bin'))
if len(bins)!=1 or not bins[0].with_suffix('.cue').exists():
 raise ValueError('Use apenas o BIN original e o CUE de mesmo nome na pasta ROM.')
src=bins[0]
f=src.open('rb')
def read(l,n):
 f.seek(l*2352)
 return b''.join(f.read(2352)[24:2072] for _ in range((n+2047)//2048))[:n]
files={}
def rec(b,path=''):
 l,n=struct.unpack_from('<I4xI',b,2)
 if not b[25]&2:files[path]=(l,n);return
 data=read(l,n);i=0
 while i<n:
  if not data[i]:i+=2048-i%2048;continue
  a=data[i:i+data[i]];i+=len(a)
  if a[33]>1:rec(a,path+'/'+a[33:33+a[32]].decode().split(';')[0])
rec(read(16,2048)[156:])
def get(k):return read(*files[k])
assert hashlib.sha256(src.read_bytes()).hexdigest()=='63517356be5c695a810fb138a2c6a9050f1d4f0c964e7c6fc389698b9fefb8af'
buffers={k:bytearray(get(k)) for k in ['/SLPM_862.46','/BUGER2.DAT']}
exe,dat=buffers.values()
import unicodedata
# Duas posições livres e glifos raros da fonte original.
glyphs=dict(zip('ÃÇÁÉÍÓÚÊÔÂÕ',[207,148,191,242,245,275,282,292,338,363,375]))
for idx,code in [(148,0x8196)]:
 struct.pack_into('<H',exe,5556+4*idx,code)
def encode(s):
 out=bytearray()
 for c in s.upper():
  if c in glyphs:
   p=5556+4*glyphs[c]
   out.extend(exe[p:p+2][::-1])
  elif c=='￥':out.extend(c.encode('cp932'))
  elif c in '.,':out.extend(('。' if c=='.' else '、').encode('cp932'))
  else:out.extend(('　' if c==' ' else chr(ord(c)+0xfee0)).encode('cp932'))
 return out
for base in [63056,1062912,1317852,2064540,8069864,8591924,23866332,26093900]:
 def pos(i,y):return base+64+(i%21*12+y)*128+i//21*6
 for c,i in glyphs.items():
  j=110+ord(unicodedata.normalize('NFD',c)[0])-65
  lines=[dat[pos(j,y):pos(j,y)+6] for y in range(12)]
  if c=='Ç':lines=lines[:7]+lines[9:]+[bytes.fromhex('000070070000'),bytes.fromhex('000077000000')]
  else:
   marks=['000011110000','000010010000'] if c in 'ÊÔÂ' else ['000110010000','001001100000'] if c in 'ÃÕ' else ['000000110000','000001100000']
   lines=[bytes(7*int(line[n])+112*int(line[n+1]) for n in range(0,12,2)) for line in marks]+lines[1:6]+lines[7:]
  for y,row in enumerate(lines):dat[pos(i,y):pos(i,y)+6]=row
# Página inicial com os códigos dos glifos latinos.
keys=list(range(110,136))+list(range(137,147))+[136,152,150,149]+list(glyphs.values())
for j in range(77):
 struct.pack_into('<i',exe,12920+4*j,keys[j] if j<len(keys) else -1)
# Realocação nas áreas originais, com compartilhamento de sufixos.
pools=[[9096,11188],[61380,61844]]
original=get('/SLPM_862.46')
items=json.loads((r/'Textos/nomes.json').read_text('utf8'))
used={}
for rec in sorted(items,key=lambda x:-len(x['pt'])):
 i=rec['pos'];v=bytes(encode(rec['pt']))+bytes(2)
 assert original[i:original.index(0,i)].decode('cp932')==rec['jp']
 dest=next((p+len(t)-len(v) for t,p in used.items() if t.endswith(v)),None)
 if dest is None:
  pool=next((x for x in pools if x[1]-x[0]>=len(v)),None)
  assert pool,rec
  dest=pool[0];pool[0]+=len(v)
  exe[dest:dest+len(v)]=v;used[v]=dest
 refs=[m.start() for m in re.finditer(re.escape(struct.pack('<I',0x8000f800+i)),original) if m.start()%4==0 and m.start()>540000]
 assert refs,i
 for p in refs:struct.pack_into('<I',exe,p,0x8000f800+dest)
print('Espaço restante',pools)
for rec in json.loads((r/'Textos/ptbr.json').read_text('utf8')):
 i=rec['pos'];d=buffers[rec['arquivo']]
 end=d.index(0,i)
 assert d[i:end].decode('cp932')==rec['jp']
 while (end+1)%4 and d[end+1]==0:end+=1
 value=encode(rec['pt'])
 assert len(value)<=end-i,(i,rec['pt'],(end-i)//2)
 d[i:end]=value.ljust(end-i,bytes(1))
lines=json.loads((r/'Textos/abertura.json').read_text('utf8'))
assert len(lines)==19
for j,line in enumerate(lines):
 pos=17941112+40*j
 value=encode(line)
 assert len(value)<=40,line
 dat[pos:pos+40]=value.ljust(40,bytes(1))
for base,rows in json.loads((r/'Textos/cenarios.json').read_text('utf8')).items():
 for j,line in enumerate(rows):
  pos=int(base)+40*j
  value=encode(line)
  assert dat[pos] and len(value)<=40,line
  dat[pos:pos+40]=value.ljust(40,bytes(1))
for jp,pt in json.loads((r/'Textos/eventos.json').read_text('utf8')).items():
 key=jp.encode('cp932')
 hits=list(re.finditer(re.escape(key)+b'\x00',dat))
 value=encode(pt)
 assert hits and len(value)<=len(key),(jp,pt)
 for m in hits:
  dat[m.start():m.end()-1]=value.ljust(len(key),bytes(1))
 print('Evento',len(hits))
# Falas em registros fixos de 40 bytes (20 caracteres). A chave é a posição
# da primeira ocorrência no BUGER2.DAT; a mesma fala é trocada nas cópias.
def encode_fala(s):
 out=bytearray()
 for part in re.split(r'((?:STR|REG|str)\d\d|\{[okq]\}|\.{2,}|\n|[￥／])',s):
  if not part:continue
  if re.fullmatch(r'(STR|REG|str)\d\d',part) or part in ('\n','￥','／'):out.extend(part.encode('cp932'))
  elif part[0]=='{':out.extend({'o':'ｏ','k':'ｋ','q':'口'}[part[1]].encode('cp932'))
  elif part.startswith('..'):out.extend(('・'*len(part)).encode('cp932'))
  else:out.extend(encode(part.replace('À','A').replace('à','a').replace('　',' ')))
 return out
def letra(d,i):
 return (0x81<=d[i]<=0x9f or 0xe0<=d[i]<=0xea) and d[i+1]>=0x40
def meio_de_frase(d,m):
 # Um registro completo de 20 caracteres pode anteceder outro sem terminador.
 return letra(d,m-2) and letra(d,m-4) and 0 in d[m-40:m]
original_dat=get('/BUGER2.DAT')
trocadas=0
falas=json.loads((r/'Textos/falas.json').read_text('utf8'))
# Registros mais longos primeiro: um trecho curto não pode sobrescrever o meio de uma frase.
for offset,line in sorted(falas.items(),key=lambda f:-len(original_dat[int(f[0]):int(f[0])+40].split(bytes(1))[0])):
 a=int(offset)
 key=original_dat[a:a+40].split(bytes(1))[0]
 value=encode_fala(line)
 assert key and len(value)<=40,(offset,line)
 m=original_dat.find(key)
 hits=0
 while m>=0:
  livre=m%2==0 and not any(original_dat[m+len(key):m+40])
  inicio=not meio_de_frase(original_dat,m)
  if livre and inicio and dat[m:m+40]==original_dat[m:m+40]:
   dat[m:m+40]=value.ljust(40,bytes(1))
   hits+=1
  m=original_dat.find(key,m+2)
 assert hits or dat[a:a+40]!=original_dat[a:a+40],(offset,line)
 trocadas+=hits
print('Registros de fala',trocadas)
# Textos soltos (criação de receitas, descrições, minijogos e avisos).
# A chave é a posição da primeira ocorrência; as cópias iguais também mudam.
soltos=0
for offset,line in json.loads((r/'Textos/dados.json').read_text('utf8')).items():
 a=int(offset)
 key=original_dat[a:original_dat.index(0,a)]
 value=encode_fala(line)
 q=a+len(key)
 while q<len(original_dat) and original_dat[q]==0 and q-a<40:q+=1
 cap=max(len(key),min(q-a-1,40))
 assert key and len(value)<=cap,(offset,line)
 m=original_dat.find(key+bytes(1))
 while m>=0:
  if m%2==a%2 and original_dat[m-1]==0 and dat[m:m+len(key)+1]==key+bytes(1):
   fim=m+max(len(key),len(value))
   if not any(original_dat[m+len(key):fim+1]):
    dat[m:fim]=value.ljust(fim-m,bytes(1));soltos+=1
  m=original_dat.find(key+bytes(1),m+1)
 if dat[a:a+len(key)]==key:
  dat[a:a+max(len(key),len(value))]=value.ljust(max(len(key),len(value)),bytes(1));soltos+=1
print('Textos soltos',soltos)
# Textos do programa principal: trocados no próprio campo, sem mover ponteiros.
programa=0
for offset,line in json.loads((r/'Textos/programa.json').read_text('utf8')).items():
 i=int(offset)
 key=original[i:original.index(0,i)]
 end=i+len(key)
 while (end+1)%4 and original[end+1]==0:end+=1
 if exe[i:i+len(key)]!=key:continue
 value=encode_fala(line)
 assert len(value)<=end-i,(offset,line)
 exe[i:end]=value.ljust(end-i,bytes(1));programa+=1
print('Textos do programa',programa)
# Desenhos com texto: redesenhados a partir da própria imagem do disco.
sys.path.insert(0,str(Path(__file__).resolve().parent)); import graficos
imagens=json.loads((Path(__file__).resolve().parents[1]/'Textos'/'imagens.json').read_text(encoding='utf-8'))
print('Imagens redesenhadas',len(imagens),'cópias',graficos.apply(dat,imagens))
F={};B={};T={}
for i in range(256):
 j=(i<<1)^(0x11d if i&128 else 0)
 F[i]=j;B[i^j]=i
 x=i
 for _ in range(8):x=(x>>1)^(0xd8018001 if x&1 else 0)
 T[i]=x
def ecc(data,m,n,mult,inc):
 out=bytearray(2*m)
 for k in range(m):
  i=(k>>1)*mult+(k&1)
  a=b=0
  for _ in range(n):
   x=data[i];i=(i+inc)%(m*n)
   a=F[a^x];b^=x
  a=B[F[a]^b]
  out[k]=a;out[k+m]=a^b
 return out
def fix(s):
 assert s[15]==2 and not s[18]&32 and s[16:20]==s[20:24]
 v=0
 for x in s[16:2072]:v=(v>>8)^T[(v^x)&255]
 struct.pack_into('<I',s,2072,v)
 head=s[12:16];s[12:16]=bytes(4)
 s[2076:2248]=ecc(s[12:],86,24,2,86)
 s[2248:]=ecc(s[12:],52,43,86,88)
 s[12:16]=head
 return s
dest=r/'Edicoes/Burger-Burger-2-PTBR.bin'
tmp=dest.with_suffix('.tmp')
shutil.copyfile(src,tmp)
changes=[]
with tmp.open('r+b') as f:
 for key,out in buffers.items():
  l,n=files[key]
  for i in range(0,n,2048):
   pos=(l+i//2048)*2352
   f.seek(pos)
   sec=bytearray(f.read(2352))
   part=out[i:i+2048]
   if sec[24:24+len(part)]==part:continue
   sec[24:24+len(part)]=part
   f.seek(pos)
   f.write(fix(sec))
   changes.append(pos)
  assert get(key)==out
tmp.replace(dest)
dest.with_suffix('.cue').write_text(src.with_suffix('.cue').read_text().replace(src.name,dest.name),'ascii')

ppf=bytearray(b'PPF30'+bytes([2])+b'Burger Burger 2 PT-BR SLPM-86246'.ljust(50)+bytes(4))
with src.open('rb') as base,dest.open('rb') as edited:
 for pos in sorted(changes):
  base.seek(pos)
  edited.seek(pos)
  old=base.read(2352)
  new=edited.read(2352)
  assert fix(bytearray(new))==new
  i=0
  while i<2352:
   if old[i]==new[i]:
    i+=1
    continue
   j=i+1
   while j<min(i+255,2352) and old[j:j+12]!=new[j:j+12]:j+=1
   ppf.extend(struct.pack('<QB',pos+i,j-i)+new[i:j])
   i=j
patch=r/'Patches/Burger-Burger-2-PTBR.ppf'
patch.write_bytes(ppf)
test=bytearray(src.read_bytes())
i=60
while i<len(ppf):
 pos,n=struct.unpack_from('<QB',ppf,i)
 i+=9
 test[pos:pos+n]=ppf[i:i+n]
 i+=n
assert test==dest.read_bytes()
print(len(changes),'setores verificados',len(ppf),'bytes PPF')
