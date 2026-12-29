# Check the current asset pack layout without loading UE or changing files.
$root = Join-Path (Split-Path -Parent $PSScriptRoot) 'Content/StylizedCreaturesBundle'
$required = @(
    'Animations/Cat/A_Cat_Combat_Stun.uasset'
    'Animations/Cat/A_Cat_Combat_Unarmed_Attack.uasset'
    'Animations/Cat/A_Cat_Combat_Unarmed_Attack01.uasset'
    'Animations/Cat/A_Cat_Idle01.uasset'
    'Animations/Cat/A_Cat_Jump_End.uasset'
    'Animations/Cat/A_Cat_Jump_Start.uasset'
    'Animations/Cat/A_Cat_Run_Forward.uasset'
    'Animations/Cat/A_Cat_Walk_Forward.uasset'
    'Animations/Cat/A_Cat_idle.uasset'
    'Materials/Instances/Cat/MI_Cat_Rd.uasset'
    'Materials/M_Base_Master.uasset'
    'Meshes/Cat/PA_Cat.uasset'
    'Meshes/Cat/SKEL_Cat.uasset'
    'Meshes/Cat/SK_Cat.uasset'
    'Textures/Cat/T_Cat_E.uasset'
    'Textures/Cat/T_Cat_N.uasset'
    'Textures/Cat/T_Cat_ORM.uasset'
    'Textures/Cat/T_Cat_Rd_D.uasset'
)
$missing = @($required | Where-Object {
    $item = Get-Item -LiteralPath (Join-Path $root $_) -ErrorAction SilentlyContinue
    -not $item -or $item.PSIsContainer -or $item.Length -eq 0
})
if ($missing.Count -gt 0) {
    Write-Warning "Missing or empty cat assets in $root"
    $missing | ForEach-Object { Write-Output "  $_" }
    exit 1
}
Write-Output "OK - all $($required.Count) cat asset files found in $root"
