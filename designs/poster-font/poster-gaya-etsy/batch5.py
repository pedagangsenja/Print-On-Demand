# Batch 10 ayat x 3 gaya, font paling hampir (semua OFL percuma, boleh komersial). 3 Dis 2026.
import sys,os
sys.argv=['x']; src=open('/mnt/project-files/poster-gaya-etsy/skrip/gaya4.py').read().split("TA={")[0]; exec(src)
AR=FF+'Archivo%5Bwdth,wght%5D.ttf'
FA={'head':(FF+'Jost%5Bwght%5D.ttf',[700]),'sx':0.84}
FB={'head':(AR,[900,62]),'sx':0.9,'small':(AR,[600,100])}
FC={'head':(AR,[650,62]),'small':(AR,[500,100])}
A=[
(["DON'T WAIT","FOR THE PERFECT","MOMENT.","TAKE THE MOMENT","AND MAKE IT","PERFECT."],"The right time rarely arrives on its own. Plans grow stronger when you act on them, and confidence grows every time you keep a promise to yourself. Start small, start messy, start scared if you must, but start. Progress belongs to the people who begin before they feel ready."),
(["THE COMEBACK","IS ALWAYS","STRONGER","THAN THE","SETBACK."],"Every fall teaches you where to place your feet next time. What knocked you down also showed you what you are made of. Rise slowly if you have to, but rise. The story is not over, and the best chapters are often written after the hardest pages."),
(["YOU DON'T","HAVE TO BE","GREAT TO START,","BUT YOU HAVE","TO START TO","BE GREAT."],"Every expert was once a beginner who refused to quit. Skill is not a gift handed to a lucky few; it is built one attempt at a time. Your first try will not be your best, and that is exactly the point. Begin today and let practice do the rest."),
(["DOUBT KILLS","MORE DREAMS","THAN FAILURE","EVER WILL."],"Failure gives you lessons, but doubt gives you nothing at all. The only way to know what you can do is to try it. Quiet the voice that says you are not ready, and let your actions answer it. You are more capable than your fears believe."),
(["BELIEVE","YOU CAN","AND YOU'RE","HALFWAY","THERE."],"The work begins in the mind long before it shows in the world. When you trust yourself, every step feels lighter and every obstacle looks smaller. Hold on to that belief on the hard days, because it is the fuel that carries you the rest of the way."),
(["GREAT THINGS","NEVER CAME","FROM COMFORT","ZONES."],"Growth lives just beyond the edge of what feels safe. The nervous feeling before a new challenge is not a warning; it is a sign that you are stretching. Step forward anyway. The view from the other side of fear is worth every shaking step."),
(["WORK HARD","IN SILENCE.","LET YOUR","SUCCESS","MAKE THE","NOISE."],"You do not need to announce every plan or explain every step. Keep your head down, keep your promises, and keep building. Results speak louder than words ever could, and one day the quiet work you did will be heard by everyone."),
(["IT ALWAYS","SEEMS","IMPOSSIBLE","UNTIL IT'S","DONE."],"Every big achievement once looked out of reach. The mountain only seems tall while you stand at the bottom staring at it. Take the first step, then the next one. Before long you will look back and wonder why you ever doubted the climb."),
(["FALL SEVEN","TIMES,","STAND UP","EIGHT."],"Resilience is not about never falling; it is about refusing to stay down. Each time you rise, you become a little stronger and a little wiser. Keep getting back up, because persistence turns ordinary people into the ones who finally make it."),
(["THE BEST","VIEW COMES","AFTER THE","HARDEST","CLIMB."],"The tired legs, the doubts, the moments you wanted to turn back are all part of the journey. Keep moving upward one step at a time. When you finally reach the top, every difficult mile will make the view mean so much more."),
]
B=[
(['STAY','HUMBLE.','WORK','HARD.'],['FOCUS.','LEARN.','BUILD.','REPEAT.']),
(['DREAM','BIG.','START','SMALL.'],['PLAN.','BEGIN.','GROW.','REPEAT.']),
(['NO','PAIN.','NO','GAIN.'],['TRAIN.','REST.','RECOVER.','REPEAT.']),
(['JUST','KEEP','GOING.'],['STEP.','BREATHE.','PUSH.','REPEAT.']),
(['DO IT','NOW.','NOT','LATER.'],['DECIDE.','ACT.','FINISH.','REPEAT.']),
(['BE','BETTER','THAN','YESTERDAY.'],['REFLECT.','IMPROVE.','SHOW UP.','REPEAT.']),
(['GRIND','NOW.','SHINE','LATER.'],['WORK.','WAIT.','WIN.','REPEAT.']),
(['WAKE','UP.','KICK','ASS.'],['RISE.','HUSTLE.','CONQUER.','REPEAT.']),
(['PROVE','THEM','WRONG.'],['STAY CALM.','STAY HUNGRY.','STAY FOCUSED.']),
(['MAKE','IT','HAPPEN.'],['THINK.','PLAN.','EXECUTE.','REPEAT.']),
]
C=[
('MINDSET',['SMALL WINS','EVERY','SINGLE','DAY'],['CONSISTENCY BEATS INTENSITY','WHEN NOBODY IS WATCHING.'],'PLAN. EXECUTE. IMPROVE.'),
('FOCUS',['FOCUS ON','THE STEP','IN FRONT','OF YOU'],['NOT THE WHOLE STAIRCASE.','ONE MOVE AT A TIME.'],'BREATHE. STEP. CLIMB.'),
('DISCIPLINE',['HABITS','BUILD','YOUR','FUTURE'],['WHAT YOU DO DAILY','MATTERS MORE THAN WHAT YOU DO ONCE.'],'REPEAT. REFINE. RISE.'),
('MINDSET',['HARD WORK','BEATS','TALENT'],['WHEN TALENT DOESN\'T','WORK HARD.'],'TRAIN. LEARN. COMPETE.'),
('AMBITION',['DREAM IT.','PLAN IT.','DO IT.'],['IDEAS ARE EASY.','ACTION IS EVERYTHING.'],'START. BUILD. FINISH.'),
('GROWTH',['PROGRESS','OVER','PERFECTION'],['DONE IS BETTER THAN PERFECT.','KEEP MOVING FORWARD.'],'TRY. FAIL. IMPROVE.'),
('MINDSET',['STAY','HUNGRY','STAY','FOCUSED'],['THE GOAL IS NOT TO BE BUSY.','THE GOAL IS TO BE PRODUCTIVE.'],'FOCUS. EXECUTE. DELIVER.'),
('PURPOSE',['WORK','WITH','PURPOSE'],['KNOW YOUR WHY','AND THE HOW WILL FOLLOW.'],'CLARITY. ACTION. RESULTS.'),
('DISCIPLINE',['NO SHORT','CUTS','TO ANY','PLACE WORTH','GOING'],['THE LONG ROAD','BUILDS THE STRONGEST PEOPLE.'],'PATIENCE. EFFORT. TIME.'),
('MINDSET',['OUTWORK','YOUR','SELF','DOUBT'],['ACTION IS THE CURE','FOR FEAR AND HESITATION.'],'MOVE. LEARN. GROW.'),
]
O='/mnt/project-files/poster-gaya-etsy/sampel-5/'; os.makedirs(O,exist_ok=True)
for i,(h,p) in enumerate(A,1): gayaA(O+'A%02d.jpg'%i,FA,{'head':h,'para':p})
for i,(h,l) in enumerate(B,1): gayaB(O+'B%02d.jpg'%i,FB,{'head':h,'list':l})
for i,(k,h,s,f) in enumerate(C,1): gayaC(O+'C%02d.jpg'%i,FC,{'kicker':k,'head':h,'sub':s,'foot':f})
from PIL import Image
for g in 'ABC':
    t=Image.new('RGB',(2000,1500),'gray')
    for i in range(10):
        im=Image.open(O+'%s%02d.jpg'%(g,i+1)); im.thumbnail((400,600)); t.paste(im,((i%5)*400,(i//5)*600))
    t.save(O+'senarai-%s.jpg'%g,quality=85)
print('ok')
