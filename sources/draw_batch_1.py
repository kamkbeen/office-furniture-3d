# Écrit les fichiers du mobilier K-work (Claude 3D). python3 dessiner.py <project> [lot]
import sys,math,json,os
P=sys.argv[1]; LOT=int(sys.argv[2]) if len(sys.argv)>2 else 2
MAT={'chene':('Oak','700 kg/m3','#d9b88a','saw then glue then "sanding"'),'metal':('1018 steel',None,'#1c1c1f','bend then weld then coat'),'coque':('Polypropylene','905 kg/m3','#e9e6e1','injection_mold'),
 'tissu':('Upholstered foam','60 kg/m3','#a79f97','sew then glue'),'accent':('Wool fabric','90 kg/m3','#8a1596','sew'),'verre':('Glass','2500 kg/m3','#cfe3e6','"float glass"'),'blanc':('Enamelled steel','7800 kg/m3','#f4f4f2','stamp then coat'),
 'gres':('Stoneware','2300 kg/m3','#b9ada0','cast as "Slip casting"'),'ecran':('Acrylic','1180 kg/m3','#15171c','injection_mold')}
parts={}
def part(meuble,mat,titre,corps,params=''):
    nom=f"{meuble}_{mat}"; m,d,c,f=MAT[mat]
    parts[nom]=f'''partdown 2
part "{titre}" {{
  material "{m}"{f' (density: {d})' if d else ''}
  color "{c}"
  made by {f}
{params}{corps}
  frame base = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}}
'''
def pts(l): return '['+', '.join('['+', '.join(f'{v:.2f}' for v in p)+']' for p in l)+']'
# 1. LA CHAISE : une coque d'un seul geste, du nez de l'assise au haut du dossier
prof=[(-232,428,0.74,0),(-222,446,0.88,4),(-190,457,0.97,10),(-110,455,1.0,16),(-10,449,1.0,19),(90,446,.985,20),(160,457,.965,22),(203,492,.95,26),(226,550,.95,32),(240,625,.965,36),(252,700,.95,36),(261,758,.885,31),(268,796,.76,22)]
rangs=[]
for i,(y,z,l,creux) in enumerate(prof):
    a=prof[max(i-1,0)]; b=prof[min(i+1,len(prof)-1)]; ty,tz=b[0]-a[0],b[1]-a[1]; n=math.hypot(ty,tz); ny,nz=-tz/n,ty/n   # vers la personne assise
    r=[]
    for k in range(9):
        u=-1+k/4; r.append((236*l*u,y+ny*creux*(abs(u)**2.3),z+nz*creux*(abs(u)**2.3)))
    rangs.append(r)
