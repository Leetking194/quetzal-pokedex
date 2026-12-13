const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const read=name=>JSON.parse(fs.readFileSync(path.join(__dirname,'../data',name+'.json'),'utf8'));
const species=read('species'),audit=read('form_labels');
const expected={52:'Meowth',958:'Alolan Meowth',967:'Galarian Meowth',142:'Aerodactyl',911:'Mega Aerodactyl',900:'Mega Charizard X',901:'Mega Charizard Y',960:'Alolan Geodude',950:'Alolan Raticate [ROM 950]',966:'Alolan Marowak [ROM 966]',1511:'Mega Magearna [ROM 1511]',1516:'Mega Tatsugiri [ROM 1516]',1223:'Hisuian Growlithe'};
for(const [id,label]of Object.entries(expected))assert.equal(species[id].display_name,label);
assert.equal(species[958].name,'Meowth');assert.equal(species[911].name,'Aerodactyl');
assert.equal(audit.changed_count,audit.changes.length);assert.equal(audit.changed_count,472);
for(const change of audit.changes){const s=species[change.id];assert.equal(s.species_id,change.id);assert.equal(s.display_name,change.new);assert.deepEqual(['hp','attack','defense','sp_attack','sp_defense','speed'].map(k=>s[k]),change.base_stats_hp_atk_def_spa_spd_spe);assert.deepEqual([...new Set([s.type1,s.type2])].sort(),change.types);assert.ok(change.reference_form_ids.length>0)}
const labels=species.filter(s=>s.species_id&&s.hp).map(s=>s.display_name);assert.equal(new Set(labels).size,labels.length);
assert.match(species[1440].display_name,/\[ROM 1440\]/);assert.equal(species[1137].display_name,'Zygarde 10% (Aura Break)');assert.match(species[1367].display_name,/\[ROM 1367\]/);
console.log('PASS: 472 audited labels, exact stat/type evidence, named regional/Mega examples, preserved raw names, unique display labels and ambiguous subform safeguards.');
