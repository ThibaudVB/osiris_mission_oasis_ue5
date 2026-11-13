# Medkit

The supplied `SourceAssets/Medkit/medkit.glb` is imported under `/Game/Items/Medkit`.
The original author, source and CC BY 4.0 attribution are recorded in
`SourceAssets/Medkit/ATTRIBUTION.md`. The case is 38 cm wide and its pivot is in
the carrying handle.

Place **BP_Medkit** on the floor. It inherits **BP_Pickup**, with `ItemType=Medkit`,
so the existing **E** interaction, server authority, second inventory slot and
`HasMedKit` variable remain the source of gameplay state. A pickup is placed near
a PlayerStart in `Lvl_FirstPerson`.

`OsirisMedkitCarryComponent` reads the existing replicated `HasMedKit` flag on
each machine. It attaches a collision-free case to `hand_l`, using the animated
MetaHuman Body rather than the hidden mannequin. The separate left-arm pose
blends over locomotion while carrying. The owner sees the same physical case by
looking down toward the left hand. A second left-arm pose raises the case while
crouched so it clears the floor. The camera and first-person meshes are not
reconfigured. The case remains visible when crouching hides the owner's skin.
The right flashlight arm is independent.

The left wrist stays neutral, the fingers close inward around the handle, and
the thumb opposes the grip. The handle crossbar is aligned with the knuckle row
and centred inside the fist, for both standing and crouched carry.

**G** drops the item in the second inventory slot (Medkit or fuse). The flashlight
is kept. The server spawns the original pickup, clears the inventory/HUD flags,
and moves the item down with swept gravity. It settles without rigid-body bounce
and can be picked up again by any player with a free slot. Empty-inventory G has
no effect. The left-arm carry layer fades out when the Medkit is dropped.

After rebuilding C++, run `update_grip_and_drop.py` in Unreal to apply the grip
and drop-class presets to existing assets. `test_drop_multiplayer.py` checks
standing/crouched release, downward-only fall, recovery by another player, fuse
drop, empty G, flashlight preservation, and the return to normal locomotion.
Reports and captures: `Saved/InventoryDrop/PIE`.

Characters now start with `HasMedKit=false`, consistent with an empty inventory.
The existing `Revive` function consumes the medkit and now also frees the second
slot; the carried case disappears on all machines.

Rebuild native code with `Lancer_Osiris.ps1 -BuildOnly` while the editor is closed.
`prepare_model.py` runs with standard Python. Run `medkit_setup.install_all()`
inside a full UE editor with `Scripts/Medkit` on `sys.path` to reproduce setup.
`test_multiplayer.py` exercises pickup, replication, running, crouching and
consumption in two-player PIE. `test_owner_view.py` captures the physical owner
view. Reports and screenshots are written to `Saved/Medkit`.

`Config/DefaultEditorSettings.ini` reserves Escape for game pause during PIE and
moves the editor StopPlaySession command to **Shift+Escape**.
