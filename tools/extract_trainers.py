"""Version-specific extraction of Quetzal Alpha9v1's main trainer table.
Run: python extract_trainers.py ROM.gba site/data
"""
import sys,json,struct,re,hashlib
from pathlib import Path
rom=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True);b=rom.read_bytes()
chars={0:' ',0xab:'!',0xac:'?',0xad:'.',0xae:'-',0xb4:"'",0xb8:',',0xef:'♂',0xf5:'♀',0xff:'$'};chars.update({0xa1+i:str(i)for i in range(10)});chars.update({0xbb+i:chr(65+i)for i in range(26)});chars.update({0xd5+i:chr(97+i)for i in range(26)});chars[0x1b]='é';chars[0x2d]='&';chars[0xf0]=':'
def dec(x):return ''.join(chars.get(c,f'<{c:02x}>')for c in x).split('$')[0]
def u16(p):return struct.unpack_from('<H',b,p)[0]
def u32(p):return struct.unpack_from('<I',b,p)[0]
BASE=0x5107fc;COUNT=974
species=json.loads((out/'species.json').read_text());moves=json.loads((out/'moves.json').read_text());level=json.loads((out/'level_up_moves.json').read_text())
def item(id):return 'None' if not id else dec(b[0x11efdc4+20*id:0x11efdc4+20*(id+1)])
NATURES='Hardy Lonely Brave Adamant Naughty Bold Docile Relaxed Impish Lax Timid Hasty Serious Jolly Naive Modest Mild Quiet Bashful Rash Calm Gentle Sassy Careful Quirky'.split()
leaders=['ROXANNE','BRAWLY','WATTSON','FLANNERY','NORMAN','WINONA','TATE&LIZA','JUAN']
groupinfo=json.loads(Path(__file__).with_name('gym_associations.json').read_text())
gymids={i:int(g['id'])-1 for g in groupinfo for i in g['trainer_ids']}
# Validated script-command references to each trainer ID, retaining offsets as evidence.
refs={}
for i in range(1,COUNT):
 needle=struct.pack('<H',i);start=0;arr=[]
 while True:
  pos=b.find(needle,start);start=pos+1
  if pos<0:break
  o=pos-2
  if o>=0 and b[o]==0x5c and b[o+1]<=12 and o+14<len(b):
   p1=u32(o+6)-0x8000000;p2=u32(o+10)-0x8000000
   if 0<=p1<len(b) and 0<=p2<len(b):arr.append(hex(o))
 refs[i]=arr
