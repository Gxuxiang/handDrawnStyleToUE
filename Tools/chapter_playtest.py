"""Input-only smoke tests for the five outings. Run at a fixed 30 fps."""


def _commands(sequence):
    out = []
    for item in sequence:
        if isinstance(item, float):
            out.append(f'(`KismetSystemLibrary.Delay` {item})')
        elif item == 'HoldCharge':
            # UE 5.9's Input.-key flushes *all* injected keys, including Space.
            # Latch the charge like the tour bot while testing key-up events.
            out.append('(set `self.Winding` true)')
        elif item.startswith('#'):
            name = item[1:]
            value = (f'(.{name[-1].lower()} (`self.K2_GetActorLocation`))'
                     if name in ('PosX', 'PosZ') else f'(`self.{name}`)')
            if name.startswith(('Flowers', 'Cover')):
                value = f'(.{name[-1].lower()} (`SceneComponent.K2_GetComponentLocation` (`self.{name[:-1]}`)))'
            out += [f'(`KismetSystemLibrary.PrintString` "KEYS {name}" false true)',
                    f'(`KismetSystemLibrary.PrintString` (`KismetStringLibrary.Conv_DoubleToString` {value}) false true)']
        elif item in ('Shot', 'Quit'):
            out.append(f'(`KismetSystemLibrary.ExecuteConsoleCommand` "{item}")')
        elif item.startswith(('+', '-')):
            value = ' 1' if item[0] == '+' else ''
            out.append(f'(`KismetSystemLibrary.ExecuteConsoleCommand` "Input.{item[0]}key {item[1:]}{value}")')
        else:
            out.append(_commands(['+' + item, .07, '-' + item]))
    return '\n    '.join(out)


