import json,subprocess
exec(open('tools/b1.py').read().split("ec=NASA")[0])
b=NASA('ARC-20190417-AAV3185-AstrobeeResource-BRoll-NASAWeb')
a('w68','flying-robot-face','raw/n_bee.mp4',150,1.4,4,b,'NASA Ames','Cube-shaped free-flying robot, round lit nozzle facing camera','robot drone hover circle face',[0.55,0.48,0.13],False,'in',4)
a('w69','flying-robot-tumble','raw/n_bee.mp4',120,1.4,3,b,'NASA Ames','Free-flying robot tumbling on its test rig','robot drone rotate tumble',None,False,'spin',3)
a('w70','robot-swarm','raw/n_bee.mp4',293,1.4,2.5,b,'NASA Ames (animation)','Three free-flying robots hovering in a white module (animation)','robot drones swarm fly',None,False,'right',3)
a('w71','robot-electronics-hands','raw/n_bee.mp4',49,1.4,2,b,'NASA Ames','Gloved hands wiring an open robot core full of circuit boards','circuit board electronics hands solder robot',[0.6,0.3,0.14],False,'still',3)
for s in S:
    json.dump([s],open('tools/one.json','w')); subprocess.run(['tools/venv/bin/python','-I','tools/cut.py','tools/one.json'])
