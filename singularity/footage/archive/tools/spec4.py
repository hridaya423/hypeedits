import json
exec(open('tools/spec1.py').read().split('L=')[0])
PD='Public domain (item licenceurl/Prelinger Archives on archive.org)'
ids={'print47':('Printing1947','Printing (1947), Prelinger Archives'),'tel':('Telephon1946','Telephone and Telegraph (1946), Prelinger Archives'),'sage':('OnGuard1956','On Guard! The Story of SAGE (1956), Prelinger Archives'),
 'steel':('SteelASy1936','Steel: A Symphony of Industry (1936), Prelinger Archives'),'mh1':('MasterHa1936','Master Hands (1936) part 1, Prelinger Archives'),'mh2':('MasterHa1936_2','Master Hands (1936) part 2, Prelinger Archives'),
 'mh3':('MasterHa1936_3','Master Hands (1936) part 3, Prelinger Archives'),'mh4':('MasterHa1936_4','Master Hands (1936) part 4, Prelinger Archives'),'type':('6115_Know_Your_Typewriter_01_47_44_00','Know Your Typewriter, Prelinger Archives'),
 'wt':('342-usaf-24523-r1','US Air Force / National Archives 342-USAF-24523')}
def F(id,slug,key,ss,what,tags,**kw):
    ident,cred=ids[key]; kw.setdefault('m',0.025); kw.setdefault('speed',1); kw.setdefault('dark',True); kw.setdefault('motion','spin')
    lic=PD if key not in('type','wt') else ('Public domain (Prelinger Archives collection on archive.org, no licenceurl on item)' if key=='type' else 'Public domain (US Air Force work, National Archives)')
    return S(id,slug,f'raw/{key}.mp4',ss,what,tags,'https://archive.org/details/'+ident,lic,cred,**kw)
