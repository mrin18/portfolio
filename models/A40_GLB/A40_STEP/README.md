# A40 automatic • Revision I
## Assembly and retention review

Open **A40_assembly.step** from this folder. This revision replaces Revision H as a complete set. It includes 115 master models, 153 installed components and ten groups. The 11 additional instances are eight case screws, two arbor stops and a ball separator. The centre and fourth wheel now need distinct front and rear bearings. Original numbering is retained wherever possible. The dial, hands, crown and setting idler remain integrated parts.

**Engineering status.** This is a static design study. The geometry review supports further CAD work. Do not release these files for production. Coincident nominal cylinders indicate a proposed fit or a simplified thread envelope. They do not supply a retention force. The model does not specify limits, fits, material grades, thread profiles or adhesive joints. It does not establish the running rate, power reserve or water resistance.

## Reading the tests

- A40_Sections.png compares three actual sections through the previous and revised solids. Take a section at Y = 13 for the upper rotor rivet, Y = 2.30 for the yoke pivot and Y = 0 for the minute wheel, stem and crown.
- Interference.csv records 688 solid intersection checks from the reimported assembly. All 11,628 unordered pairs were screened. Pairs with at most 0.000001 mm of bounding box overlap on any axis were excluded. None of the remaining checks reported a common solid volume above 0.00000001 mm³. All 153 imported solids passed the kernel validity test. Touching or separated parts can still be mechanically incorrect.
- Clearances.csv gives seven hand height checks and selected surface distances. Heights bound the full rotation of the flat rigid hands at the nominal axial positions. The seconds sweep uses a 3.75 mm radius around its own pivot. The other distances apply only to the stored pose. No tolerance, shake, bending, tilt or shock allowance is included.
- Mesh_samples.csv reports 48 angular samples for each of nine isolated external gear pairs. Clearance between teeth cannot prove continuous power transfer. In particular, the approximately 0.0012 mm minimum sampled gap is smaller than the modeled journal play. Review these profiles, pivot clearances and gear engagement together.
- BOM.csv lists quantities. Placements.csv maps instances to masters. Extents.csv records assembled bounding boxes. No full motion or assembly path simulation has been performed.

## Findings and changes

| Area and IDs | Changes in this revision | Remaining validation |
|---|---|---|
| Bearings and bridge 001–031 | The five bridge screws now have a solid web below the slot and matching nominal receiving bores in the mainplate. The separate pillars remain clamped spacers. Front and rear jewel bores match the new pivot diameters. | Set screw engagement, thread relief and clamp load. Specify jewel fits, seating depth and perpendicularity. |
| Barrel 032–040, 301, 303 | Slotted the arbor hub and bridle for tabs on the spring. Added independent stops at both ends of the arbor. Each has 0.03 mm nominal clearance to its bearing. | Fit the rear stop after the lid to avoid trapping the lid. Engineer stop retention, lid fit, spring terminal stress and bridle preload. The relaxed bridle still needs a defined working contact force. |
| Train 041–053 | Added stepped journals and thrust shoulders to the centre, third, fourth, escape, pallet and balance shafts. The centre and seconds shafts keep their hand-side diameters. | The wheel and pinion fits on their staffs require a torque and pull-off specification. Validate axial travel, pivot polishing, oil retention and tooth contact. |
| Escapement 054–058 | The two pallet stones now enter seats in the fork. Added a seat with surrounding material and a locating peg for the roller jewel. | Round stones remain placeholders. Design actual impulse surfaces, banking, safety action and lock. |
| Oscillator 059–069 | Six balance weights have matching holes and short shanks. The hairspring has terminal tabs at the collet and stud. A bridge arm receives the stud and a boss supports the index. | The index is held in one pose. Its adjustment travel, stud attachment, terminal geometry, regulator pins, poise and spring breathing require development. |
| Winding 070–086 | Added sleeve registers, thrust lands, fitted end plugs, a recessed eccentric pin head, cam register, cam pin socket and keyed click anchor. Relieved the pawl tip after finding an overlap with the ratchet. | The corrected pose has a 0.007 mm tip gap. Confirm actual pickup, pawl flexure, return stroke, click preload and reverse blocking. |
| Rotor 087–105, 302 | Added a flange register, central retaining screw and spindle socket, nine-window ball separator and three two-ended rivets through both rotor layers. | Rivets are shown after forming. Validate upset allowance, race grooves, axial capture, ball loading sequence and rotor balance. The flat separator is a concept. |
| Motion works 106–119 | Added registers between the cannon liner, pipe, bush and minute tube and their mating components. Two keeper plugs now enter the posts. Lands reduce the former uncontrolled gear lift. | Specify cannon slipping torque and endshake. The idler's 0.044 mm pins still need a viable process and strength check. |
| Setting 120–131 | Matching opposed flats now provide a rotational drive at the pinion and crown. Lever pivots have heads and lower support lands. The detent spring uses a keyed eye. | The collar and pinion still require a secure joint. The pull lever, yoke and detent need a working travel study. Keep the collar separate during stem insertion. |
| Display 132, 268–274 | Dial feet enter two movement-ring holes and a bezel land locates the dial. The three hand bores match their supports. Both caps have locating pins. The former overlapping hour and seconds sweeps are separated. | Specify dial-foot retention and hand pull-off forces. Check crystal bow, dial relief, shaft tilt and endshake before relying on small nominal gaps. |
| Housing 277–292 | The movement ring seats against the back. The bezel trim has a register. Separate bores locate the crown tube and stem bushing. Tube-to-crown gap is 0.06 mm. The socket leaves 0.10 mm at the stem tip. | Opposed flats provide torque faces only. Specify crown axial retention, stem removal, collar retention, crystal and gasket compression, trim fit and movement-ring support. The cylindrical stem gasket has no validated squeeze. |
| Closure 293–300 | Four front and four rear recessed fasteners align with separate blind holes in the midcase. Two screw lengths share the same nominal 0.60 mm shank diameter. | Front and rear screws are different lengths. Establish tap size, pitch, bottom clearance, seating torque and seal paths. No helical threads are modeled. |

