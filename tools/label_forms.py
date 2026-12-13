import csv,json,re,unicodedata,collections,hashlib,sys,urllib.request
from pathlib import Path
r=Path(sys.argv[1]);site=Path(sys.argv[2])if len(sys.argv)>2 else Path(__file__).resolve().parents[1];r.mkdir(parents=True,exist_ok=True)
COMMIT='5787c890a4d0650e4c624bf1d17e5e7286b4500c'
FILES=['pokemon.csv','pokemon_stats.csv','pokemon_types.csv','types.csv','pokemon_species.csv','pokemon_forms.csv','pokemon_form_names.csv','pokemon_species_names.csv','pokemon_form_types.csv']
for name in FILES:
 if not (r/name).exists():(r/name).write_bytes(urllib.request.urlopen('https://raw.githubusercontent.com/PokeAPI/pokeapi/'+COMMIT+'/data/v2/csv/'+name,timeout=30).read())
S=json.loads((site/'data/species.json').read_text())
def read(f):return list(csv.DictReader((r/f).open()))
def norm(s):
 s=s.replace('♀','f').replace('♂','m');s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower();return re.sub('[^a-z0-9]','',s)
eng={int(p['pokemon_species_id']):p['name']for p in read('pokemon_species_names.csv')if p['local_language_id']=='9'}
types={int(p['id']):p['identifier'].title()for p in read('types.csv')}
P={int(p['id']):p for p in read('pokemon.csv')};stats=collections.defaultdict(dict);pt=collections.defaultdict(dict);ft=collections.defaultdict(dict)
for p in read('pokemon_stats.csv'):stats[int(p['pokemon_id'])][int(p['stat_id'])]=int(p['base_stat'])
for p in read('pokemon_types.csv'):pt[int(p['pokemon_id'])][int(p['slot'])]=types[int(p['type_id'])]
for p in read('pokemon_form_types.csv'):ft[int(p['pokemon_form_id'])][int(p['slot'])]=types[int(p['type_id'])]
labels={int(p['pokemon_form_id']):p for p in read('pokemon_form_names.csv')if p['local_language_id']=='9'}
index=collections.defaultdict(list)
for f in read('pokemon_forms.csv'):
 fid=int(f['id']);pid=int(f['pokemon_id']);spid=int(P[pid]['species_id']);st=tuple(stats[pid].get(i)for i in range(1,7));typ=tuple(sorted(set((ft[fid]or pt[pid]).values())))
 label=labels.get(fid,{}).get('pokemon_name')or eng.get(spid,'')
 # A form-specific identifier without a localized label is unsafe to rename automatically.
 if f['form_identifier'] and not labels.get(fid,{}).get('pokemon_name'):continue
 index[(norm(eng.get(spid,'')),st,typ)].append({'label':label,'pokemon_id':pid,'form_id':fid,'species_id':spid,'form_identifier':f['form_identifier'],'is_default':f['is_default']=='1','pokemon_is_default':P[pid]['is_default']=='1','is_mega':f['is_mega']=='1'})
changes=[];resolved=[];unresolved=[]
for s in S:
 if not s['species_id']or not s['hp']:continue
 st=tuple(s[k]for k in ['hp','attack','defense','sp_attack','sp_defense','speed']);typ=tuple(sorted(set([s['type1'],s['type2']])));c=index.get((norm(s['name']),st,typ),[]);distinct={x['label']for x in c};label=None;basis=None;coarse=False;default=[]
 if len(distinct)==1:
  label=next(iter(distinct));basis='Exact species-name, six-stat and type-set match; unique form label'
 elif s['species_id']<=898:
  default=[x for x in c if x['species_id']==s['species_id']and x['pokemon_is_default']and x['is_default']]
  if default:label=s['name'];basis='Original national-index base slot matches the default form; cosmetics remain unspecified'
 if not label and c:
  regions={'alola':'Alolan','galar':'Galarian','hisui':'Hisuian','paldea':'Paldean'}
  for identifier,prefix in regions.items():
   if any(identifier in x['form_identifier']for x in c)and all(identifier in x['form_identifier']or 'totem'in x['form_identifier']for x in c):
    label=prefix+' '+s['name']+f" [ROM {s['species_id']}]";basis='Exact species/stat/type match; reference candidates share '+prefix+' stat/type identity, finer or Totem subform unresolved';coarse=True;break
  if not label and all(x['is_mega']for x in c):
   label='Mega '+s['name']+f" [ROM {s['species_id']}]";basis='Exact species/stat/type match; all reference candidates are Mega forms, finer subform unresolved';coarse=True
 if label:
  old=s['display_name'];s['display_name']=label
  evidence={'rom_species_id':s['species_id'],'raw_name':s['name'],'label':label,'basis':basis,'base_stats_hp_atk_def_spa_spd_spe':list(st),'types':list(typ),'reference_forms':c if coarse else [x for x in c if x['label']==label]if len(distinct)==1 else default}
  resolved.append(evidence)
  if label!=old:changes.append({'id':s['species_id'],'old':old,'new':label,'basis':basis})
 elif '[ROM 'in s['display_name']:
  unresolved.append({'id':s['species_id'],'name':s['name'],'candidates':sorted(distinct),'reason':'Ambiguous same-stat/type forms'if distinct else'No exact reference match'})
