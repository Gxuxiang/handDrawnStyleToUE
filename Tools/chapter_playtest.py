"""Input-only smoke tests for the five outings. Run at a fixed 30 fps."""


def _commands(sequence):
    out = []
    for item in sequence:
        if isinstance(item, float):
            out.append(f'(`KismetSystemLibrary.Delay` {item})')
        elif item.startswith('#'):
            name = item[1:]
            out += [f'(`KismetSystemLibrary.PrintString` "KEYS {name}" false true)',
                    f'(`KismetSystemLibrary.PrintString` (`KismetStringLibrary.Conv_DoubleToString` (`self.{name}`)) false true)']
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
    return f"""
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
      (if (and (< (`self.Airtime`) 0.347) (> (`self.Airtime`) 0.304))
        (`KismetSystemLibrary.ExecuteConsoleCommand` "Input.+key SpaceBar 1"))
      (if (and (< (`self.Airtime`) 0.29) (> (`self.Airtime`) 0.24))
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
