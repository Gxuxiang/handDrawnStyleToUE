"""Windbell outings. Coordinates are Unreal cm; species IDs match art/album.py.
A zero Stage retains the original linear hunt. Pick is the browsed map pin.
"""
from flight import choose

# spawn, independent butterflies: species + home XYZ, bonus time
OUTINGS = [
    ((0,-810), [(0,0,-1050,58),(1,-52,-548,62),(2,76,-1360,69)],45),
    ((-116,-2370),[(0,-116,-2630,67),(3,-116,-2050,70)],50),
    ((0,1190),[(2,0,940,162),(3,0,1480,170)],55),
    ((0,-856),[(4,345,-645,462),(5,266,681,545)],100),
    ((-90,1860),[(0,0,2090,88),(1,0,2650,89),(3,235,2370,86)],55)
]
BED=(0,2370)
FLAGS = 'SweepX SweepY SweepZ CatchCue StealthCatches Deliveries Leg AirClaw ChainCount ChainBest LinkTime Stage Pick MenuMode MenuTime Goal FocusReserve PerfectFlash Perfects Misses Alarms BadDrives HerdFlash WrongFlash ActiveSlot ActiveSpecies Nearest StateCode StarTotal BonusTwo BonusThree TargetMode'
BOOL = 'InFlightSample SavePending AutoChapter BlockWind ClawUsed Linked MapDown ConfirmDown DigitDown FocusSpent Focusing ChapterTest ClassicMode HideInGrass'
DBLS = ' '.join(['Page%d'%i for i in range(6)]+['Best%d'%i for i in range(1,6)])
SLOT = 'Stalked Breed BaseX BaseY BaseZ Cycle Alert Escape DriftX DriftY Alive Mood PetalX PetalY PetalZ Driven Vx Vy Vz'
def slot_fields():
    return ' '.join(n+str(i) for i in range(3) for n in SLOT.split())

def key(name):
    return f'(`PlayerController.IsInputKeyDown` pc (struct :`KeyName` "{name}"))'

def setv(param,*vals):
    assert len(vals)==4
    return '  (`KismetMaterialLibrary.SetVectorParameterValue` "@CHASE@" "'+param+'" (`KismetMathLibrary.MakeColor` '+' '.join(vals)+'))\n'

def pick(values):
    return choose([str(float(v)) for v in values],'(- (`self.Stage`) 1.0)')

def clear_round():
    out=''
    for name in 'CatchCue StealthCatches Deliveries Leg AirClaw ChainCount ChainBest LinkTime PerfectFlash Perfects Misses Alarms BadDrives HerdFlash WrongFlash ActiveSlot ActiveSpecies TargetMode StateCode StarTotal BonusTwo BonusThree'.split():
        out+=f'    (set `self.{name}` 0.0)\n'
    for name in 'BlockWind ClawUsed Linked FocusSpent Focusing HideInGrass'.split():
        out+=f'    (set `self.{name}` false)\n'
    out+='    (set `self.FocusReserve` 1.0)\n'
    out+=f"""    (set `self.Goal` (`KismetMathLibrary.SelectFloat` 6.0 {pick([len(v[1]) for v in OUTINGS])} (== (`self.Stage`) 0.0)))
    (if (> (`self.Stage`) 0.0)
      (`self.K2_SetActorLocation` (`KismetMathLibrary.MakeVector` {pick([v[0][0] for v in OUTINGS])} {pick([v[0][1] for v in OUTINGS])} 0.0) false false))
"""
    return out

def begin():
    return """
  (set `self.AutoChapter` (`KismetSystemLibrary.ParseParam` options "ChapterTest"))
  (set `self.Pick` 1.0)
  (set `self.MenuMode` 1.0)
  (set `self.Stage` 1.0)
  (if (and (`self.AutoChapter`) (`KismetSystemLibrary.ParseParam` options "AirReel")) (set `self.Pick` 3.0))
  (set `self.ClassicMode` (or (and (`self.Trial`) (== (`self.ChapterTest`) false)) (or (`KismetSystemLibrary.ParseParam` options "Classic") (or (`KismetSystemLibrary.ParseParam` options "TrailShot") (`KismetSystemLibrary.ParseParam` options "TabbyPortrait")))))
  (if (`self.ClassicMode`)
    (set `self.Stage` 0.0)
    (set `self.MenuMode` 0.0))
"""