## Assembly access to check first

1. Trial fit the barrel arbor through the drum and separate cover before fitting the removable stops. Trial fit wheel stacks from the free ends of their shafts before closing the bridge.
2. Install keyed spring eyes and the selector levers before seating the headed pins. Fit the minute and setting wheels before their plug retainers. The posts enter the support holes from the working side.
3. Assemble the eccentric support, wheel and captive pin before the cam shoulder closes the recess. Form the weight rivets before fitting the rotor to the watch. Confirm the separator and ball race can be loaded without excessive force.
4. Fit the movement and support rings before closing the case. Confirm stem insertion through the bushing, internal collar installation and subsequent service access. Verify the dial feet and stem axis together before pressing on hands.
5. Check the exposed train and crown manually for binding before any powered prototype test. Test timing in multiple positions, reserve, winding and wear separately.

## Opening and inspecting

In SolidWorks, import the top-level STEP with assembly structure retained. If your importer flattens assemblies, the BOM lists logical groups. Hide Case and Display to inspect the movement. Hide Automatic too to see the going train. To inspect the spring, hide the barrel cover. Use a section through Y = 0 for the crown and concentric hand pipes. Each master has local coordinates. The assembly contains its placement transforms. For manual reconstruction, apply the Y and Z rotations in degrees, then the XYZ translation in millimetres listed in Placements.csv. Use the assembly file directly for normal viewing. STEP assembly references are internal to that file. An edit to an external STEP file does not automatically update the assembly. To edit shared instances in a CAD system, preserve part references when importing and check the imported component tree. STEP carries geometry and placement. Add concentric and axial mates, revolute joints and gear relations in the destination CAD system to simulate motion.

| Dimension | Nominal |
|---|---:|
| Midcase diameter | 40.00 mm |
| Maximum thickness including crystals | 12.78 mm |
| Lug tip span / strap width | 47 / 20 mm |
| Mainplate diameter | 30.80 mm |
| Small seconds centre | X 0, Y −8.25 mm |
| Stem axis | +X, Y 0, Z −0.76 mm |
| Dial front | Z +0.42 mm |
| Displayed time | 10 h 08 min 36 s |

