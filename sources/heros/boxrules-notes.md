# Box drawings

Set the row pitch to one em, tracking to zero and empty cells to an em space.
The 24 rules and the block elements then share the square from 0 to 1000 on
both axes in both slants. Their centers stay at (500,500) under condensation.
The stroke thickens with weight and grade and opens up for display sizes.
Only its thickness varies. The shortest independent straight at an arc is 156
units long, enough for a clean match against an adjacent rule.

In 0.700 the light rules at Regular had their center at y=380. The double
horizontal and dashed vertical were on different grids again. The old Thin
condensed display widths of ─ and │ were 693 and 515 respectively, enough
to displace a crossing by nearly a fifth of an em in a single cell. The 24
characters have no additional unencoded alternate, variant or assembly role
in the source fonts. The separate MATH rule and extender designs keep their
own metrics.

| Code | Sign | Review and drawing decision |
| --- | --- | --- |
| 2500 | ─ | Run clean to both side edges on the block midline. |
| 2502 | │ | Extend from the bottom of the block to its top with equal bearings. |
| 2506 | ┆ | The former 433-unit pitch and near-joined dashes upset columns. Give each seam two half spaces, together equal to one interior gap. |
| 250C | ┌ | Center the elbow and cut the interior turn square. |
| 2510 | ┐ | Match the right downstroke to the right column, irrespective of width. |
| 2514 | └ | Keep the foot level with the center of the adjoining horizontal. |
| 2518 | ┘ | Reflect both inside and outside turns to close the frame exactly. |
| 251C | ├ | Continue the left upright past a full-thickness right spur. |
| 2524 | ┤ | Meet a left rule with a single flat-backed junction. |
| 252C | ┬ | Keep the roof unbroken across the centered downstroke. |
| 2534 | ┴ | Match the opposite tee at the bottom of a column. |
| 253C | ┼ | Cut four equal square recesses in one contour, eliminating joint overlaps. |
| 2550 | ═ | Replace the 838-unit pitch. Keep two full-width rules and a clear, weight-sensitive gap centered on the light rule. |
| 256D | ╭ | Give the outer and inner radii a common center and vertical entry. |
| 256E | ╮ | Preserve the horizontal tangent on the left of the bend. |
| 256F | ╯ | Match the lower return both to the left rule and to the upright above. |
| 2570 | ╰ | Keep the interior counter round even at the heaviest caption corner. |
| 2571 | ╱ | Clip a 45-degree stroke to the tile, preserving two short cuts at each corner. |
| 2572 | ╲ | Match the rising diagonal at either a horizontal or a vertical reflection. |
| 2573 | ╳ | The old cross had a swollen center. Use the exact intersection cuts of the two diagonals. |
| 2574 | ╴ | Include half a pen beyond the center to finish the left rule square. |
| 2575 | ╵ | End the upper stroke at the same depth as a square lower turn. |
| 2576 | ╶ | Mirror the left stop so a right-hand beginning has equal apparent length. |
| 2577 | ╷ | Match the upper and lower stops about the block center. |

## Proof

Use adjacent rules rather than word spaces to check all seams. In these strips
each character occupies an em by an em.

```text
┌─┬─┐╭───╮
├─┼─┤│┆┆┆│
└─┴─┘╰───╯
╶───╴═════
╷╷╷╷╷╷╷╷╷╷
╵╵╵╵╵╵╵╵╵╵
╱╲╱╲╱╲╱╲╱╲
╲╱╲╱╲╱╲╱╲╱
╳╳╳╳╳╳╳╳╳╳
```

The tests compare edge coordinates after production quadratic conversion on
all 72 masters. Unhinted FreeType proofs at 12, 15, 16, 22, 29, 32 and 49 ppem
also checked the adjoining pixels of the square grid at Thin condensed display,
Regular and Black condensed caption. Automatic grid fitting can shift a stroke
by part of a pixel when it rounds the bearings of neighboring glyphs differently.
