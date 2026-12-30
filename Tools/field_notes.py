"""Save independently earned species, records and album UI input."""
import unreal as u
from chapters import DBLS
from flight import choose

SAVE='/Game/Trail/BP_FieldNotes'

def make_save_class():
    lib,editor=u.EditorAssetLibrary,u.BlueprintEditorLibrary
    if not lib.does_asset_exist(SAVE):
        factory=u.BlueprintFactory()
        factory.set_editor_property('parent_class',u.SaveGame)
        notes=u.AssetToolsHelpers.get_asset_tools().create_asset('BP_FieldNotes','/Game/Trail',u.Blueprint,factory)
    else:
        notes=lib.load_asset(SAVE)
    editor.compile_blueprint(notes)
    defaults=u.get_default_object(editor.generated_class(notes))
    dirty=False
    for name in ('Version FoundCount '+DBLS).split():
        try: defaults.get_editor_property(name)
        except Exception:
            assert editor.add_member_variable(notes,name,editor.get_basic_type_by_name('double')), name
            dirty=True
    if dirty:
        editor.compile_blueprint(notes)
        assert lib.save_loaded_asset(notes,False)
    assert lib.load_blueprint_class(SAVE)

def page(index):
    return choose([f'(`self.Page{i}`)' for i in range(6)],index)

def initialize():
    out="""
  (bind probe (`KismetSystemLibrary.ParseParam` options "ReadNotes"))
  (bind restoreChapters (`KismetSystemLibrary.ParseParam` options "ChapterRead"))
  (set `self.ChapterTest` (or (`KismetSystemLibrary.ParseParam` options "ChapterTest") (or restoreChapters (or (`KismetSystemLibrary.ParseParam` options "ChapterKeys") (or (`KismetSystemLibrary.ParseParam` options "CaptureKeys") (or (`KismetSystemLibrary.ParseParam` options "AimKeys") (`KismetSystemLibrary.ParseParam` options "ImpactKeys")))))))
  (set `self.Tour` (`KismetSystemLibrary.ParseParam` options "NotesTour"))
  (set `self.FreshGuide` (`KismetSystemLibrary.ParseParam` options "FreshGuide"))
  (set `self.Trial` (or (`self.ChapterTest`) (or (or (`self.TestRun`) probe) (or (`self.FreshGuide`) (or (`KismetSystemLibrary.ParseParam` options "HuntLeap") (or (`KismetSystemLibrary.ParseParam` options "RoofKeys") (`KismetSystemLibrary.ParseParam` options "TrailKeys")))))))
  (set `self.NoteSlot` "WindbellFieldNotes")
  (if (`self.Trial`) (set `self.NoteSlot` "WindbellFieldNotes_Automation"))
  (if (`self.ChapterTest`) (set `self.NoteSlot` "WindbellChapters_Automation"))
  (set `self.FoundCount` 0.0)
  (if (or restoreChapters (or probe (== (`self.Trial`) false)))
    (bind exists (`GameplayStatics.DoesSaveGameExist` (`self.NoteSlot`) 0))
    (if exists
      (bind loaded (`GameplayStatics.LoadGameFromSlot` (`self.NoteSlot`) 0))
      (bind notes (cast `/Game/Trail/BP_FieldNotes` loaded))
      (if (`KismetSystemLibrary.IsValid` notes)
        (set `self.FoundCount` (`KismetMathLibrary.FClamp` (`/Game/Trail/BP_FieldNotes.FoundCount` notes) 0.0 6.0))
"""
    for name in DBLS.split():
        v=f'(`/Game/Trail/BP_FieldNotes.{name}` notes)'
        if name.startswith('Page'):
            v=f'(`KismetMathLibrary.SelectFloat` 1.0 {v} (and (< (`/Game/Trail/BP_FieldNotes.Version` notes) 1.0) (> (`self.FoundCount`) {name[-1]}.0)))'
        out+=f'        (set `self.{name}` {v})\n'
    out+="""      )))
  (set `self.Sheet` 0.0)
"""
    for i in range(6):
        out+=f'  (if (> (`self.Page{i}`) 0.5) (set `self.Sheet` {i}.0))\n'
    return out+"""
  (`KismetSystemLibrary.PrintString` "NOTES LOADED" false true)
  (`KismetSystemLibrary.PrintString` (`KismetStringLibrary.Conv_DoubleToString` (`self.FoundCount`)) false true)
  (if restoreChapters
    (`KismetSystemLibrary.PrintString` "TOTAL STARS" false true)
    (`KismetSystemLibrary.PrintString` (`KismetStringLibrary.Conv_DoubleToString` (+ (`self.Best1`) (`self.Best2`) (`self.Best3`) (`self.Best4`) (`self.Best5`))) false true))
"""

