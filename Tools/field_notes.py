"""UE SaveGame, field guide input and deterministic reader checks for BP_Kitten."""
import unreal as u

SAVE='/Game/Trail/BP_FieldNotes'

def make_save_class():
    lib,editor=u.EditorAssetLibrary,u.BlueprintEditorLibrary
    if not lib.does_asset_exist(SAVE):
        factory=u.BlueprintFactory()
        factory.set_editor_property('parent_class',u.SaveGame)
        notes=u.AssetToolsHelpers.get_asset_tools().create_asset('BP_FieldNotes','/Game/Trail',u.Blueprint,factory)
        assert notes and editor.add_member_variable(notes,'FoundCount',editor.get_basic_type_by_name('double'))
        editor.compile_blueprint(notes)
        assert lib.save_loaded_asset(notes,False)
    assert lib.load_blueprint_class(SAVE)

def initialize():
    return """
  ; Smoke tests never read or advance a player's collection.
  (bind probe (`KismetSystemLibrary.ParseParam` options "ReadNotes"))
  (set `self.Tour` (`KismetSystemLibrary.ParseParam` options "NotesTour"))
  (set `self.FreshGuide` (`KismetSystemLibrary.ParseParam` options "FreshGuide"))
  (set `self.Trial` (or (or (`self.TestRun`) probe) (or (`self.FreshGuide`) (or (`KismetSystemLibrary.ParseParam` options "HuntLeap") (or (`KismetSystemLibrary.ParseParam` options "RoofKeys") (`KismetSystemLibrary.ParseParam` options "TrailKeys"))))))
  (set `self.NoteSlot` "WindbellFieldNotes")
  (if (`self.Trial`) (set `self.NoteSlot` "WindbellFieldNotes_Automation"))
  (set `self.FoundCount` 0.0)
  (if (or probe (== (`self.Trial`) false))
    (bind exists (`GameplayStatics.DoesSaveGameExist` (`self.NoteSlot`) 0))
    (if exists
      (bind loaded (`GameplayStatics.LoadGameFromSlot` (`self.NoteSlot`) 0))
      (bind notes (cast `/Game/Trail/BP_FieldNotes` loaded))
      (if (`KismetSystemLibrary.IsValid` notes)
        (set `self.FoundCount` (`KismetMathLibrary.FClamp` (`/Game/Trail/BP_FieldNotes.FoundCount` notes) 0.0 6.0)))))
  (set `self.Sheet` (`KismetMathLibrary.FMax` 0.0 (- (`self.FoundCount`) 1.0)))
  (`KismetSystemLibrary.PrintString` "NOTES LOADED" false true)
  (`KismetSystemLibrary.PrintString` (`KismetStringLibrary.Conv_DoubleToString` (`self.FoundCount`)) false true)
"""

def unlock():
    # The trail is linear, so a high-water mark restores every earned page and never relocks one on R.
    return """
    (set `self.Sheet` (- (`self.TagCount`) 1.0))
    (if (> (`self.TagCount`) (`self.FoundCount`))
      (set `self.FoundCount` (`self.TagCount`))
      (set `self.EntryNotice` 1.0)
      (`KismetSystemLibrary.PrintString` "NOTES DISCOVERED" false true)
      (if (or (`self.TestRun`) (== (`self.Trial`) false))
        (bind newSave (`GameplayStatics.CreateSaveGameObject` "/Game/Trail/BP_FieldNotes.BP_FieldNotes_C"))
        (bind data (cast `/Game/Trail/BP_FieldNotes` newSave))
        (if (`KismetSystemLibrary.IsValid` data)
          (set `/Game/Trail/BP_FieldNotes.FoundCount` data (`self.FoundCount`))
          (bind saved (`GameplayStatics.SaveGameToSlot` data (`self.NoteSlot`) 0))
          (if saved (`KismetSystemLibrary.PrintString` "NOTES SAVED" false true))
          (if (== saved false) (`KismetSystemLibrary.PrintString` "NOTES SAVE FAILED" true true)))))
"""

def input_tick():
    return """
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
      (if (and pasteKey (< (`self.Sheet`) (`self.FoundCount`)))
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
  (`KismetMaterialLibrary.SetVectorParameterValue` "@CHASE@" "Album" (`KismetMathLibrary.MakeColor` (`self.BookAlpha`) (`self.Sheet`) (`self.FoundCount`) 1.0))
  (`KismetMaterialLibrary.SetVectorParameterValue` "@CHASE@" "Leaf" (`KismetMathLibrary.MakeColor` (`self.Direction`) (`self.TurnPct`) (`self.PastePct`) 1.0))
  (set `self.BookHeld` bookKeyHeld)
  (set `self.PasteHeld` pasteKeyHeld)
  (set `self.NextHeld` nextKeyHeld)
  (set `self.BackHeld` backKeyHeld)
  (bind browsing (or (`self.Reading`) (> (`self.BookAlpha`) 0.001)))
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