+Z faces the viewer. Twelve o’clock is +Y. Depth in build.py is measured toward the back, with depth = −Z. Finish colours in BOM.csv are visual aids. Candidate materials include stainless case and shafts, brass wheels, hardened steel pinions, synthetic ruby bearings and a high-density rotor segment. Specifications require testing.

## Power and indication

The off-centre mass turns a central 16-tooth pinion. It drives a 48-tooth eccentric wheel. The eccentric is intended to reciprocate a two-arm pawl against a 24-tooth ratchet. A coaxial 10-tooth pinion then winds the 58-tooth barrel arbor wheel. A separate click is intended to resist reversal. The outer end of the mainspring uses a slipping bridle concept. Winding efficiency and bridle torque are unknown. The crown is intended for setting only. No manual winding or calendar train is included.

| Stage | Teeth | Target revolutions per hour, magnitude |
|---|---|---:|
| Barrel drum | input | 0.125 |
| Centre and minute hand | 96 / 12 | 1 |
| Third | 80 / 10 | 8 |
| Fourth and small seconds | 90 / 12 | 60 |
| Escape pinion | 96 / 8 | 720 |
| Minute wheel from cannon | 12 / 36 | 1/3 |
| Hour wheel from minute pinion | 10 / 40 | 1/12 |

Two external meshes from the centre to fourth wheel keep both hands turning the same way. A 15-tooth escape wheel at 720 rph with two beats per tooth requires 21,600 beats/h, or three complete oscillations per second. The balance sets the rate. The ratios only distribute it. One barrel revolution corresponds to eight hours of ideal running. Usable barrel turns have yet to be measured.

The 10-leaf sliding pinion faces an 18-pin setting coupling on the 12-tooth idler, which meshes with the 36-tooth minute wheel. The selector is shown in a single pose. Develop the clutch engagement, spring loading, opposed-flat drive, pull travel and detents before relying on it. The setting spur mesh shares module 0.15 mm with the cannon stage and has 3.6 mm centres.

## Oscillator estimate

The modeled rim and spokes have a CAD volume moment about their axis of approximately 40.63 mm⁵. Assuming 8,500 kg/m³ for that wheel and 7,800 kg/m³ for the six timing weights gives a partial inertia of 3.52 × 10⁻¹⁰ kg m². For 3 Hz, k = I(2πf)² ≈ 1.25 × 10⁻⁷ N m/rad. For a free rectangular strip, k ≈ Ebt³/(12L). Assuming E = 180 GPa, axial width b = 0.19 mm and active length L ≈ 119 mm gives radial thickness t ≈ 0.01735 mm. This earlier estimate predates the new weight tenons and pivot steps. It excludes the roller, staff, collet, terminal geometry, effective spring mass and escapement forces. A daily rate error of 10 seconds corresponds to about 116 ppm in frequency, so a nominal thickness cannot establish rate accuracy.

## Rebuild and references

Python 3.12, CadQuery 2.7.0 and Shapely 2.2.0 were used. Run `python build.py --step` in a separate working copy to regenerate the assembly, parts and CSV files. On Linux run `python inspect_i.py` and `python clearances.py` to repeat the geometry checks after export. The inspection uses fork-based multiprocessing. Run `python mesh_test.py` for the spur samples. The code uses common named pivot locations and computes modules from centre distances. Changing a pivot also requires reviewing neighbouring clearances.

The following references informed the concept. The dimensions, layout and ratios here are independent design choices.

- [MIYOTA 8215 family technical sheet](https://miyotamovement.com/uploads/product/product_3wKiUsRd7bMHDmtecT.pdf) — 21,600 beats per hour as a commercial reference. Its published accuracy belongs to that movement.
- [Seiko heritage](https://www.seikowatches.com/in-en/special/heritage/) — bidirectional lever winding principle.
- [Horopedia, Sliding Clamp](https://horopedia.org/sliding-clamp/) — slipping bridle function.
- [AWCI, Horological Times, April 2012](https://www.awci.com/wp-content/uploads/ht/April2012.pdf#page=35) — motion works and the 12-hour reduction.
- [Watch gear train ratios](https://vectree.io/c/watch-gear-train-ratios) — relationship between escape tooth count, rate and fourth-wheel gearing.