def tests():
    # These taps drive the real controller. The south-facing jump avoids
    # both butterflies so a catch cinematic cannot change the timing.
    keys = [
        1.1, 'Shot', 'A', .38, '#Pick', 'D', .32, '#Pick',
        'Two', .34, 'Three', .59, 'Shot', 'Enter', .32,
        '+Q', '+LeftShift', '+S', .48, 'Shot', '#FocusReserve',
        '-S', '-LeftShift', '-Q', .12,
        '+SpaceBar', .27, 'RightMouseButton', '-SpaceBar', .24, 'R', .28,
        '+S', '+SpaceBar', .20, '-SpaceBar', '-S', .10, '+D', 'SpaceBar',
        .06, 'Shot', '-D', .46, '+S', '+SpaceBar', .18, '-SpaceBar', '-S',
        .61, '#ChainBest', 'Shot',
        'B', 1.26, 'Shot', 'B', .34, 'M', .31, 'Five', .61, 'Shot', 'Enter', .27,
        # Align just west of the first butterfly and drive it east.
        '+W', .62, '-W', '+D', .29, '+LeftShift', .37, 'Shot',
        '-LeftShift', '-D', 1.25, '#TagCount', 'Shot', 'R', .25,
        # Cross the butterfly quietly and sprint away from the flowerbed.
        '+LeftControl', '+D', 3.88, '-D', '-LeftControl', '+LeftShift', '+A',
        .22, '-A', '-LeftShift', .26, '#BadDrives', 'Shot', .38, 'Quit'
    ]
    read = [
        1.32, 'Shot', 'B', 1.45, 'Shot', 'D', .33, 'Shot', 1.58, 'Shot',
        'D', 1.93, '#Sheet', 'Shot', 'B', .41, 'Shot', .25, 'Quit'
    ]
    # Exercise heading changes at the +/-180 seam, a released key while
    # charging, a short correction at full power, takeoff and a full U-turn.
    direction = ['#AimX', '#AimY']
    aim = [
        .55, 'Three', .35, 'Enter', .25,
        'HoldCharge', '+S', .46, '-S', *direction,
        '+D', .23, '-D', .06, *direction, 'Shot',
        .65, *direction, 'Shot',
        '+D', .06, '-D', .13, *direction, '#AimEndX', '#AimEndY', 'Shot',
        '+SpaceBar', .40, '-SpaceBar', .09, '#LeapX', '#LeapY', 'Shot', .65,
        # Reuse the same bearing against the trail boundary.
        '+SpaceBar', .24, '#AimEndX', '#AimEndY', .97, '#AimEndX', '#AimEndY',
        'RightMouseButton', '-SpaceBar', .22,
        # All input here is via the controller. Face south, then turn north.
        'R', .29, '+S', .12, '-S', .09, '+SpaceBar', '+W', .48, *direction, 'Shot',
        .71, *direction, 'Shot', 'RightMouseButton', '-W', '-SpaceBar',
        .33, 'Quit'
    ]
    # No automation controller here. Capture on the same flower strip as
    # the reported miss, first with a jump and then with a normal tap.
    window = ['#CatchCue', '#StateCode', 'Shot']
    captures = [
        .65, 'Two', .74, 'Shot', 'Enter', .29,
        '+A', .04, '-A', .08, '+SpaceBar', .53, *window, .04, '-SpaceBar',
        .71, '#TagCount', '#CatchCue', 'Shot', .12,
        '+D', 3.05, '-D', .12, *window, 'SpaceBar', .36, '#TagCount',
        1.94, '#StarTotal', '#StealthCatches', 'Shot',
        # Mark on approach, release Ctrl before the attack.
        'R', .21, '+LeftControl', '+A', 1.34, '#StateCode', 'Shot', .79,
        '-A', '-LeftControl', .12, *window, 'SpaceBar', .46, '#StealthCatches',
        # A single ordinary leap on the east bank, without a second press.
        'M', .29, 'Three', .36, 'Enter', .25, '+A', .04, '-A', .09,
        '+SpaceBar', .84, *window, '-SpaceBar', .73, '#TagCount', '#Perfects',
        # Catch at the windmill and check it cannot also pollinate.
        'M', .29, 'Five', .53, 'Shot', 'Enter', .25,
        '+W', .51, '-W', '+D', .04, '-D', .11, '+SpaceBar', .43, *window,
        '-SpaceBar', 1.25, '#TagCount', '#Deliveries', 'Shot',
        # Walk past the second visitor, herd it home, then jump at the third.
        '+D', 4.55, '-D', .09, '+A', '+LeftShift', .43, '-A', '-LeftShift',
        1.06, '#TagCount', '#Deliveries', 'Shot',
        '+A', 1.76, '-A', '+W', .04, '-W', .08, '+SpaceBar', .45, 'Shot',
        '-SpaceBar', 2.33, '#TagCount', '#Deliveries', '#StarTotal', 'Shot', .31, 'Quit'
    ]
    # Cross the front edge of the picnic rail / stone, then clip the top
    # on descent. Verify the fall during stun and the first step after recovery.
    impact = [.65]
    for level, hold in [('Two', .946), ('Four', .92)]:
        impact += [level, .32, 'Enter', .28, '+W', .04, '-W', .09, '+SpaceBar',
                   hold, '-SpaceBar', .49, '#PosX', '#PosZ', '#StunLeft', 'Shot',
                   .13, '#PosZ', 'Shot', .40, '#PosX', '#PosZ', '#StandZ',
                   '#FallSpeed', '#StunLeft', '#ChainCount', 'Shot',
                   1.0, '#PosZ', '#StunLeft', '+S', .30, '-S', .07, '#PosX', 'Shot', 'M', .24]
    # Sample both flowerbeds and grass patches on ascent, descent and landing.
    anchors = [f'#{mesh}{i}{axis}' for i in (0, 1) for mesh in ('Flowers','Cover') for axis in 'XYZ']
    # Intentionally land on the rail as a positive control.
    impact += ['Two', .32, 'Enter', .28, '+W', .04, '-W', .09, '+SpaceBar',
               .67, '-SpaceBar', .14, *anchors, .31, *anchors, .27, *anchors,
               '#PosZ', '#ChainCount', 'Shot', .30, 'Quit']
    return f"""
  (if (`KismetSystemLibrary.ParseParam` options "ImpactKeys")
    {_commands(impact)})
  (if (`KismetSystemLibrary.ParseParam` options "CaptureKeys")
    {_commands(captures)})
  (if (`KismetSystemLibrary.ParseParam` options "AimKeys")
    {_commands(aim)})
  (if (`KismetSystemLibrary.ParseParam` options "ChapterKeys")
    {_commands(keys)})
  (if (`KismetSystemLibrary.ParseParam` options "ChapterRead")
    (set `self.Sheet` 0.0)
    {_commands(read)})
"""