def navigation():
    code=f"""
  (bind mapHeld {key('M')})
  (bind confirmHeld {key('Enter')})
  (bind mapTap (and mapHeld (== (`self.MapDown`) false)))
  (bind confirmTap (and confirmHeld (== (`self.ConfirmDown`) false)))
  (bind menus (== (`self.MenuMode`) 1.0))
  (bind summary (== (`self.MenuMode`) 2.0))
"""
    digit='0.0'
    for i,k in enumerate(['One','Two','Three','Four','Five'],1):
        digit=f'(`KismetMathLibrary.SelectFloat` {i}.0 {digit} {key(k)})'
    code+='  (bind directPick '+digit+')'
    code+="""
  (if (== browsing false)
    (set `self.MenuTime` (`KismetMathLibrary.FMin` 4.0 (+ (`self.MenuTime`) frame)))
    (if (and menus (or backKey nextKey))
      (set `self.MenuTime` 0.0)
      (set `self.Pick` (`KismetMathLibrary.SelectFloat` (`KismetMathLibrary.SelectFloat` 1.0 (+ (`self.Pick`) 1.0) (> (`self.Pick`) 4.5)) (`KismetMathLibrary.SelectFloat` 5.0 (- (`self.Pick`) 1.0) (< (`self.Pick`) 1.5)) nextKey)))
    (if (and menus (and (> directPick 0.0) (== (`self.DigitDown`) false)))
      (set `self.MenuTime` 0.0)
      (set `self.Pick` directPick))
    (if (and confirmTap (or menus summary))
      (set `self.MenuTime` 0.0)
      (if summary (set `self.Pick` (+ (`self.Stage`) 1.0)))
      (set `self.MenuMode` 0.0)
      (if (> (`self.Pick`) 5.0)
        (set `self.Pick` 1.0)
        (set `self.MenuMode` 1.0))
      (if (== (`self.MenuMode`) 0.0)
        (set `self.Stage` (`self.Pick`))
        (set `self.RestartTrail` true)
        (`KismetSystemLibrary.PrintString` "CHAPTER START" false true)
        (`KismetSystemLibrary.PrintString` (`KismetStringLibrary.Conv_DoubleToString` (`self.Stage`)) false true)))
    (if mapTap
      (set `self.MenuMode` 1.0)
      (set `self.MenuTime` 0.0)
      (set `self.Winding` false)
      (set `self.TryPounce` false)))
  (set `self.DigitDown` (> directPick 0.0))
  (set `self.MapDown` mapHeld)
  (set `self.ConfirmDown` confirmHeld)
"""
    return code

def panel():
    return (setv('Chapter','(`self.MenuMode`)','(`KismetMathLibrary.SelectFloat` (`self.Pick`) (`self.Stage`) (== (`self.MenuMode`) 1.0))','(`self.MenuTime`)','(`self.Goal`)')+
            setv('Marks',*[f'(`self.Best{i}`)' for i in range(1,5)])+
            setv('Rewards','(`self.Best5`)','(`self.BonusTwo`)','(`self.BonusThree`)','(`self.StarTotal`)'))

