import random
R0=random.Random(24)
# 3. L'ÉCRAN 27 pouces, posé sur son pied
part('ecran','ecran','Monitor glass','''  sketch glass_plan on xz(17) { glass = rect(608, 346, center: [0, 292], corner: 5) }
  glass = extrude(glass_plan, 2)
''')
part('ecran','metal','Monitor body and stand','''  // A thin body with a thicker middle at the back
  sketch body_plan on xz(5) { body = rect(618, 358, center: [0, 292], corner: 9) }
  body = extrude(body_plan, 12)
  sketch hump_plan on xz(-26) { hump = rect(300, 180, center: [0, 285], corner: 26) }
  hump = extrude(hump_plan, 32)
  sketch neck_plan on xz(-34) { neck = rect(46, 292, center: [0, 150], corner: 6) }
  neck = extrude(neck_plan, 10)
  sketch foot_plan on xy { foot = rect(230, 175, center: [0, 14], corner: 22) }
  foot = extrude(foot_plan, 8)
''')
# 6. LE CANAPÉ
part('canape','tissu','Sofa','''  // The two arms, rounded first, then the back, then the base that joins them
  sketch arm_plan on yz(700) { arm = polygon([[-398, 150], [396, 150], [396, 575], [-392, 545]], corner: [30, 30, 60, 70]) }
  right_arm = extrude(arm_plan, 118)
  soft = fillet(edges(right_arm.start + right_arm.end), 28)
  left_arm = mirror(right_arm + soft, across: yz)
  sketch back_plan on yz(-740) { back = polygon([[250, 170], [386, 170], [398, 742], [300, 742]], corner: [20, 30, 46, 46]) }
  back_rest = extrude(back_plan, 1480)
  sketch plinth_plan on xy(135) { plinth = rect(1600, 776, corner: 50) }
  plinth = extrude(plinth_plan, 165)
''')
part('canape_coussins','tissu','Sofa cushions','''  // One seat cushion and one back cushion, then their mirror images
  sketch seat_plan on xy(302) { seat = rect(690, 640, center: [349, -78], corner: 70) }
  seat = extrude(seat_plan, 142)
  puffed = fillet(edges(seat.top, seat.sides), 46)
  sketch back_plan on yz(6) { pad = polygon([[86, 452], [262, 446], [318, 800], [196, 812]], corner: [46, 30, 60, 60]) }
  right_pad = extrude(back_plan, 684)
  puffed_pad = fillet(edges(right_pad.start + right_pad.end), 38)
  left_seat = mirror(seat + puffed, across: yz)
  left_pad = mirror(right_pad + puffed_pad, across: yz)
''')
part('canape','accent','Sofa purple cushion','''  sketch pillow_plan on yz(290) { pillow = polygon([[-46, 452], [44, 446], [150, 838], [64, 858]], corner: [38, 34, 40, 40]) }
  pillow = extrude(pillow_plan, 385)
  puffed = fillet(edges(pillow.start + pillow.end), 40)
''')
part('canape','chene','Sofa legs','''  sketch leg_section on xz { half = polygon([[0, 0], [15, 0], [24, 140], [0, 140]]) }
  leg = revolve(leg_section, axis: y)
''')
# 7. LE GUÉRIDON
part('table_cafe','chene','Cafe table top','''  param top_d: length = 700 in 600..900 "Diameter"
  sketch top_plan on xy(716) { outline = circle(d: top_d) }
  top_board = extrude(top_plan, 24)
  undercut = chamfer(edges(top_board.bottom, top_board.sides), 14)
''')
part('table_cafe','metal','Cafe table base','''  sketch half_section on xz { half = polygon([[0, 0], [212, 0], [212, 7], [46, 20], [25, 40], [25, 690], [90, 704], [90, 716], [0, 716]]) }
  base_turned = revolve(half_section, axis: y)
''')
# 8. LA PLANTE : le pot et le tronc, le feuillage viendra de Blender
part('plante','gres','Stoneware pot','''  sketch half_section on xz { half = path([0, 0], line([138, 0]), spline([[150, 10], [178, 110], [200, 230], [212, 360]]), line([214, 392]), line([190, 392]), line([186, 330]), line([0, 330])) }
  pot = revolve(half_section, axis: y)
''')
part('plante','chene','Trunk and soil','''  sketch soil_plan on xy(328) { soil = circle(d: 370) }
  soil = extrude(soil_plan, 14)
  trunk = tube(along: spline([[0, 0, 330], [14, -8, 520], [-10, 10, 720], [6, 4, 930]]), d: 34)
  left_branch = tube(along: spline([[-6, 8, 680], [-60, 20, 800], [-130, 40, 960]]), d: 20)
  right_branch = tube(along: spline([[-6, 8, 730], [60, -20, 850], [120, -60, 1020]]), d: 18)
''')
# 9. LA PORTE VITRÉE : le cadre, puis le battant, dont l'origine est l'axe des gonds
part('porte_vitree_cadre','metal','Glass door frame','''  // Clear opening 900 by 2100, in a 40 mm frame
  sketch frame_plan on xz(-40) { outline = rect(980, 2140, center: [0, 1070]) - rect(900, 2101, center: [0, 1049.5]) }
  frame_bars = extrude(frame_plan, 80)
''')
part('porte_vitree_battant','metal','Glass door leaf','''  // Hinges on the left, at x = 0. A tall tube handle on both sides
  sketch leaf_plan on xz(-19) { outline = rect(892, 2090, center: [448, 1051]) - rect(812, 2010, center: [448, 1051]) }
  leaf_bars = extrude(leaf_plan, 38)
  front_handle = tube(along: [[852, 0, 700], [852, -62, 700], [852, -62, 1500], [852, 0, 1500]], d: 24, bend: 0)
  back_handle = tube(along: [[852, 0, 700], [852, 62, 700], [852, 62, 1500], [852, 0, 1500]], d: 24, bend: 0)
''')
part('porte_vitree_battant','verre','Glass door pane','''  sketch pane_plan on xz(-4) { pane = rect(824, 2022, center: [448, 1051]) }
  pane = extrude(pane_plan, 8)
''')
# 10. LA BIBLIOTHÈQUE et ses livres
niv=[60+i*(1800-60-30)/5 for i in range(6)]
part('bibliotheque','chene','Bookcase','''  sketch case_plan on xz(-175) {
    side_boards = rect(30, 1800, center: [-785, 900]) + rect(30, 1800, center: [785, 900]) + rect(24, 1740, center: [0, 930])
    shelves = '''+' + '.join(f'rect(1600, 28, center: [0, {z:.1f}])' for z in niv)+'''
    outline = side_boards + shelves
  }
  bookcase = extrude(case_plan, 350)
  sketch panel_plan on xz(-175) { panel = rect(1590, 1770, center: [0, 910]) }
  back_panel = extrude(panel_plan, 8)
''')
livres={'blanc':[],'tissu':[],'accent':[],'metal':[]}
for i,z in enumerate(niv[:-1]):
    for x0,x1 in ((-765,-16),(16,765)):
        x=x0+R0.uniform(6,40); fin=x1-R0.uniform(20,330)
        while x<fin:
            e=R0.uniform(17,46); h=R0.uniform(185,298); m=R0.choices(('blanc','tissu','metal','accent'),(5,5,2,1.3))[0]
            livres[m].append((x+e/2,z+14+h/2-.5,e-1.6,h)); x+=e
            if R0.random()<.07: x+=R0.uniform(60,190)