def tour():
    """Drive the same charging, input, panic and reward checks as the game."""
    out="""
  (if (and (`self.AutoChapter`) (> (`self.MenuMode`) 0.0))
    (if (and (> (`self.MenuTime`) 1.44) (< (`self.MenuTime`) 1.49))
      (`KismetSystemLibrary.ExecuteConsoleCommand` "Shot"))
    (if (and (> (`self.MenuTime`) 1.9) (< (`self.MenuTime`) 2.01))
      (`KismetSystemLibrary.ExecuteConsoleCommand` "Input.+key Enter 1"))
    (if (and (> (`self.MenuTime`) 1.67) (and summary (== (`self.Stage`) 5.0)))
      (`KismetSystemLibrary.ExecuteConsoleCommand` "Quit")))
  (if (and (`self.AutoChapter`) (== (`self.MenuMode`) 0.0))
    (if confirmHeld (`KismetSystemLibrary.ExecuteConsoleCommand` "Input.-key Enter"))
    (if (== (`self.Stage`) 2.0) (`KismetSystemLibrary.ExecuteConsoleCommand` "Input.+key LeftControl 1"))
    (if (== (`self.Stage`) 3.0)
      (`KismetSystemLibrary.ExecuteConsoleCommand` "Input.-key LeftControl")
      ; The second butterfly crosses the rising arc. Reach earlier for it.
      (bind extendAt (`KismetMathLibrary.SelectFloat` 0.425 0.282 (> (`self.TagCount`) 0.0)))
      (if (and (< (`self.Airtime`) extendAt) (> (`self.Airtime`) (- extendAt 0.04)))
        (`KismetSystemLibrary.ExecuteConsoleCommand` "Input.+key SpaceBar 1"))
      (if (and (< (`self.Airtime`) (- extendAt 0.06)) (> (`self.Airtime`) (- extendAt 0.105)))
        (`KismetSystemLibrary.ExecuteConsoleCommand` "Input.-key SpaceBar")))
    (if (and (> (`self.RunTime`) 0.74) (<= (`self.RunTime`) 0.775)) (`KismetSystemLibrary.ExecuteConsoleCommand` "Shot"))
    (if (and (> (`self.ShotLeft`) 0.52) (<= (`self.ShotLeft`) 0.555)) (`KismetSystemLibrary.ExecuteConsoleCommand` "Shot"))
    (if (and (== (`self.Stage`) 5.0) (== (`self.RestartTrail`) false))
      (bind here (`self.K2_GetActorLocation`))
      (bind xHere (.x here))
      (bind yHere (.y here))
      (bind row0 (== (`self.Driven0`) 0.0))
      (bind row1 (and (== row0 false) (== (`self.Driven1`) 0.0)))
      (bind row2 (and (and (== row0 false) (== row1 false)) (== (`self.Driven2`) 0.0)))
      (if (and row1 (>= yHere 2865.0)) (set `self.Leg` 1.0))
      (if (and row2 (and (<= yHere 2381.0) (>= xHere 405.0))) (set `self.Leg` 2.0))
      (bind approach1 (and row1 (< (`self.Leg`) 1.0)))
      (bind approach2 (and row2 (< (`self.Leg`) 2.0)))
      (bind drive (or (and row0 (> xHere -9.0)) (or (and row1 (or (== approach1 false) (< yHere 2320.0))) (and row2 (== approach2 false)))))
"""
    # A controller can only push the butterflies by sprinting from the outside.
    keys={
        'W':'(or (and row0 (<= xHere -9.0)) (and approach2 (< xHere 405.0)))',
        'D':'(or (and row0 (> xHere -9.0)) approach1)',
        'A':'(or (and row1 (== approach1 false)) (and approach2 (> yHere 2381.0)))',
        'S':'(and row2 (== approach2 false))',
        'LeftShift':'drive'}
    for key,pred in keys.items():
        out+=f"""      (if {pred} (`KismetSystemLibrary.ExecuteConsoleCommand` "Input.+key {key} 1"))
      (if (== {pred} false) (`KismetSystemLibrary.ExecuteConsoleCommand` "Input.-key {key}"))
"""
    return out+'    ))\n'