part('chaise','coque','Chair shell','''  // One moulded shell, from the seat's front edge to the top of the back
  let rows = ['''+',\n    '.join(pts(r) for r in rangs)+''']
  shell_panel = skin(rows, thick: 9, side: both)
''')
part('chaise','metal','Chair legs','''  param tube_d: length = 16 in 12..22 "Leg tube"
  // Each side is one bent tube, two legs and the rail under the seat
  left_side = tube(along: [[-222, -205, 0], [-150, -120, 436], [-150, 110, 430], [-218, 232, 0]], d: tube_d, bend: 38)
  right_side = tube(along: [[222, -205, 0], [150, -120, 436], [150, 110, 430], [218, 232, 0]], d: tube_d, bend: 38)
  // Two rails tie the sides together under the shell
  front_rail = tube(along: [[-150, -70, 434], [150, -70, 434]], d: 14)
  back_rail = tube(along: [[-150, 60, 431], [150, 60, 431]], d: 14)
''')
# 2. LE BUREAU
part('bureau','chene','Desk top','''  param width: length = 1400 in 1000..1800 "Width"
  param depth: length = 700 in 600..900 "Depth"
  param height: length = 740 in 680..760 "Height of the top"
  sketch top_plan on xy(height - 25) {
    outline = rect(width, depth, corner: 28)
    cable_hole = circle(d: 80, center: [0, depth / 2 - 85])
    plan = outline - cable_hole
  }
  top_board = extrude(top_plan, 25)
  // A soft upper edge, and an undercut that makes the board look thin
  soft_edge = fillet(edges(top_board.top, top_board.sides), 3)
  undercut = chamfer(edges(top_board.bottom, top_board.sides), 9)
''')
part('bureau','metal','Desk frame','''  param reach: length = 610 in 420..800 "Middle to each leg frame"
  // Two closed trapezoid leg frames
  sketch leg_plan on yz(reach) {
    outer = polygon([[-318, 0], [318, 0], [262, 715], [-262, 715]], corner: 14)
    inner = polygon([[-279, 30], [279, 30], [227, 685], [-227, 685]], corner: 8)
    frame_line = outer - inner
  }
  right_frame = extrude(leg_plan, 26)
  left_frame = mirror(right_frame, across: yz)
  // A beam under the top holds the two frames apart
  sketch beam_plan on yz(-reach) { beam = rect(50, 26, center: [0, 700]) }
  beam = extrude(beam_plan, 2 * reach)
  // The black ring of the cable hole
  sketch ring_plan on xy(716) { ring = circle(d: 79.6, center: [0, 265]) - circle(d: 64, center: [0, 265]) }
  cable_ring = extrude(ring_plan, 26)
''')
# 4. LA TABLE DE RÉUNION
part('table_reunion','chene','Meeting table top','''  param length: length = 2400 in 1800..3200 "Length"
  param width: length = 1100 in 900..1300 "Width"
  sketch top_plan on xy(708) { outline = spline([[length / 2, 0], [length * 0.472, width * 0.295], [length * 0.36, width * 0.437], [length * 0.19, width * 0.489], [0, width / 2], [-length * 0.19, width * 0.489], [-length * 0.36, width * 0.437], [-length * 0.472, width * 0.295], [-length / 2, 0], [-length * 0.472, -width * 0.295], [-length * 0.36, -width * 0.437], [-length * 0.19, -width * 0.489], [0, -width / 2], [length * 0.19, -width * 0.489], [length * 0.36, -width * 0.437], [length * 0.472, -width * 0.295]]) }
  top_board = extrude(top_plan, 32)
  undercut = chamfer(edges(top_board.bottom, top_board.sides), 20)
''')
part('table_reunion','metal','Meeting table pedestals','''  param spacing: length = 1160 in 800..1700 "Between the pedestals"
  // Each pedestal is one turned trumpet with a flat foot
  sketch half_section on xz { half = path([0, 0], line([265, 0]), line([265, 7]), spline([[215, 13], [130, 30], [72, 90], [48, 220], [44, 360], [50, 520], [78, 640], [150, 690], [210, 700]]), line([210, 708]), line([0, 708])) }
  pedestal = revolve(half_section, axis: y)
''')
# 5. LE FAUTEUIL D'AMPHITHÉÂTRE
part('fauteuil_amphi','tissu','Lecture seat cushions','''  // The seat: a thick cushion that dips toward the back
  sketch seat_side on yz(-235) { outline = polygon([[-250, 392], [185, 368], [190, 452], [-245, 484]], corner: [34, 20, 24, 40]) }
  seat = extrude(seat_side, 470)
  sketch back_side on yz(-235) { outline = polygon([[168, 470], [250, 455], [338, 872], [262, 888]], corner: [26, 18, 26, 34]) }
  back_pad = extrude(back_side, 470)
  soft = fillet(edges(seat.start + seat.end + back_pad.start + back_pad.end), 15)
''')
part('fauteuil_amphi','chene','Lecture seat shells and tablet','''  // The bent plywood behind the back, and under the seat
  sketch back_shell on yz(-245) { outline = stroke([[262, 430], [352, 905]], width: 13) }
  back_panel = extrude(back_shell, 490)
  sketch seat_shell on yz(-245) { outline = stroke([[-240, 380], [205, 356]], width: 13) }
  seat_panel = extrude(seat_shell, 490)
  // The armrests
  sketch arm_plan on xy(636) { arms = rect(62, 330, center: [-287, 20], corner: 26) + rect(62, 330, center: [287, 20], corner: 26) }
  armrests = extrude(arm_plan, 24)
  // The writing tablet, on the right hand side
  sketch tablet_plan on xy(676) { tablet = polygon([[-20, -400], [308, -400], [318, -140], [232, -120], [205, -215], [-20, -225]], corner: [36, 40, 24, 24, 40, 36]) }
  tablet = extrude(tablet_plan, 14)
''')
part('fauteuil_amphi','metal','Lecture seat frame','''  // Two side frames, in flat steel, from the floor to the armrests
  sketch side_plan on yz(272) {
    post = polygon([[-28, 0], [52, 0], [62, 634], [-8, 634]])
    foot = rect(330, 14, center: [20, 7], corner: 6)
    carrier = polygon([[-180, 352], [215, 332], [300, 520], [272, 528], [196, 372], [-180, 384]])
    plate = post + foot + carrier
  }
  right_side = extrude(side_plan, 16)
  left_side = mirror(right_side, across: yz)
  // The arm of the tablet
  tablet_arm = tube(along: [[322, 40, 560], [322, 40, 665], [250, -190, 665]], d: 18, bend: 16)
  // The cross rail under the seat
  cross_rail = tube(along: [[-280, 20, 330], [280, 20, 330]], d: 26)
''')
if LOT>=2: exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'lot2.py'),encoding='utf-8').read())
for n,t in parts.items(): open(f'{P}/{n}.part.txt','w',encoding='utf-8').write(t)
# côte à côte
place={'chaise':(0,0),'bureau':(1300,0),'table_reunion':(3500,0),'fauteuil_amphi':(5300,0),'ecran':(0,1500),'table_cafe':(900,1500),'canape':(2300,1500),'plante':(3750,1500),'pupitre':(4650,1500),'bibliotheque':(700,3100),'tableau':(2700,3100),'porte_vitree_cadre':(4300,3100),'porte_vitree_battant':(5600,3100)}
doubles={'table_reunion_metal':[(-580,0),(580,0)]}
if LOT>=2: doubles.update(doubles_plus)
l=['partdown 2','assembly "K-work furniture" {']; j=0
for n in parts:
    m=max((k for k in place if n.startswith(k+'_')),key=len); x,y=place[m]
    for i,(dx,dy) in enumerate(doubles.get(n,[(0,0)])):
        a=n if i==0 else f'{n}_{i+1}'; j+=1
        l+= [f'  use {a} = part("{n}.part")',f'  frame place_{j} = place(origin: [{x+dx}, {y+dy}, 0], z: [0, 0, 1], x: [1, 0, 0])',f'  joint hold_{j} = fixed(place_{j}, {a}.base, same_way: true)']
open(f'{P}/main.asm.txt','w',encoding='utf-8').write('\n'.join(l+['}',''])); print(len(parts),'pièces')