for m,l in livres.items(): part('bibliotheque',m,f'Books, {m}','''  sketch book_plan on xz(-30) {
'''+'\n'.join(f'    b{i} = rect({w:.1f}, {h:.1f}, center: [{x:.1f}, {z:.1f}])' for i,(x,z,w,h) in enumerate(l))+'''
  }
  books = extrude(book_plan, 175)
''')
# 11. LE TABLEAU BLANC, dos au mur en y = 0
part('tableau','blanc','Whiteboard','''  sketch board_plan on xz(6) { board = rect(1784, 984, center: [0, 1400]) }
  board = extrude(board_plan, 8)
''')
part('tableau','metal','Whiteboard frame and tray','''  sketch frame_plan on xz { outline = rect(1800, 1000, center: [0, 1400], corner: 8) - rect(1776, 976, center: [0, 1400]) }
  frame_bars = extrude(frame_plan, 20)
  sketch tray_plan on yz(-400) { tray = polygon([[0, 896], [-78, 896], [-78, 912], [-72, 912], [-72, 902], [0, 902]]) }
  tray = extrude(tray_plan, 800)
''')
# 12. LE PUPITRE
part('pupitre','chene','Lectern','''  // A folded body, open at the back where one stands, and a sloping top
  sketch front_plan on xy(12) { shell_line = polygon([[-250, -190], [250, -190], [250, 170], [226, 170], [226, -166], [-226, -166], [-226, 170], [-250, 170]]) }
  body = extrude(front_plan, 1010)
  sketch top_side on yz(-310) { slope = polygon([[-262, 1120], [232, 992], [238, 1016], [-256, 1144]], corner: 6) }
  sloping_top = extrude(top_side, 620)
  sketch shelf_plan on xy(780) { shelf = rect(470, 330, center: [0, -5]) }
  shelf = extrude(shelf_plan, 20)
''')
part('pupitre','metal','Lectern foot and lip','''  sketch foot_plan on xy { foot = rect(560, 440, center: [0, -5], corner: 24) }
  foot = extrude(foot_plan, 12)
''')
doubles_plus={'canape_chene':[(-740,-330),(740,-330),(-740,330),(740,330)]}