def save():
    # Use one write site at the end of the tick for catches and score changes.
    out="""
  (if (`self.SavePending`)
    (set `self.SavePending` false)
    (if (or (`self.AutoChapter`) (or (`self.TestRun`) (== (`self.Trial`) false)))
      (bind newSave (`GameplayStatics.CreateSaveGameObject` "/Game/Trail/BP_FieldNotes.BP_FieldNotes_C"))
      (bind data (cast `/Game/Trail/BP_FieldNotes` newSave))
      (if (`KismetSystemLibrary.IsValid` data)
        (set `/Game/Trail/BP_FieldNotes.Version` data 2.0)
"""
    for name in ('FoundCount '+DBLS).split():
        out+=f'        (set `/Game/Trail/BP_FieldNotes.{name}` data (`self.{name}`))\n'
    return out+"""
        (bind saved (`GameplayStatics.SaveGameToSlot` data (`self.NoteSlot`) 0))
        (if saved (`KismetSystemLibrary.PrintString` "NOTES SAVED" false true))
        (if (== saved false) (`KismetSystemLibrary.PrintString` "NOTES SAVE FAILED" true true)))))
"""

def unlock():
    out=f"""
    (set `self.Sheet` (`self.ActiveSpecies`))
    (if (< {page('(`self.Sheet`)')} 0.5)
      (set `self.FoundCount` (+ (`self.FoundCount`) 1.0))
      (set `self.EntryNotice` 1.0)
      (set `self.SavePending` true)
      (`KismetSystemLibrary.PrintString` "NOTES DISCOVERED" false true)
"""
    for i in range(6):
        out+=f'      (if (== (`self.Sheet`) {i}.0) (set `self.Page{i}` 1.0))\n'
    return out+'    )\n'

