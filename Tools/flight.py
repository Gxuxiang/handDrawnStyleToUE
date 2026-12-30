"""Per-species motion in centimetres. Each orbit repeats on its own clock."""
from math import tau

# Order follows the six entries in the butterfly journal. Radii are the
# horizontal and vertical tolerances about the raised paw, not the whole cat.
#       seconds   hitXY   hitZ   alarmRange  wing rad/s   flap degrees
PROFILE = [
    (5.30,         72,    54,    248,        21,          41),
    (4.70,         65,    50,    270,        25,          49),
    (3.65,         60,    46,    284,        28,          51),
    (3.18,         55,    43,    300,        23,          55),
    (2.92,         50,    39,    314,        30,          47),
    (2.60,         46,    36,    332,        33,          56),
]

def choose(items, index='(`self.TagCount`)'):
    v=items[-1]
    for i in range(len(items)-2,-1,-1):
        v=f'(`KismetMathLibrary.SelectFloat` {items[i]} {v} (< {index} {i}.5))'
    return v

def profile(col,index='(`self.TagCount`)'):
    return choose([str(float(row[col])) for row in PROFILE],index)

def curve(index='(`self.TagCount`)',time='(`self.FlightTime`)',prefix=''):
    import re
    text=f"""
  (bind phase (* (`self.FlightTime`) {choose([str(round(tau/r[0],7)) for r in PROFILE])}))
  (bind sine (`KismetMathLibrary.Sin` phase))
  (bind cosine (`KismetMathLibrary.Cos` phase))
  (bind twice (`KismetMathLibrary.Sin` (* 2.0 phase)))
  ; Tie the orange butterfly's wave height to its lateral position, so
  ; it traces the same hills in either direction. The blue one crosses
  ; its own path at the centre, using twice the phase instead.
  (bind ripple (`KismetMathLibrary.Sin` (* 5.6 sine)))
  ; Long rests near the two extremes of the rose swallowtail's sideways dash.
  (bind hover (`KismetMathLibrary.Sin` (* 1.54 sine)))
  ; The eye-spot's orbit expands as it rises; the last butterfly accelerates
  ; near the middle of the pass, glides at the far end and dives back.
  (bind radius (+ 0.74 (* -0.26 sine)))
  (bind sweep (+ phase (* 0.68 sine)))
  (bind drift (`KismetMathLibrary.Sin` sweep))
  (bind glideZ (`KismetMathLibrary.Cos` sweep))
  (bind offX {choose(['(* 31.0 cosine)','(* 10.0 cosine)','(* 30.0 twice)','(* 21.0 cosine)','(* 42.0 radius twice)','(* 33.0 drift glideZ)'])})
  (bind offY {choose(['(* 52.0 sine)','(* 64.0 sine)','(* 63.0 sine)','(* 66.0 hover)','(* 62.0 radius (`KismetMathLibrary.Cos` (* 2.0 phase)))','(* 78.0 drift)'])})
  (bind offZ {choose(['(* 9.0 cosine)','(* 29.0 ripple)','(* 34.0 twice)','(+ (* 10.0 twice) (* 26.0 cosine cosine))','(* -45.0 sine)','(+ 10.0 (* -32.0 glideZ) (* -21.0 drift))'])})
"""
    text=text.replace('(`self.TagCount`)',index).replace('(`self.FlightTime`)',time)
    return re.sub(r'\b(phase|sine|cosine|twice|ripple|hover|radius|sweep|drift|glideZ|offX|offY|offZ)\b',lambda m:prefix+m[0],text)

def motion():
    return f"""
  ; A page can be read mid-flight. FlightTime advances only while chasing.
  (set `self.FlightTime` (+ (`self.FlightTime`) dt))
{curve()}  (bind panic (`KismetMathLibrary.Sin` (* 2.53 (`self.Alarm`))))
  (set `self.FlyX` (+ atX offX (* 58.0 panic)))
  (set `self.FlyY` (+ atY offY (* 93.0 panic (`KismetMathLibrary.Cos` seed))))
  (set `self.FlyZ` (+ atZ offZ (* 113.0 panic)))
  (bind scareRadius {profile(3)})
  (bind catchRadius {profile(1)})
  (bind catchHeight {profile(2)})
"""

def wings():
    # Swap at the hidden part of the capture flash. The cinematic must keep
    # showing the insect just caught, even though the score already advanced.
    idx='(`self.VisibleSpecies`)'
    parts=['''  ; Species wing swap
  (if (and (and classic (== done false)) (and (< (`self.SparkTime`) 0.82) (!= (`self.VisibleSpecies`) (`self.TagCount`))))
    (set `self.VisibleSpecies` (`self.TagCount`))''']
    for i in range(len(PROFILE)):
        parts.append(f'    (if (== {idx} {i}.0)')
        for side in 'LR':
            name=f'SM_Wing{side}{i+1:02}'
            parts.append(f'      (`StaticMeshComponent.SetStaticMesh` (`self.Wing{side}`) "/Game/Trail/Meshes/{name}.{name}")')
        parts.append('    )')
    parts.append(f"""  )
  (bind wingSpeed {profile(4,idx)})
  (bind wingSpan {profile(5,idx)})
  (bind wingBeat (* t wingSpeed))
  ; The gold swallowtail holds its wings wide on the slow part of the pass.
  (bind goldBeat (`KismetMathLibrary.FClamp` (+ 0.70 (* 0.72 cosine)) 0.10 1.0))
  (bind wingEffort (`KismetMathLibrary.SelectFloat` goldBeat 1.0 (> {idx} 4.5)))
  (bind flap (+ 9.0 (* wingEffort wingSpan (`KismetMathLibrary.Sin` wingBeat))))
  (bind rollFlutter (* 11.0 (`KismetMathLibrary.Sin` (* 0.21 wingBeat))))
  (`SceneComponent.K2_SetRelativeRotation` (`self.Flutter`) (`KismetMathLibrary.MakeRotator` rollFlutter 11.0 (* -0.25 offY)) false false)""")
    return '\n'.join(parts)

