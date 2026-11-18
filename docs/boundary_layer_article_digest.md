# Digest: "How Boundary Layer Behaviour Shapes Propeller Performance"

| | |
| --- | --- |
| **Source** | Tyto Robotics blog, <https://www.tytorobotics.com/blogs/articles/how-boundary-layer-behaviour-shapes-propeller-performance> |
| **Author** | Adam Kahraman (Tyto Robotics) |
| **Published** | 28 October 2026 |
| **Retrieved** | 18 November 2026 (text, both data tables, and Figs 7–11 read directly) |
| **Type** | Vendor blog post with a small in-house thrust-stand experiment. Not peer reviewed. |

This digest has three layers, labelled throughout:

- **Article:** what the article says or shows.
- **Check:** my recomputation or first-principles reading of the article's own numbers. The assumptions are listed in [Section 7](#7-assumptions-behind-this-digest).
- **GMT:** how this applies to the 22 in MIL/GMT propeller in this repository, using `data/processed/*_LOCKED.csv`.

---

## TL;DR

1. **Article:** Tyto 3D-printed two 4 in propellers with the same geometry. One had 1 mm-tall "vortex generator" bumps along the suction-side leading edge. They tested both at 8 m/s "laminar" inflow, 8 m/s "turbulent" inflow and no wind. **The modified propeller was worse in every condition.** At about 11,700 RPM it made 5.8–7.4 % less thrust and needed 3.7–11.2 % more torque.
2. **Article:** The physics background is standard and correct: no-slip, Reynolds number, transition, separation, the trade between skin-friction and pressure drag (golf-ball dimples), and the drag cost of vortex generators.
3. **Check:** The article quotes the efficiency penalty against the *modified* propeller's value, while the thrust penalty is quoted against the smooth one. On a consistent basis (relative to smooth), the modified propeller's gf/W was 8.4 / 9.7 / 12.9 % lower, not 9.2 / 11.1 / 14.9 %.
4. **Check:** The likely root cause is sizing relative to the boundary layer, not relative to the chord. At the estimated blade Reynolds number of about 6×10⁴, the laminar boundary layer is about 0.13–0.4 mm thick. A 1 mm bump is roughly 2.5–8 δ, so it sits in the outer flow as a bluff body and acts like a drag-producing trip rather than a vortex generator.
5. **Check:** The test compared the propellers at equal RPM. A multirotor hovers at equal thrust. Converting with T ∝ Ω² and P ∝ Ω³, the modified propeller would need about 16–22 % more shaft power for the same thrust.
6. **GMT:** In the locked BEMT result, profile (boundary-layer) drag is 17.5 % of MIL torque and 18.5 % of GMT torque. GMT saves 2.75 % on lift-induced torque and pays back about a third of that as extra profile torque, which leaves the net −1.50 %. The GMT conclusion therefore depends directly on how XFOIL models the boundary layer at Re = 0.9–2.4×10⁵.

---

## 1. Physics background (article sections 2–5)

### 1.1 What the boundary layer is

- **Article:** Air touching the blade has zero velocity relative to it (the no-slip condition). Within a thin layer the velocity rises to the free-stream value. That layer controls skin friction, separation, lift, thrust and power.
- **Article:** The Reynolds number, Re = ρVc/μ, compares inertial and viscous forces. Low Re tends to keep the boundary layer laminar and high Re makes transition to turbulence more likely. Surface roughness, flow disturbances and geometry also shift where transition happens (Fig 3, from NASA GRC).

### 1.2 The boundary layer and lift

- **Article:** Lift comes from the pressure difference across the airfoil, which requires the flow to follow the surface. An attached boundary layer sustains that pressure distribution. Separation changes it, limits lift and eventually causes stall.
- **Article:** Where separation happens depends on angle of attack, airfoil shape, Re and surface roughness. A higher angle of attack steepens the adverse pressure gradient on the suction side, so the flow separates earlier (Fig 4 shows a wind-tunnel airfoil at low and high α).

### 1.3 Delaying separation: the golf-ball trade

- **Article:** A laminar boundary layer has lower skin friction, but it carries less momentum near the wall, so it separates early on a bluff curved body. That produces a large wake and high pressure drag.
- **Article:** Dimples force transition. Turbulent mixing brings high-momentum fluid down to the wall, separation moves aft, the wake shrinks, and total drag falls even though skin friction rises.
- **Check:** This is the classic sphere *drag crisis*. It pays off because a golf ball's drag is mostly pressure drag. A streamlined airfoil at low α has mostly friction drag, so the same trade usually goes the other way. Section 1.4 is the article's version of this point.

