"""a whole programme for midnight, set to the drums of "8-Bit Evasion".   seconds after midnight (r=T-143.95).    q=fire.into(q,r,cues.MIDNIGHT)
it keeps the middle free for the wheel of stars and the 2027, and never bursts more than three times in a second over the same part of the sky"""
G='gold'
MIDNIGHT=[
 (0.,'crown-',(-172,150,-365),92,None),(0.,'crown-',(172,150,-365),92,None),(.03,'willow-',(0,198,-400),112,None),                         # the year turns: three giants
 (1.37,'peony',(-215,128,-350),62,('blue','rose')),(1.52,'chrys',(208,176,-380),70,('red',)),
 (2.51,'ring',(-150,196,-380),64,('aqua','rose')),(2.71,'saturn',(168,118,-340),64,('violet','gold')),
 (4.01,'palm',(-205,120,-340),84,None),(4.04,'palm',(205,120,-340),84,None),
 (5.37,'glitter',(-120,205,-390),76,None),(5.52,'peony',(236,190,-390),66,('green','lemon')),
 (6.51,'crackle',(215,130,-350),70,None),(6.71,'glitter',(-228,150,-360),74,('silver',)),
 (8.0,'willow',(-86,196,-395),104,None),(8.02,'willow',(104,188,-405),98,None),(8.6,'strobe',(0,176,-440),120,None),                       # the drums stop: gold hangs in the air and sinks to the water
 (11.50,'chrys',(-205,142,-360),72,('rose','gold')),(11.70,'chrys',(205,142,-360),72,('violet','gold')),(11.86,'peony',(0,214,-430),84,('blue','rose')),    # three shoves
 (12.0,'crown',(-248,190,-405),96,None),(12.0,'crown',(248,190,-405),96,None),(12.02,'willow',(-118,226,-420),100,None),(12.02,'willow',(118,226,-420),100,None),(12.0,'palm',(-300,104,-380),78,None),(12.0,'palm',(300,104,-380),78,None),
 *[(12.0+.03*abs(i-4),'comet',((i-4)*54.,34+7*abs(i-4),-300),.55,None) for i in range(9)],
 (13.21,'peony',(-262,100,-370),58,('violet','rose')),(13.37,'peony',(262,100,-370),58,('violet','rose')),(12.9,'rain',(0,60,-322),150,None),                      # the curtain under the new year
 (14.38,'crackle',(-262,170,-390),66,None),(14.42,'crackle',(262,170,-390),66,None),(15.2,'strobe',(0,190,-450),150,None),
 (15.0,'embers',(-4,0,-24),17,None)]                                                                                                     # what is left sinks round the family
