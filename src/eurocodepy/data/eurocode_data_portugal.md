# eurocode_data_portugal (CSV, JSON, XLSX): the municipalities of Portugal

One row per municipality (concelho), with the zones the Portuguese national annexes give to it. The files carry the same data.

## `ZonaVento` is the wind zone of the municipality, not always the zone of a point

The national annex of EN 1991-1-4 has two zones only: **A** (most of the territory) and **B** (the archipelagos, a coastal strip 5 km wide, and altitudes above 600 m).
The zone of a point depends on its altitude and on its distance to the sea, so a municipality is classified once and the point decides:

| Value | Meaning | Zone of a point |
|---|---|---|
| `Zona A` | mainland, highest point of the municipality below 600 m, no coast | A |
| `Zona B` | the Azores and Madeira, or a mainland municipality whose highest point is 600 m or more (resolved with `Alt_Max`) | B (the islands always; on the mainland, B is exact only above 600 m: below it the point may be A) |
| `Zona C` | a municipality with a coast | B if the point is 5 km or less from the coastline or at 600 m or more, A otherwise |

`Zona D` is not a value of this file. (The shapefile of ECLoads uses it for a municipality with neither coast nor relief, which is `Zona A`, or B at 600 m or more; here that is
already resolved with `Alt_Max`.) For a point, ECLoads (`build_location_data`) applies the altitude and the distance and is the exact result; the municipality value of this
file is the zone for the worst point of the municipality (`Zona B`) or a classification (`Zona C`).
