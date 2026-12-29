"""Build the authored source meshes for the UE editor bake."""
import land, village, courier, flora, artkit
for module in (land, village, courier, flora):
    module.build()
artkit.export()