def focus():
    return f"""
  (bind qHeld {key('Q')})
  (if (== qHeld false) (set `self.FocusSpent` false))
  (set `self.Focusing` (and (and qHeld (> (`self.FocusReserve`) 0.0)) (and (== (`self.FocusSpent`) false) (and (== cinematic false) (< (`self.StunLeft`) 0.01)))))
  (set `self.FocusReserve` (`KismetMathLibrary.FClamp` (+ (`self.FocusReserve`) (* frame (`KismetMathLibrary.SelectFloat` -0.28 (`KismetMathLibrary.SelectFloat` 0.18 0.065 (`self.HideInGrass`)) (`self.Focusing`)))) 0.0 1.0))
  (if (< (`self.FocusReserve`) 0.001) (set `self.FocusSpent` true))
  (bind dt (* frame (`KismetMathLibrary.SelectFloat` 0.10 (`KismetMathLibrary.SelectFloat` 0.35 1.0 (`self.Focusing`)) (> (`self.ShotLeft`) 0.34))))
  (set `self.SimClock` (+ (`self.SimClock`) (`KismetMathLibrary.SelectFloat` dt DeltaSeconds (`self.Focusing`))))
  (bind t (`self.SimClock`))
  (set `self.PerfectFlash` (`KismetMathLibrary.FMax` 0.0 (- (`self.PerfectFlash`) frame)))
  (set `self.HerdFlash` (`KismetMathLibrary.FMax` 0.0 (- (`self.HerdFlash`) frame)))
  (set `self.WrongFlash` (`KismetMathLibrary.FMax` 0.0 (- (`self.WrongFlash`) frame)))
"""
def feedback():
    out="""  (set `self.StateCode` 0.0)
"""
    # Specific, immediately usable actions override ambience and combo notices.
    for condition,value in [
        ('feeding',5), ('(== (`self.TargetMode`) 2.0)',8),
        ('(and concealed (or (> distance 110.0) (== feeding false)))',1),
        ('stalked',11), ('(> (`self.LinkTime`) 0.0)',2),
        ('(== (`self.TargetMode`) 3.0)',4),
        ('(or acting (or aiming (== liveTarget false)))',0),
        ('(and liveTarget canExtend)',3),
        ('(> (`self.WrongFlash`) 0.0)',6), ('(> (`self.HerdFlash`) 0.0)',7),
        ('(== (`self.CatchCue`) 1.0)',9), ('(== (`self.CatchCue`) 2.0)',10),
        ('(== (`self.CatchCue`) 3.0)',12)]:
        out+=f'  (if {condition} (set `self.StateCode` {value}.0))\n'
    out+=setv('Instinct','(`self.FocusReserve`)','(`KismetMathLibrary.SelectFloat` 1.0 0.0 (`self.Focusing`))','(`self.StateCode`)','(`self.PerfectFlash`)')
    out+=setv('Track','(`self.ActiveSpecies`)','(`KismetMathLibrary.SelectFloat` 1.0 0.0 concealed)','(`KismetMathLibrary.SelectFloat` 1.0 0.0 (> (`self.LinkTime`) 0.0))','(`self.TargetMode`)')
    out+=setv('Sight','(`self.FlyX`)','(`self.FlyY`)','(`self.FlyZ`)','(`KismetMathLibrary.SelectFloat` 0.0 1.0 liveTarget)')
    return out

def complete():
    text=f"""
  (if (and (and done (== classic false)) (and (< (`self.SparkTime`) 0.01) (< (`self.HerdFlash`) 0.01)))
    (bind timely (<= (`self.RunTime`) {pick([v[2] for v in OUTINGS])}))
    (if (or (and (or lowMeadow herd) timely) (or (and airHunt (> (`self.Perfects`) 0.0)) (and highTrail (> (`self.ChainBest`) 1.0))))
      (set `self.BonusTwo` 1.0))
    (bind cleanDrive (and (> (`self.Deliveries`) 0.0) (< (`self.BadDrives`) 1.0)))
    (if (or (or (and (== (`self.Stage`) 1.0) (< (`self.Misses`) 1.0)) (and sneakHunt (>= (`self.StealthCatches`) (`self.Goal`)))) (or (and herd cleanDrive) (and timely (or airHunt highTrail))))
      (set `self.BonusThree` 1.0))
    (set `self.StarTotal` (+ 1.0 (`self.BonusTwo`) (`self.BonusThree`)))
"""
    for i in range(1,6):
        text+=f"""    (if (and (== (`self.Stage`) {i}.0) (> (`self.StarTotal`) (`self.Best{i}`)))
      (set `self.Best{i}` (`self.StarTotal`))
      (set `self.SavePending` true))
"""
    return text+"""    (set `self.MenuMode` 2.0)
    (set `self.MenuTime` 0.0)
    (set `self.Winding` false)
    (`KismetSystemLibrary.PrintString` "CHAPTER WON" false true)
    (`KismetSystemLibrary.PrintString` (`KismetStringLibrary.Conv_DoubleToString` (`self.StarTotal`)) false true))
"""