### 1.4 Why wings aren't covered in dimples

- **Article:** Wings are already shaped to keep the flow attached over most of their operating range, so extra disturbances usually cost more than they gain.
- **Article:** Vortex generators (VGs) are small vanes that shed streamwise vortices. The vortices pull high-momentum air down into the boundary layer and delay separation, at the cost of extra drag. They are worthwhile when the gain in lift, stall behaviour or control authority outweighs that cost. The article lists low speed, high α, takeoff, approach and high-speed manoeuvring (Fig 6 shows micro-VGs on a light aircraft).

### 1.5 Prior work that motivated the test

- **Article:** Mustak et al. (Khulna University of Engineering & Technology) added hexagonal dimples to a NACA 4415 airfoil. Separation moved from **α = 12° to α = 16°**. Their surface pressure plots at 12° and 16° (Fig 7) show a more negative suction-side Cp for the dimpled airfoil.
- **Check:** A more negative Cp at one chordwise point does not show by itself that separation was delayed. The usual evidence is where the Cp plateau begins on the suction side. The article does not give the Reynolds number of the reference study, so the airfoil result cannot be scaled to the propeller test.

---

## 2. The experiment (article section 7)

| Item | Value (article) |
| --- | --- |
| Specimens | Two 3D-printed 4 in two-blade propellers with the same base geometry, deliberately high pitch to provoke separation. One per design. |
| Modification | Raised bumps ("vortex generators") along the leading edge on the suction side, uniform in height, length and spacing from root to tip. In the photo (Fig 8) they look like round nubs rather than angled vanes. |
| VG height | **1 mm, about 5 % of the blade chord**, so chord ≈ 20 mm |
| Rig | Tyto Series 1585 thrust stand in front of a 2×2 WindShaper (fan-array wind wall). Flight Stand software. |
| Throttle program | Automatic step test from 1,000 to 1,750 µs, 7 steps, top step ≈ 12,000 RPM |
| Inflow | No wind; "laminar" at 8 m/s mean; "turbulent" at 8 m/s mean. Wind-wall setting held constant. |
| Measured | Thrust, torque, RPM, "overall efficiency" in gf/W of **electrical** power supplied. Exported to CSV. |
| Not measured | Transition and separation. The article says its mechanism explanations are hypotheses. |

**Hypothesis (article):** the bumps would energize the boundary layer, delay separation and raise overall efficiency.

---

## 3. Results (article data)

### 3.1 Thrust at 11,700 RPM (table under the article's Thrust heading)

| Inflow | Smooth [gf] | Modified [gf] | Δ (rel. to smooth) |
| --- | ---: | ---: | ---: |
| No wind | 81.3 | 75.3 | −7.4 % |
| Laminar 8 m/s | 53.3 | 50.2 | −5.8 % |
| Turbulent 8 m/s | 65.5 | 61.0 | −6.9 % |

Trends from Fig 9:

- **No wind:** the curves match at low RPM and the gap grows with RPM.
- **Laminar:** the gap is smallest of the three conditions.
- **Turbulent:** the smooth propeller is clearly ahead over most of the range. At about 8,600 RPM the gap is roughly 0.041 vs 0.027 kgf, and the modified propeller has large error bars.

### 3.2 Torque at 11,700 RPM (Fig 10; the article gives percentages only)

| Inflow | Modified vs smooth |
| --- | ---: |
| No wind | +3.7 % |
| Laminar 8 m/s | +11.2 % |
| Turbulent 8 m/s | +7.9 % |

With no wind the two torque curves are nearly identical over most of the RPM range. In laminar inflow the gap grows steadily with RPM.

### 3.3 Overall efficiency (gf/W, electrical) at about 11,700 RPM (table under the article's Efficiency heading)

| Inflow | Smooth | Modified | Δ as quoted | Δ rel. to smooth (**Check**) |
| --- | ---: | ---: | ---: | ---: |
| No wind | 2.02 | 1.85 | 9.2 % | **8.4 %** |
| Laminar 8 m/s | 1.45 | 1.31 | 11.1 % | **9.7 %** |
| Turbulent 8 m/s | 1.78 | 1.55 | 14.9 % | **12.9 %** |