specs=[
 F('D01','web-press-paper-roll','print47',584,'Giant paper roll feeding a rotary press','press paper roll spin print',circle=[.68,.55,.17]),
 F('D02','press-cylinders','print47',354,'Rotary press cylinders turning','press cylinder rollers spin',speed=1.3),
 F('D03','press-web-racing','print47',514,'Paper web racing through a rotary press','press newspaper conveyor race',speed=1.5,motion='right'),
 F('D04','linotype-keys-hands','print47',534,'Hands flying over a linotype keyboard','typesetting keyboard hands type',speed=1.5,motion='down',dark=False),
 F('D05','typewriter-typebars','type',592.5,'Fan of typewriter type bars seen close','typewriter typebars strike keys',speed=1.5,motion='burst'),
 F('D06','typewriter-keys-finger','type',363.5,'Round typewriter keys struck in close-up','typewriter keys finger strike round',speed=1.5,motion='down',circle=[.4,.45,.09]),
 F('D07','switchboard-operators','tel',423.5,'Telephone switchboard operator plugging cords','switchboard operator cords plug connect',speed=1.5,motion='up'),
 F('D08','relay-racks','tel',354.3,'Wall of telephone exchange relays','relay rack exchange wires',speed=1,motion='still',rating=3),
 F('D09','telegraph-key-tap','tel',334,'Fist hammering a telegraph key','telegraph key tap hand',speed=1.5,motion='down'),
 F('D10','rotary-dial','tel',24,'Finger spinning a rotary telephone dial','telephone dial spin finger circle',speed=1.3,circle=[.5,.35,.12]),
 F('D11','tape-reels','sage',142.5,'Two computer tape reels spinning','tape drive reels spin computer',speed=1,circle=[.4,.42,.09],rating=5,pre='delogo=x=270:y=68:w=100:h=40'),
 F('D12','radar-scope-map','sage',326,'Round radar scope with coastline and moving tracks','radar scope map circle tracks',speed=5,circle=[.5,.5,.45],motion='still',dark=True),
 F('D13','amber-scope-round','sage',268,'Huge round amber radar tube pushing in','radar tube scope round glow',speed=1.5,circle=[.45,.5,.38],motion='in'),
 F('D14','sage-operators','sage',292,'Silhouetted operators at glowing round scopes','control room operators radar glow',speed=2,motion='still',rating=3),
 F('D15','clock-twelve','sage',406.5,'Clock face with second hand hitting twelve','clock dial hands tick countdown',speed=1.5,circle=[.5,.5,.37],dark=False,dur=1.4),
 F('D16','computer-aisle-tubes','sage',257,'Room of vacuum-tube computer cabinets','computer vacuum tubes room',speed=1.5,motion='still',rating=3),
 F('D17','punch-card-machine','sage',176,'Cards flicking into a card machine hopper','punched cards machine feed',speed=1.5,motion='down',rating=3,dark=False),
 F('D18','assembly-line-frames','mh4',184,'Car chassis riding down an endless assembly line','assembly line chassis factory advance',speed=3,motion='in',rating=5),
 F('D19','brake-drum-turning','mh4',262.5,'Round brake drum spun on the line, dead centre','drum wheel round assembly spin',speed=2,circle=[.5,.55,.25],rating=5),
 F('D20','car-body-descends','mh4',461,'Car body lowered onto the chassis','car body crane lower assembly',speed=2,motion='down'),
 F('D21','flywheel-spinning','mh1',226.5,'Huge flywheel spinning in the plant','flywheel wheel spin power',speed=1.5,circle=[.5,.45,.3],rating=5),
 F('D22','gear-rim-racing','mh1',231.5,'Toothed gear rim whipping round','gear teeth spin machine',speed=1,rating=4,dur=.9),
 F('D23','pressure-gauge-needle','mh1',216.5,'Round gauge with needle swinging up','gauge dial needle pressure circle',speed=2,circle=[.5,.47,.38],motion='right'),
 F('D24','forge-flames','mh2',14,'Flames bursting round a foundry furnace wheel','furnace fire flames foundry',speed=1.5,motion='burst'),
 F('D25','ladle-pours-white-metal','mh2',308,'Round ladle pouring white-hot iron, flames leaping','molten metal pour ladle fire',speed=1.5,motion='down',rating=5,circle=[.67,.35,.17]),
 F('D26','grinder-sparks','mh3',297,'Shower of grinder sparks','sparks grinder burst metal',speed=1,motion='down'),
 F('D27','molten-steel-channel','steel',324.5,'White river of molten steel down a channel','molten steel pour stream',speed=1.5,motion='down',rating=5),
 F('D28','steel-ladle-boiling','steel',729.5,'Boiling glowing ladle of steel throwing sparks','molten steel ladle boil glow',speed=1.5,motion='burst'),
 F('D29','giant-gear-hoisted','steel',77.5,'Giant round gear hoisted in a dark foundry','gear wheel hoist circle turn',speed=2,circle=[.47,.52,.24]),
 F('D30','glowing-ingot-rush','steel',1046,'White-hot slab rushing along the rollers toward camera','hot steel slab roll rush',speed=1.5,motion='in',rating=5),
 F('W01','wind-tunnel-vanes','wt',274,'Huge circular wind tunnel screen with tiny figures','wind tunnel circle vanes silhouette',speed=1,circle=[.5,.5,.45],motion='still',rating=4,pre='crop=ih*4/3:ih'),
 F('W02','tunnel-silhouettes','wt',345,'Figures silhouetted in a round test tunnel around a model','tunnel circle silhouette model',speed=2,circle=[.5,.55,.3],motion='still',rating=4,pre='crop=ih*4/3:ih'),
]
def V(id,slug,ss,what,tags,**kw):
    return S(id,slug,'doe:volc',ss,what,tags,'https://archive.org/details/gov.archives.arc.68933','Public domain (US Air Force film, National Archives)','US Air Force / National Archives, Volcano Eruptions (Kilauea)',motion='up',speed=1.3,**kw)
specs+=[V('E01','lava-fountain-night',549,'Golden lava fountain and river in black night','lava fountain erupt spray night',rating=5),
 V('E02','lava-fountain-tall',615,'Tall column of lava jetting upward in darkness','lava fountain jet erupt',rating=5),
 V('E03','lava-curtain-day',727,'Giant red lava fountain over the crater','lava eruption volcano spray',rating=4,dark=False)]
json.dump(specs,open('tools/spec4.json','w'))
