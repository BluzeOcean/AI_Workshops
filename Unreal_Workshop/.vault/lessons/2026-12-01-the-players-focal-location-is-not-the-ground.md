# The player's focal location is not a point on the ground

**Status:** active

**Date:** 2026-12-01

**Symptom:** A screen-space marquee selected nothing, ever. The function that turned the
rectangle into a region of the world returned "no region" every time, and the code
around it looked correct.

The line at fault read:

```cpp
// The ground the camera is looking at: the focal point is where the crosshair
// meets the world, and its height is the plane the marquee is dropped onto.
const float GroundZ = Controller->GetFocalLocation().Z;
```

**Cause:** `APlayerController::GetFocalLocation()` is **the pawn's location**:

```cpp
FVector APlayerController::GetFocalLocation() const
{
    if (GetPawnOrSpectator())
    {
        return GetPawnOrSpectator()->GetActorLocation();
    }
    else
    {
        return GetSpawnLocation();
    }
}
```

For an RTS camera that is the **camera pawn's** own location — and for a camera on a
spring arm, that is up in the air, not where the crosshair meets the world.

Worse, the deprojected ray starts at the **camera's** location, not the pawn's. So the
intersection with "the plane at the pawn's height" was at distance zero, every corner
was skipped by a `Distance <= 0` guard, and the function reported that the rectangle did
not reach the ground. A marquee over the sky is not a selection — but neither was a
marquee over the map.

**Fix:** find the ground by **tracing**, not by asking the controller where it is.
Trace the ray through the middle of the screen against the world, and use the hit's Z.
Trace only what is ground — an object-type query for `ECC_WorldStatic` — or a unit
standing in the way becomes the "ground". Fall back to a trace straight down from the
camera, which is still over the map when the camera is looking at the sky.

A corner that points over the horizon has no ground under it. Give it the far edge of
the search instead of skipping it, or the region is smaller than the rectangle the
player drew.

**Applies when:** a screen rectangle is turned into a world region; the camera's height
is used as the ground; a picking helper returns nothing under a camera on a boom.