- **Article:** Fig 11 omits points below 2,000 RPM, where thrust and power are both near zero and the ratio is unstable. From about 6,500 to 12,000 RPM both propellers' efficiency is fairly flat, with the smooth propeller slightly ahead, and both decline a little above 10,000 RPM. In turbulent inflow the curves converge from about 4,500 RPM.
- **Article's conclusion:** the hypothesis was not supported. The modified propeller did not beat the smooth one in any condition.

### 3.4 The article's explanation of why torque and efficiency trends differ

- **Article:** In laminar inflow the modified propeller needed more torque but kept close to the smooth propeller's thrust, so its efficiency stayed close. In turbulent inflow the torque gap was smaller but the modified propeller lost more thrust. That is why the article says the largest efficiency gap appeared in turbulent inflow.
- **Check:** This depends on which efficiency you use. Section 5.2 shows that shaft efficiency gives a different ordering.

---

## 4. The article's diagnosis and next steps

### 4.1 Why the modified propeller did worse (article hypotheses)

1. **Wrong position.** A blunt feature too close to the leading edge can disrupt the flow, shed a wake, separate the flow early and add drag.
2. **Too large.** On a Boeing 767, seven VGs per wing are 19.05 mm tall, about 0.316 % of the 6.03 m aerodynamic chord. The propeller's bumps were 1 mm, about 5 % of chord. (The 767 figure is cited to a studylib.net upload, which is a weak source.)
3. **Spanwise variation.** Local airspeed and blade angle change from root to tip, but the bumps were uniform.
4. **Rotational effects.** Centrifugal pumping and Coriolis forces can by themselves help keep the boundary layer attached on a rotating blade. The article suggests the VGs may have disrupted that.

### 4.2 Proposed next iteration (article)

- Locate the separation line first, then put VGs just upstream of it and only on the span where separation actually occurs.
- Vary angle of attack. Try counter-rotating vane pairs at several vane angles, larger propellers, and recessed dimples instead of protrusions.
- Scale VG height to the propeller's blade length and chord.
- Test several printed samples of each design to average out print defects.

---

## 5. Critical review from first principles (**Check**)

### 5.1 The efficiency percentages use an inconsistent base