def input_tick():
    mask='(+ '+' '.join(f'(* {2**i}.0 (`self.Page{i}`))' for i in range(6))+')'
    return f"""
  (bind bookKeyHeld (`PlayerController.IsInputKeyDown` pc (struct :`KeyName` "B")))
  (bind backKeyHeld (or (`PlayerController.IsInputKeyDown` pc (struct :`KeyName` "A")) (`PlayerController.IsInputKeyDown` pc (struct :`KeyName` "Left"))))
  (bind nextKeyHeld (or (`PlayerController.IsInputKeyDown` pc (struct :`KeyName` "D")) (`PlayerController.IsInputKeyDown` pc (struct :`KeyName` "Right"))))
  (bind pasteKeyHeld (`PlayerController.IsInputKeyDown` pc (struct :`KeyName` "SpaceBar")))
  (bind bookKey (and bookKeyHeld (== (`self.BookHeld`) false)))
  (bind pasteKey (and pasteKeyHeld (== (`self.PasteHeld`) false)))
  (bind nextKey (and nextKeyHeld (== (`self.NextHeld`) false)))
  (bind backKey (and backKeyHeld (== (`self.BackHeld`) false)))
  (if bookKey
    (set `self.Reading` (== (`self.Reading`) false))
    (set `self.Winding` false)
    (set `self.HoldTime` 0.0)
    (set `self.TryPounce` false)
    (if (`self.Reading`)
      (set `self.Direction` 0.0)
      (set `self.TurnPct` 0.0)
      (set `self.PastePct` 0.0)
      (set `self.EntryNotice` 0.0)
      (`KismetSystemLibrary.PrintString` "NOTES OPEN" false true))
    (if (== (`self.Reading`) false)
      (`KismetSystemLibrary.PrintString` "NOTES CLOSED" false true)))
  (set `self.BookAlpha` (`KismetMathLibrary.FClamp` (+ (`self.BookAlpha`) (* frame (`KismetMathLibrary.SelectFloat` 4.166667 -4.166667 (`self.Reading`)))) 0.0 1.0))
  (if (and (`self.Reading`) (> (`self.BookAlpha`) 0.98))
    (if (== (`self.Direction`) 0.0)
      (set `self.PastePct` (`KismetMathLibrary.FMin` 1.0 (+ (`self.PastePct`) frame)))
      (if (and pasteKey (> {page('(`self.Sheet`)')} 0.5))
        (set `self.PastePct` 0.0)
        (`KismetSystemLibrary.PrintString` "NOTES STICKER" false true))
      (if (and backKey (> (`self.Sheet`) 0.5)) (set `self.Direction` -1.0))
      (if (and nextKey (< (`self.Sheet`) 4.5)) (set `self.Direction` 1.0)))
    (if (!= (`self.Direction`) 0.0)
      (set `self.TurnPct` (`KismetMathLibrary.FMin` 1.0 (+ (`self.TurnPct`) (* frame 1.25))))
      (if (>= (`self.TurnPct`) 0.99999)
        (set `self.Sheet` (+ (`self.Sheet`) (`self.Direction`)))
        (set `self.Direction` 0.0)
        (set `self.TurnPct` 0.0)
        (set `self.PastePct` 0.0)
        (`KismetSystemLibrary.PrintString` "NOTES PAGE" false true)
        (`KismetSystemLibrary.PrintString` (`KismetStringLibrary.Conv_DoubleToString` (`self.Sheet`)) false true))))
  (`KismetMaterialLibrary.SetVectorParameterValue` "@CHASE@" "Album" (`KismetMathLibrary.MakeColor` (`self.BookAlpha`) (`self.Sheet`) (`self.FoundCount`) {mask}))
  (`KismetMaterialLibrary.SetVectorParameterValue` "@CHASE@" "Leaf" (`KismetMathLibrary.MakeColor` (`self.Direction`) (`self.TurnPct`) (`self.PastePct`) 1.0))
  (bind browsing (or (`self.Reading`) (> (`self.BookAlpha`) 0.001)))
  @MAPINPUT@
  (set `self.BookHeld` bookKeyHeld)
  (set `self.PasteHeld` pasteKeyHeld)
  (set `self.NextHeld` nextKeyHeld)
  (set `self.BackHeld` backKeyHeld)
"""

def keys(seq):
    lines=[]
    for key in seq:
        if isinstance(key,float):
            lines.append(f'(`KismetSystemLibrary.Delay` {key})')
        elif key in ('Shot','Quit'):
            lines.append(f'(`KismetSystemLibrary.ExecuteConsoleCommand` "{key}")')
        else:
            lines.extend([f'(`KismetSystemLibrary.ExecuteConsoleCommand` "Input.+key {key} 1")',
                          '(`KismetSystemLibrary.Delay` 0.08)',
                          f'(`KismetSystemLibrary.ExecuteConsoleCommand` "Input.-key {key}")'])
    return '\n    '.join(lines)

def checks():
    return """  (if (or probe (`self.FreshGuide`))
    """+keys([1.0,'B',.46,'Shot',.86,'Shot','A',.31,'Shot',1.62,'Shot','Right',1.94,'Shot','SpaceBar',.35,'Shot',.84,'B',.36,'Shot',.25,'Quit'])+""")
"""

def victory_check():
    return """    (if (`self.Tour`)
    """+keys([.5,'B',1.37,'Shot']+['A',.34,'Shot',1.57,'Shot']*5+['D',1.91,'Shot','SpaceBar',.31,'Shot',.87,'B',.55])+""")
"""