# Preserve ROM-verified distinctions that stats and types alone cannot identify.
override_path=site/'data/form_label_overrides.json'
if override_path.exists():
 for raw_id,override in json.loads(override_path.read_text()).items():
  sid=int(raw_id);record=S[sid]
  assert record['ability1']==override['expected_ability1'],('Override ability mismatch',sid)
  old=record['display_name'];record['display_name']=override['label']
  evidence=next((e for e in resolved if e['rom_species_id']==sid),None)
  if evidence:evidence['label']=override['label'];evidence['basis']+='; ROM primary ability distinguishes the Aura Break/Power Construct entry'
  existing=next((c for c in changes if c['id']==sid),None)
  if existing:existing['new']=override['label']
  elif old!=override['label']:changes.append({'id':sid,'old':old,'new':override['label'],'basis':override['evidence']})

# A stat/type identity can still contain multiple ROM subforms. Keep IDs in those labels.
counts=collections.Counter(s['display_name']for s in S if s['species_id']and s['hp'])
for s in S:
 if counts[s['display_name']]>1 and '[ROM 'not in s['display_name']:
  old=s['display_name'];s['display_name']=old+f" [ROM {s['species_id']}]"
  for e in resolved:
   if e['rom_species_id']==s['species_id']:
    e['label']=s['display_name'];e['basis']+='; multiple ROM subforms share this identity, so ROM ID retained'
  for c in changes:
   if c['id']==s['species_id']:c['new']=s['display_name']
  if not any(c['id']==s['species_id']for c in changes):
   changes.append({'id':s['species_id'],'old':old,'new':s['display_name'],'basis':'Shared stat/type identity; ROM ID retained'})
changes=[change for change in changes if change['old']!=change['new']]
byid={e['rom_species_id']:e for e in resolved}
compact=[]
for change in changes:
 evidence=byid[change['id']]
 change['basis']=evidence['basis']
 compact.append({**change,'reference_form_ids':sorted(set(x['form_id']for x in evidence['reference_forms'])),'reference_pokemon_ids':sorted(set(x['pokemon_id']for x in evidence['reference_forms'])),'base_stats_hp_atk_def_spa_spd_spe':evidence['base_stats_hp_atk_def_spa_spd_spe'],'types':evidence['types']})
report={'method':'Only display_name changes. ROM names, IDs, typing, all six base stats, abilities and learnsets remain intact. Matches require species identity, exact six base stats and unordered type set. Equal BST alone is insufficient. Cosmetic and other forms sharing a signature remain unresolved. Multiple ROM subforms assigned the same partial identity retain ROM IDs.','reference_commit':COMMIT,'sources':[{'url':'https://raw.githubusercontent.com/PokeAPI/pokeapi/'+COMMIT+'/data/v2/csv/'+p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}for p in sorted(r.glob('*.csv'))],'changed_count':len(changes),'changes':compact,'unresolved':[{'id':x['id'],'name':x['name'],'reason':x['reason'],'candidate_count':len(x['candidates']),'candidate_labels':x['candidates']if len(x['candidates'])<=5 else []}for x in unresolved]}
if changes or not (site/'data/form_labels.json').exists():
 (site/'data/form_labels.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
(site/'data/species.json').write_text(json.dumps(S,ensure_ascii=False,separators=(',',':'))+'\n')
(r/'changes.json').write_text(json.dumps(changes,indent=2))
print(json.dumps({'changed':len(changes),'matched_records':len(resolved),'unresolved_records':len(unresolved),'unresolved_families':len(set(x['name']for x in unresolved)),'audit_bytes':(site/'data/form_labels.json').stat().st_size},indent=2))