The thrust differences are (smooth − modified)/smooth. The efficiency differences match (smooth − modified)/**modified**: 2.02/1.85 − 1 = 9.2 % and 1.78/1.55 − 1 = 14.8 %. Rounding of the table values cannot account for the quoted figures on a smooth-relative base: the largest values the table's rounding allows are 8.9 / 10.3 / 13.4 %, all below the quoted 9.2 / 11.1 / 14.9 %. So the statement that the modified propeller "was X % less efficient" overstates the loss by 1–2 percentage points. The direction of the conclusion is unchanged.

### 5.2 Electrical gf/W mixes the motor into a propeller comparison

The test measured torque, so shaft power Q·ω is available and isolates the propeller from motor and ESC losses. At matched RPM the shaft-efficiency ratio is (T_mod/T_s)/(Q_mod/Q_s):

| Inflow | T ratio | Q ratio | Shaft gf/W change | Electrical gf/W change (rel. to smooth) |
| --- | ---: | ---: | ---: | ---: |
| No wind | 0.926 | 1.037 | −10.7 % | −8.4 % |
| Laminar | 0.942 | 1.112 | **−15.3 %** | −9.7 % |
| Turbulent | 0.931 | 1.079 | −13.7 % | **−12.9 %** |

On shaft efficiency the **laminar** case has the largest penalty, which reverses the article's narrative in Section 3.4. The difference between the two metrics comes from motor and ESC efficiency varying with load, and possibly from the RPM points not being exactly matched. For a propeller-to-propeller comparison, shaft power is the right denominator.

Sanity check: in the no-wind case the smooth propeller's shaft power is about 0.0198 N·m × 1,225 rad/s ≈ 24 W, against about 40 W electrical (81.3 gf ÷ 2.02 gf/W). That implies motor plus ESC efficiency of about 0.6, which is plausible for a small motor.

### 5.3 Matched RPM is not the hover-relevant comparison

A multirotor hovers at a fixed thrust. Assume C_T and C_P stay constant over the small RPM change, so T ∝ Ω² and P ∝ Ω³. Then the power ratio at equal thrust is P_mod/P_s = (Q_mod/Q_s)·(T_s/T_mod)^{3/2}, and the figure-of-merit ratio is its inverse:

| Inflow | Power at equal thrust | FM ratio |
| --- | ---: | ---: |
| No wind (hover) | **×1.16** | 0.86 |
| Laminar | ×1.22 | 0.82 |
| Turbulent | ×1.20 | 0.83 |

For hover, the modification costs about 16 % in shaft power. That is a larger penalty than any number the article reports.

### 5.4 The bumps were sized against the chord, but the boundary layer is the scale that matters

How well a VG works depends on its height relative to the local boundary-layer thickness δ, not relative to the chord. Comparing h/c on a 767 with h/c on a 4 in propeller hides this. Estimate at the top step (11,700 RPM, Ω ≈ 1,225 rad/s):

- 0.75 R section speed ≈ 47 m/s. With c ≈ 20 mm, **Re ≈ 6×10⁴**.
- Laminar (Blasius) thickness δ ≈ 5x/√Re_x:

| x from leading edge | δ (laminar) | h/δ for a 1 mm bump |
| ---: | ---: | ---: |
| 2 mm (0.1 c) | 0.13 mm | ~8 |
| 5 mm (0.25 c) | 0.20 mm | ~5 |
| 10 mm (0.5 c) | 0.28 mm | ~3.5 |
| 20 mm (1.0 c) | 0.40 mm | ~2.5 |

Low-profile VGs that work usually have h/δ ≈ 0.1–0.5, and conventional VGs have h/δ ≈ 1 (Lin, 2002). A 1 mm nub placed near the leading edge is several δ tall. It acts as a bluff body in the outer flow: it sheds its own wake, adds form drag, and disturbs the suction peak that produces most of the section's lift. That fits what was measured, lower thrust (lift) together with higher torque (drag). It also means the hypothesis was not a fair test of VGs in general.

### 5.5 The low-Re mechanism is different from the golf-ball mechanism

At Re ≈ 10⁴–10⁵ the main boundary-layer feature on a smooth airfoil is usually a **laminar separation bubble**: the laminar layer separates, transitions in the free shear layer and reattaches as turbulent. Small trips placed just upstream of laminar separation can reduce drag by removing the bubble. The benefit is narrow, though, and depends on trip height and position. An oversized trip adds more device drag than it saves in bubble drag (Gopalarathnam et al., 2003). So the mechanism worth testing at this scale is bubble control, not delaying turbulent separation. Neither the article nor its reference study measured transition or separation, so neither can say which regime the smooth blade was in.

The baseline was also inefficient. The no-wind smooth-propeller figure of merit comes out at about **0.2**: T ≈ 0.80 N, ideal power ≈ 5.1 W, shaft power ≈ 24 W. That is well below typical small-rotor values and is consistent with the deliberately high pitch producing partly stalled sections. That is the situation in which flow control should have the best chance of helping, and the bumps still did not help.

### 5.6 The "smooth" printed blade may not be aerodynamically smooth

The article does not state the print process or layer height. If the propellers were printed with fused-filament (FDM) layers of about 0.1–0.2 mm, the layer lines are about the same size as δ (0.13–0.4 mm). They would act as distributed roughness and could trip both propellers. In that case the baseline was already a roughened blade, not a laminar one. One specimen per design, with no surface-roughness measurement, cannot separate the effect of the bumps from print-to-print variation. The article acknowledges the variation.

### 5.7 The inflow cases change advance ratio as well as turbulence

- "Laminar" and "turbulent" describe the **free-stream turbulence** coming out of the wind wall. They say nothing about the state of the blade's boundary layer. The article does not quantify turbulence intensity or spatial uniformity.
- An axial inflow of 8 m/s puts the 4 in propeller at advance ratio J = V/(nD) ≈ 0.40 at 11,700 RPM, and J > 1 at 4,800 RPM and below. At low RPM the propeller is near or past zero thrust and windmilling, and the plots show negative torque and thrust there. Efficiency in that region tells you nothing about the propeller. The article's statement that the efficiency penalty was largest "particularly at lower rotation speeds" in turbulent inflow rests on these near-zero ratios.
- In wind, gf/W is not propulsive efficiency. Propulsive efficiency is η_p = TV/(Qω). For the smooth propeller in laminar inflow at the top step, η_p ≈ 0.52 N × 8 m/s / 20.5 W ≈ 0.20.
- At the same nominal 8 m/s, the smooth propeller made **65.5 gf in turbulent inflow and 53.3 gf in laminar inflow**, about 23 % more. That means the effective mean axial velocity at the disk was not the same in the two cases. If C_T falls linearly with J, the no-wind and laminar points imply that the turbulent case behaves like V ≈ 4.5 m/s. The "laminar vs turbulent" comparison therefore also changes J, so the two effects cannot be separated.

### 5.8 Minor points

- **RPM labels:** the tables say "11,700 RPM", the plotted top points are at about 12,100–12,200 RPM, and the text says about 12,000 RPM.
- **Rotational effects (hypothesis 4):** the established effect is rotational augmentation, or 3-D stall delay (Himmelskamp; Du & Selig, 1998). It is strongest inboard where c/r is large. The idea that VGs "interfere with Coriolis-driven attachment" is plausible but untested.

### 5.9 What the data do and do not support

- **Supported:** on this 4 in printed propeller, 1 mm leading-edge protrusions cost about 6–7 % of thrust and 4–11 % more torque at fixed RPM in all three inflows. In hover that is about 16 % more shaft power at equal thrust.
- **Not supported:** any statement about how the bumps changed separation or transition, or any general statement about vortex generators on propellers. The device was far outside the size range in which VGs normally work.

---

## 6. Relevance to the GMT propeller (**GMT**)

### 6.1 Same regime: low-Re, transition-sensitive

From `data/processed/{mil,gmt}_bemt_validation_LOCKED.csv` (22 in diameter, 2 blades, 4,000 RPM, 35 N static hover, MH115 airfoil):

| Quantity | MIL | GMT |
| --- | --- | --- |
| Station Re | 0.88–2.37 ×10⁵ | 0.88–2.37 ×10⁵ |
| α range | 1.0–8.0° | 1.9–8.2° |
| Cd range | 0.0102–0.0365 | 0.0105–0.0396 |
| Polar Re bins used | 100k, 100–150k, 150–200k, 200–300k | same |
| Root chord / radius (r/R = 0.2) | 0.97 | 0.97 |

At these Reynolds numbers, laminar separation bubbles and the location of transition largely determine Cd. In XFOIL that is governed by the e^N transition model, so by the Ncrit setting or any forced-transition location. The 4 in Tyto propeller sits about one Reynolds-number decade lower, in the same regime.

### 6.2 The GMT torque saving is a trade between induced loss and profile drag

The locked torque splits into a lift (induced) part, B·Σ r·dL·sin φ, and a profile-drag part, B·Σ r·dD·cos φ:

| | MIL [N·m] | GMT [N·m] | Δ [N·m] | Δ % |
| --- | ---: | ---: | ---: | ---: |
| Lift (induced) torque | 0.70902 | 0.68954 | −0.01947 | −2.75 % |
| Profile-drag torque | 0.15025 | 0.15686 | +0.00661 | **+4.40 %** |
| **Total** | 0.85927 | 0.84640 | **−0.01286** | **−1.50 %** |
| Profile share of total | 17.5 % | 18.5 % | | |

- The bell-type loading makes the GMT inboard sections work harder. For example, at r/R = 0.44, α is 5.46° for GMT vs 4.40° for MIL, and L/D is 42.0 vs 46.1. That raises profile drag by enough to give back **about 34 % of the induced-torque saving.**
- If the Cd error were the same factor everywhere and shared by both designs, it would have to be **×2.95** to erase the GMT advantage. Because both cases use the same polars, much of any such error cancels in the difference.
- The non-uniform error is the one to watch. GMT moves sections further up the drag polar, so any error in the *slope* dCd/dα hits GMT harder than MIL. Bubble growth, earlier transition from surface finish, or an Ncrit that doesn't match the test environment would all show up as slope errors. That is the same kind of boundary-layer sensitivity that undid the Tyto propeller.

**Suggested sensitivity check:** regenerate the MH115 polars at two or three transition settings, for example Ncrit = 9 (clean), about 5 (typical rotor or room turbulence), and forced transition near the leading edge (rough or printed surface). Rerun the locked BEMT for both designs and report how ΔQ moves. If the −1.50 % holds across all of them, the thesis claim is much stronger.

### 6.3 Other boundary-layer gaps in the current model

- **Root stations below the polar range:** r/R = 0.20 and 0.22 have Re of about 88k and 98k but use the Re = 100k polar (the endpoint fallback the summary reports). Cd rises steeply below 10⁵ when a bubble is present, so root drag is probably slightly underpredicted. The effect on torque is small because r and dQ are small there.
- **Rotational augmentation:** with c/r ≈ 0.97 at the root, 3-D stall delay is strongest exactly where GMT increases loading. A BEMT model built on 2-D polars does not capture it. The design α (≤ 8.2°) is probably below MH115 stall, so this is a lower-priority caveat. Confirm the stall margin against the polars stored in the main thesis repository under `CAD/airfoils_good/generated_polars/`; they are not included in this repository.

### 6.4 Lessons for future thrust-stand testing (`data/thrust_stand/`)

The Tyto study's weak points translate into a test plan for the eventual MIL/GMT validation:

1. **Compare at matched thrust**, the hover design point, not only at matched RPM. Sweep RPM and interpolate to 35 N.
2. **Use shaft power Q·ω** and report C_T, C_P and figure of merit. Report electrical power separately so motor and ESC losses don't contaminate the propeller comparison.
3. **Test several specimens of each design** with the same manufacturing process, and **measure surface roughness**. Printed layer lines can be comparable to δ and change transition.
4. **Avoid near-zero-load points** when computing ratios. Report uncertainty from repeated runs.
5. **Control and document the inflow**: recirculation in the room for static hover, or turbulence intensity if a wind source is used.
6. **Do not add surface flow-control features** to the GMT blade unless measurements or CFD show separated regions. The locked design runs attached at α ≤ 8.2°, and the Tyto result shows the drag cost of such features when there is no separation for them to fix.

---

## 7. Assumptions behind this digest

- **Air properties:** ρ = 1.2 kg/m³, μ = 1.81×10⁻⁵ Pa·s for the 4 in estimates. The GMT data use the locked ρ = 1.225 kg/m³.
- **4 in chord:** about 20 mm, inferred from the article's "1 mm ≈ 5 % of the blade chord". The boundary-layer thickness uses the flat-plate laminar Blasius estimate, which only gives the order of magnitude. The pressure gradient and any early transition change it.
- **Torque values:** read from Fig 10 at the top step (about ±0.0005 N·m), and only used for the figure-of-merit, η_p and motor-efficiency sanity checks. The percentage torque differences come from the article's text.
- **Equal-thrust scaling:** C_T and C_P held constant over the RPM change.
- **Effective turbulent-case inflow:** assumes C_T falls linearly with J. It is only an order-of-magnitude indication.
- **References from memory:** Lin (2002), Gopalarathnam et al. (2003), Du & Selig (1998) and Himmelskamp are cited from memory and were not re-checked in this session.

---

## References

**Cited in the article**

- Kahraman, A. (2026). *How Boundary Layer Behaviour Shapes Propeller Performance.* Tyto Robotics. <https://www.tytorobotics.com/blogs/articles/how-boundary-layer-behaviour-shapes-propeller-performance>
- Mustak et al. *Improvement of Aerodynamic Characteristics of an Airfoil by Surface Modification.* <https://www.researchgate.net/publication/366921540_Improvement_of_Aerodynamic_Characteristics_of_an_Airfoil_by_Surface_Modification>
- NASA Glenn Research Center, *Boundary Layer* (Beginner's Guide to Propulsion). <https://www.grc.nasa.gov/www/k-12/BGP/boundlay.html>
- AirShaper, *What is a boundary layer?* (video). <https://airshaper.com/videos/what-is-a-boundary-layer-laminar-and-turbulent-boundary-layers-explained/TwOxa9rAOfE>
- Micro AeroDynamics (vortex-generator kits). <https://microaero.com/>
- Boeing 767 VG data, studylib.net (weak source). <https://studylib.net/doc/8345963/vortex-generators>

**Further reading (cited from memory, not checked in this session)**

- Lin, J. C. (2002). Review of research on low-profile vortex generators to control boundary-layer separation. *Progress in Aerospace Sciences*, 38, 389–420.
- Gopalarathnam, A., Broughton, B. A., McGranahan, B. D., & Selig, M. S. (2003). Design of low Reynolds number airfoils with trips. *Journal of Aircraft*, 40(4).
- Du, Z., & Selig, M. S. (1998). A 3-D stall-delay model for horizontal axis wind turbine performance prediction. AIAA-98-0021.
- Himmelskamp, H. (1945). *Profile investigations on a rotating airscrew.* The original report on rotational augmentation (stall delay) of propeller sections.
