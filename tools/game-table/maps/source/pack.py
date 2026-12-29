import json,shutil,os
D='/home/claude/the-tavern/tools/game-table/maps/'; os.makedirs(D,exist_ok=True); S='/home/claude/maps/libout/'
L=[('plain','Plain and bridge','Outdoors',0,'bright',(3,13)),('pass','Mountain pass','Outdoors',1,'bright',(2,15)),('cave','Cave','Outdoors',1,'dark',(5,25.5)),
('village','Village','Village',1,'bright',(2,16.5)),('gate','City 1: the gate','City',1,'bright',(18,25)),('market','City 2: the market','City',0,'bright',(18,25)),('castle','City 3: the castle','City',1,'bright',(18,30.5)),('city','The whole city','City',0,'bright',None),
('forest1','Forest 1: the path','Forest',1,'bright',(2,14.5)),('forest2','Forest 2: the swamp','Forest',1,'bright',(2,9.5)),('forest3',"Forest 3: the hag's clearing",'Forest',1,'bright',(2,15.4)),('hag',"Forest 4: the hag's house",'Forest',1,'dim',(10,15.6))]
O={}
for k,n,g,a,amb,st in L:
    j=json.load(open(S+k+'.json')); e=j['e'] if k!='city' else dict(w=[],d=[],l=[],o=[]); O[k]=dict(n=n,g=g,w=j['w'],h=j['h'],cols=j['cols'],rows=j['rows'],auto=a,amb=amb,start=st,env=e)
    for x in ('.webp','-t.webp'): shutil.copy(S+k+x,D+k+x)
shutil.copy(S+'village-roofs.webp',D+'village-roofs.webp'); O['village']['alt']='village-roofs'; O['city']['nogrid']=1; O['cave']['tone']='light'
json.dump(O,open(D+'maps.json','w'),separators=(',',':'))
open(D+'README.txt','w').write("Maps drawn for The Tavern by Claude, with Python scripts. Original work: no picture from a book or from another artist.\nmaps.json holds the walls, doors, lights and chests of each map, in squares.\n")