trainers=[];stats={};parties={}
for i in range(1,COUNT):
 o=BASE+i*32;p=u32(o+4)-0x8000000;count=b[o+31];flags=b[o+30];kind=flags>>1;stride={0:8,1:16,2:8,3:16,4:28}.get(kind)
 assert stride and 1<=count<=6,(i,count,flags)
 assert 0<=p<=len(b)-stride*count,(i,hex(p))
 name=dec(b[o+19:o+30]);klass=b[o+16];party=[]
 for j in range(count):
  q=p+j*stride
  if kind==4:
   lv=b[q+8];sid=u16(q+10);mid=[u16(q+18+k*2)for k in range(4)];it=u16(q+14);iv=u16(q);nature=b[q+12];ability=b[q+13];evs=list(b[q+2:q+8]);gimmick=b[q+16]
  else:
   lv=b[q+2];sid=u16(q+4);iv=u16(q);it=u16(q+6)if kind in (2,3)else 0;nature=ability=evs=gimmick=None
   mid=[u16(q+(8 if kind==3 else 6)+k*2)for k in range(4)]if kind in(1,3)else []
  assert 1<=lv<=100 and 0<sid<len(species),(i,j,lv,sid)
  assert all(0<=m<len(moves)for m in mid),(i,j,mid)
  inferred=not mid
  if inferred:
   for m,l in level.get(str(sid),[]):
    if m and l<=lv and m not in mid:mid.append(m)
   mid=mid[-4:]
  mon={'slot':j+1,'species_id':sid,'level':lv,'moves':[m for m in mid if m],'move_source':'Inferred from level-up table' if inferred else 'Explicit trainer moves','held_item_id':it,'held_item':item(it),'iv_parameter':iv,'fixed_iv':iv*31//255,'nature':NATURES[nature]if nature is not None and nature<25 else None,'nature_raw':nature,'ability_slot_raw':ability,'evs_hp_atk_def_spe_spa_spd':evs,'gimmick_raw':gimmick,'rom_offset':hex(q)}
  party.append(mon)
 t={'id':i,'name':name,'class_id':klass,'class_name':dec(b[0x510404+klass*13:0x510404+(klass+1)*13]),'party_flags':flags,'double_battle':bool(flags&1),'ai_flags':u32(o),'trainer_items':[{'id':u16(o+8+k*2),'name':item(u16(o+8+k*2))}for k in range(4)if u16(o+8+k*2)],'rom_offset':hex(o),'party_offset':hex(p),'party':party,'script_refs':refs[i]}
 if i in gymids:t['gym']=str(gymids[i]+1);t['role']='Leader'if i==265+gymids[i]else'Gym trainer';t['variant']='Normal team record' if t['role']=='Leader'else'Gym trainer record'
 elif name in leaders:
  z=leaders.index(name);t['gym']=str(z+1);t['role']='Leader'
  if i==961+z:t['variant']='Alternate six-member team';t['variant_note']='Likely Hard gym teams; runtime setting-to-record selection remains unverified.'
  elif i in range(770+z*4,774+z*4):t['variant']='Higher-level variant '+str(i-(770+z*4)+1);t['variant_note']='Higher-level/rematch records; unlock conditions unverified.'
  else:t['variant']='Other leader record'
 trainers.append(t);stats[flags]=stats.get(flags,0)+1;parties[(p,count,stride)]=1
assert [x['level']for x in trainers[264]['party']]==[12,12,15]
assert [x['species_id']for x in trainers[264]['party']]==[960,1298,142]
assert [x['level']for x in trainers[265]['party']]==[16,16,19]
assert len(trainers[960]['party'])==6
for g in groupinfo:
 for i in g['trainer_ids']:
  t=trainers[i-1]
  assert t['script_refs'],('Missing battle script reference',g['name'],i,t['name'])
  assert t['name']==g['name'].replace(' & ','&')if i==g['normal_id']else True
metadata={'version':'Alpha9v1','rom_sha256':hashlib.sha256(b).hexdigest(),'trainer_table_offset':hex(BASE),'record_size':32,'records':len(trainers),'party_formats':stats,'scope':'Main Hoenn trainer table, IDs 1–973. Includes story, gym, rematch and other main-table records. Separate extended trainer banks, Frontier-generated parties and multiplayer parties are outside this extraction.','format_evidence':['Gym scripts select normal/alternate leader records through specialvar 0x29e (handler at 0x29261c); gym-team label linkage remains provisional.','Trainer getter at 0x2a1ce0 indexes table at 0x5107fc with stride 32.','Party dispatch at 0x40224 uses flags >> 1 and 8/16/28-byte entries.','Custom party decoder at 0x40db8 reads level +8, species +10, nature +12, ability selector +13, item +14, raw gimmick +16, moves +18.','Difficulty name selector at 0x263c08 maps values 0–4 to Very Easy, Easy, Normal, Hard, Very Hard.','Level adjustment at 0x2633a8 returns stored level for Normal; Very Easy subtracts floor(level/10)+1, Hard adds floor(level/10)+1, Very Hard adds floor(level/4)+1, clamped to 1–100; other scaling paths can override.','Item and move handling at 0x2635c4 / 0x2636b0 can alter stored items or moves according to settings.'],'limitations':['These are stored records, not a save-state prediction. Randomization, scaling, difficulty and battle settings can modify them.','Normal/alternate leader team selection remains provisional until verified in-game or through its selection routine.','Species forms use the existing Pokédex labels and ROM IDs.','No ability names are inferred from an unverified ability selector.','Trainer records without explicit moves show a labeled level-up approximation; runtime may differ.','Held items and trainer bag items are stored values, not guaranteed active battle items.','Custom IVs use the observed standard conversion floor(parameter*31/255); runtime difficulty can override.','Raw gimmick and ability-selector bytes are retained without assigning unverified meanings.'],'gym_mapping_sources':['https://github.com/pret/pokeemerald/tree/master/data/maps','https://github.com/pret/pokeemerald/blob/master/include/constants/opponents.h'],'validation':{'all_records_valid':True,'all_gym_trainer_script_refs_valid':True,'roxanne_normal_levels':[12,12,15],'brawly_normal_levels':[16,16,19]}}
(out/'trainers.json').write_text(json.dumps({'metadata':metadata,'gyms':groupinfo,'trainers':trainers},ensure_ascii=False,separators=(',',':'))+'\n')
print(json.dumps({'records':len(trainers),'mons':sum(len(t['party'])for t in trainers),'gym_records':sum('gym'in t for t in trainers),'gym_trainers':sum(t.get('role')=='Gym trainer'for t in trainers),'formats':stats,'gyms':[(g['name'],[(i,trainers[i-1]['name'])for i in g['trainer_ids']])for g in groupinfo]}))
