---
doc_id: DEMO-MEM-A32X-001
title: AEROASSIST Master Emergency and Abnormal Procedures Manual
aircraft: A321neo
revision: 01
status: current
---
DEMO DOCUMENT - FICTIONAL - NOT FOR OPERATIONAL USE

## §2.1 ENG 1(2) FIRE — In Flight
Page: 2-01
Reference EM-2.1 · Phase: any airborne · Applies to: A320neo, A321neo
**Problem.** Fire or overheat is detected in the engine nacelle or pylon. Risk: structural damage, hydraulic or pneumatic loss, fuel-fed fire.
**Alarms.**
- Continuous repetitive chime
- MASTER WARN red, flashing
- ENG FIRE pushbutton light red, flashing on the overhead panel
**Visible indications.**
- E/WD: ENG 1 FIRE (red)
- SD engine page: fire loop status, EGT, N1
- AGENT 1 and AGENT 2 SQUIB lights (white, guarded)
**Memory items.** None (ECAM-driven). The crew must nevertheless retard the affected thrust lever to IDLE at once.
**Actions.**
1. PF: fly the aircraft first, maintain speed, keep AP engaged if available.
2. THR LEVER (affected) — IDLE.
3. ENG MASTER (affected) — OFF.
4. ENG FIRE pushbutton — PUSH.
5. After 10 seconds, if the fire warning persists: AGENT 1 — DISCH.
6. After a further 30 seconds, if the warning persists: AGENT 2 — DISCH.
7. ATC: MAYDAY, squawk 7700, state intentions.
8. Continue per §2.3 (single-engine operation). Land at the nearest suitable airport.
**Practical solution.** Do not attempt a restart after a fire warning. If the fire light goes out after agent discharge, still treat the engine as damaged, expect loss of the engine generator and bleed, and plan for a single-engine approach. Brief cabin crew and request emergency services on arrival. If fire persists on the ground after stopping, order evacuation per §9.6.
**A320 vs A321.** A321 is typically heavier at takeoff, so engine-out climb and drift-down performance is lower; check obstacle clearance earlier.
**AeroAssist follow-up questions.**
- Q: Is the engine fire light still on after Agent 1? → Wait 30 seconds, then Agent 2 (§2.1 Step 6).
- Q: Which engine shows the fire and has it been shut down? → Confirms affected side before Steps 2–4.
- Q: Have you declared MAYDAY and set 7700? → §2.1 Step 7.
**Verification sheet V-2.1 (page 13-01), alternates.**
- Step 1 (THR LEVER (affected) to IDLE); if it fails or is cancelled: switch A/THR off, move the lever by hand; if it is jammed, go to step 2
- Step 2 (ENG MASTER (affected) OFF); if it fails or is cancelled: push the ENG FIRE pushbutton (step 3), then recheck fuel flow = 0
- Step 3 (ENG FIRE pushbutton PUSH); if it fails or is cancelled: check the guard, push again; if it will not stay out, continue to agents anyway and treat as uncontrolled fire
- Step 4 (AGENT 1 DISCH after 10 s); if it fails or is cancelled: discharge AGENT 2 now, then wait for the cue
- Step 5 (AGENT 2 DISCH after a further 30 s); if it fails or is cancelled: descend and land immediately (see escalation)
- Step 6 (MAYDAY and squawk 7700); if it fails or is cancelled: 121.5, second radio, or ACARS text
**Safe-State Picture.** red ENG FIRE message gone from the E/WD; pushbutton light off; affected engine N1, N2, EGT and fuel flow at zero; remaining engine at MCT; ENG 1(2) FAIL memo shown

## §2.2 Engine Fire or Failure During Takeoff
Page: 2-03
Reference EM-2.2 · Phase: takeoff roll and initial climb · Applies to: A320neo, A321neo
**Problem.** Fire warning, engine failure or sudden thrust loss at or after V1.
**Alarms.**
- CRC and MASTER WARN (fire) or single chime (failure below V1, depending on inhibit logic)
- Takeoff warning inhibited between 80 kt and 1,500 ft for many non-critical alerts
**Visible indications.**
- E/WD: ENG 1 FIRE or ENG 1 FAIL
- PFD: asymmetric thrust, yaw, speed trend drop
- ECAM suspended until safe altitude
**Memory items.**
- Below V1: STOP — if the Captain judges the event is serious (fire, engine failure, sudden thrust loss).
- After V1: CONTINUE, rotate, follow SRS, rudder for yaw.
**Actions.**
1. PF: rotate at VR, follow SRS, apply rudder to centre the slip indicator.
2. Positive rate: gear UP.
3. At 400 ft AGL or engine-out acceleration altitude: engage AP when stable, begin ECAM actions.
4. Accelerate at the engine-out acceleration altitude, retract flaps on schedule (S speed, F speed, Green Dot).
5. Set MCT on the live engine when cleared by the standard sequence.
6. Perform §2.1 or §2.3 as indicated.
**Practical solution.** The dominant risk is yaw and speed control, not the ECAM. Fly first. Do not start ECAM below safe altitude. After stabilising, set the missed-approach / engine-out departure path, declare MAYDAY and plan an immediate return or diversion.
**A320 vs A321.** A321 tail clearance on rotation is smaller. Avoid over-rotation when applying rudder and following SRS (see also §9.2 tailstrike).
**AeroAssist follow-up questions.**
- Q: Are you before or after V1? → Decides STOP or CONTINUE (§2.2 Memory items).
- Q: What is your aircraft type? → Selects A320 or A321 differences.
- Q: Have you reached acceleration altitude? → Next phase (§2.2 Step 3 and 4).
**Verification sheet V-2.2 (page 13-02), alternates.**
- Step 1 (Decide STOP or GO against V1); if it fails or is cancelled: if speed is unreliable, below 100 kt stop; above 100 kt continue if the aircraft can fly (Section 5.4)
- Step 2 (Rotate at VR and follow SRS); if it fails or is cancelled: no SRS: fly 12° pitch at V2 (demo)
- Step 3 (Rudder to centre the slip); if it fails or is cancelled: apply rudder trim; if still not centred, reduce thrust on the live engine slightly
- Step 4 (Gear UP at positive rate); if it fails or is cancelled: leave gear down, go to Section 3.3
- Step 5 (At 400 ft or engine-out acceleration altitude: AP on, ECAM actions); if it fails or is cancelled: hand-fly, PM reads the ECAM
- Step 6 (Flaps on schedule, MCT, Green Dot); if it fails or is cancelled: flaps stuck → Section 5.3
**Safe-State Picture.** FMA SRS then CLB; slip centred; positive climb; speed at or above Green Dot; failed engine shut down with the fire light out

## §2.3 ENG 1(2) FAIL — Single-Engine Operation / Drift-Down
Page: 2-05
Reference EM-2.3 · Phase: climb, cruise, descent · Applies to: A320neo, A321neo
**Problem.** One engine has stopped or is unusable (flameout, damage, or shut down after fire).
**Alarms.**
- Single chime, MASTER CAUT amber (fail without fire)
- Possible CRC if fire, per §2.1
**Visible indications.**
- E/WD: ENG 1 FAIL, ELEC GEN 1 FAULT, BLEED 1 FAULT
- SD: N1, N2, EGT at zero or falling, windmilling
**Memory items.** None (ECAM-driven).
**Actions.**
1. Set MCT on the live engine.
2. Select Green Dot speed; if the cruise altitude cannot be held, drift down.
3. THR LEVER (failed engine) — IDLE; ENG MASTER — OFF if damage is suspected.
4. If no damage and relight is permitted by ECAM: ENG MODE SEL — IGN/START, ENG MASTER — ON.
5. Cross-feed fuel if imbalance develops.
6. ATC: PAN PAN or MAYDAY per severity. Plan diversion.
**Practical solution.** Drift-down altitude depends on weight and temperature. The drift-down must clear terrain with the single-engine net flight path. Fuel imbalance may require cross-feed. Single-engine landing is flown at Config 3 with the normal speed schedule.
**A320 vs A321.** A321 at maximum weight drifts down to a lower altitude. Check the drift-down table in the performance section.
**AeroAssist follow-up questions.**
- Q: Is there any engine damage or fire indication? → If yes, §2.1; if no, relight option at Step 4.
- Q: What is your current weight and altitude? → Drift-down target.
- Q: Is there a fuel imbalance? → §7.1 and cross-feed.
**Verification sheet V-2.3 (page 13-03), alternates.**
- Step 1 (MCT on the live engine); if it fails or is cancelled: A/THR off, set the lever in the MCT detent by hand
- Step 2 (Speed to Green Dot); if it fails or is cancelled: speed unreliable → Section 5.4
- Step 3 (Failed THR LEVER to IDLE); if it fails or is cancelled: ENG MASTER OFF (step 4)
- Step 4 (ENG MASTER OFF if damage is suspected); if it fails or is cancelled: ENG FIRE pushbutton push
- Step 5 (Relight (only with no damage)); if it fails or is cancelled: one more attempt only; then treat as shut down
- Step 6 (Set drift-down altitude); if it fails or is cancelled: continue descent to FL100 and plan a diversion
**Safe-State Picture.** level at the drift-down altitude; MCT on the live engine; Green Dot speed; ELEC GEN and BLEED of the failed side shown as faulted; diversion airport set in the FMS

## §2.4 ENG 1(2) HIGH VIBRATION — Advisory
Page: 2-07
Reference EM-2.4 · Phase: any · Applies to: A320neo, A321neo
**Problem.** Vibration indication on N1 or N2 rises above the advisory threshold. This is an advisory, not a warning, but it can indicate fan blade or bearing damage.
**Alarms.** No aural alarm at advisory level. Amber vibration numbers on the engine page.
**Visible indications.**
- SD engine page: N1 VIB or N2 VIB digits turn amber (demo thresholds: N1 above 6.0 units, N2 above 4.3 units)
- Possible EGT, fuel flow or oil-parameter deviation
- Possible airframe vibration or burning smell in the cabin
**Memory items.** None.
**Actions.**
1. Compare N1, N2, EGT, fuel flow and oil pressure with the other engine.
2. If only vibration is abnormal and other parameters are normal: monitor, and consider an instrument fault.
3. If vibration is high and another parameter is abnormal, treat as engine damage: reduce thrust on that engine and watch the vibration trend.
4. If vibration continues to increase or a second parameter degrades: shut down per §2.3.
5. Inform ATC, log the event.
**Practical solution.** A single-sensor vibration spike is often a false indication. Confirm with a second parameter before shutting down. Reducing thrust often drops vibration if it is a fan imbalance. Continue to destination only if parameters stabilise; otherwise divert.
**A320 vs A321.** None. Maintenance action after landing is the same.
**AeroAssist follow-up questions.**
- Q: Which engine shows the vibration and what are the N1/N2 values? → Confirms advisory threshold.
- Q: Is any other engine parameter abnormal (EGT, oil, fuel flow)? → Decides §2.4 Step 2 or 3.
- Q: Does the vibration drop after reducing thrust? → Decides continue or shut down (§2.4 Step 4).
**Verification sheet V-2.4 (page 13-04), alternates.**
- Step 1 (Compare N1, N2, EGT, fuel flow and oil with the other engine); if it fails or is cancelled: press the ENG key on the ECAM control panel; if the SD is lost, use the standby engine page
- Step 2 (Classify: vibration only, or another parameter also abnormal); if it fails or is cancelled: ask the cabin crew about noise, smell or visible damage
- Step 3 (Reduce thrust on that engine); if it fails or is cancelled: reduce further to idle and watch for 60 seconds
- Step 4 (Shut down if the trend worsens or a second parameter degrades); if it fails or is cancelled: continue Section 2.3
- Step 5 (Inform ATC and log the event); if it fails or is cancelled: ACARS message
**Safe-State Picture.** VIB digits white and steady, or the engine shut down with the Section 2.3 safe-state shown

## §2.5 ENG 1(2) OIL LO PR
Page: 2-09
Reference EM-2.5 · Phase: any · Applies to: A320neo, A321neo
**Problem.** Engine oil pressure is below the minimum limit. Continued operation can cause bearing failure.
**Alarms.** CRC and MASTER WARN red.
**Visible indications.**
- E/WD: ENG 1 OIL LO PR (red)
- SD: oil pressure pointer in red range (demo limit below 13 psi)
- Oil quantity falling or oil temperature rising
**Memory items.** None (ECAM-driven).
**Actions.**
1. THR LEVER (affected) — IDLE.
2. ENG MASTER (affected) — OFF.
3. Continue per §2.3.
**Practical solution.** Do not wait for further degradation. Low oil pressure with high oil temperature means imminent bearing failure. Shut down early and plan single-engine approach.
**A320 vs A321.** None.
**AeroAssist follow-up questions.**
- Q: Is the oil pressure in the red range and is quantity decreasing? → Confirms Step 1.
- Q: Is the oil temperature rising? → Supports early shutdown.
**Verification sheet V-2.5 (page 13-05), alternates.**
- Step 1 (THR LEVER (affected) to IDLE); if it fails or is cancelled: A/THR off, move lever by hand
- Step 2 (ENG MASTER (affected) OFF); if it fails or is cancelled: ENG FIRE pushbutton push to close the fuel valve
- Step 3 (Continue Section 2.3); if it fails or is cancelled: apply the Section 2.3 alternates
**Safe-State Picture.** engine shut down; no oil-related red message; live engine at MCT

## §2.6 ENG 1(2) STALL — Compressor Stall / Surge
Page: 2-10
Reference EM-2.6 · Phase: takeoff, climb, any thrust change · Applies to: A320neo, A321neo
**Problem.** Disturbed airflow in the compressor: loud bang, flames from the intake or tailpipe, thrust fluctuation, high EGT.
**Alarms.** Single chime or CRC depending on EGT limit exceedance.
**Visible indications.**
- E/WD: ENG 1 STALL
- SD: EGT rising, N1/N2 fluctuating, fuel flow oscillating
**Memory items.** None.
**Actions.**
1. THR LEVER (affected) — IDLE.
2. If EGT is within limits and the engine recovers, advance the thrust lever slowly.
3. If the stall persists or EGT exceeds the limit: ENG MASTER — OFF and continue per §2.3.
**Practical solution.** Most stalls clear after thrust reduction. Use the lowest thrust that holds a safe flight path. Avoid rapid thrust changes. Report to maintenance after landing.
**A320 vs A321.** None.
**AeroAssist follow-up questions.**
- Q: Did the engine recover after thrust reduced to idle? → §2.6 Step 2 or 3.
- Q: Is EGT above limit? → Triggers shutdown at Step 3.
**Verification sheet V-2.6 (page 13-06), alternates.**
- Step 1 (THR LEVER (affected) to IDLE); if it fails or is cancelled: A/THR off, move lever by hand
- Step 2 (If EGT is normal, advance the lever slowly); if it fails or is cancelled: stay at idle and treat as Section 2.3
- Step 3 (If stall persists or EGT is above the limit: ENG MASTER OFF); if it fails or is cancelled: ENG FIRE pushbutton push; Section 2.1 if fire indicated
**Safe-State Picture.** EGT within limits; N1 and N2 steady; no STALL message

## §3.1 L/G GEAR NOT DOWNLOCKED — Landing Gear Fails to Extend
Page: 3-01
Reference EM-3.1 · Phase: approach, landing · Applies to: A320neo, A321neo
**Problem.** After selecting the gear lever DOWN, one or more gears do not reach the down-and-locked position. Landing without all three green indications is hazardous.
**Alarms.**
- CRC and MASTER WARN red (below 750 ft RA with gear not locked and flaps at landing setting)
- Synthetic voice: "TOO LOW GEAR" (GPWS)
**Visible indications.**
- E/WD: L/G GEAR NOT DOWNLOCKED
- Gear panel: red UNLK light on the affected gear; green triangle missing
- SD WHEEL page: affected gear shown in red or amber
**Memory items.** None (ECAM-driven).
**Actions.**
1. Fly the aircraft, hold or go-around if below 1,000 ft and not stabilised.
2. LDG GEAR lever — UP, wait 5 seconds, then DOWN (recycle).
3. If still not locked: GRAVITY GEAR EXTENSION — apply §3.2.
4. Confirm gear indications with the cabin or tower flyby if available.
5. If gear cannot be confirmed down: prepare for landing with abnormal gear (see Practical solution).
**Practical solution.** Declare PAN PAN or MAYDAY and request a tower visual check. Hold at a safe altitude and run §3.2 before descending. If one main gear cannot be locked, land on the longest runway on the side opposite the unlocked gear, with fire services standing by. Maintain centreline, use full reverse after touchdown.
**A320 vs A321.** A321 has a longer body: nose gear unsafe landing carries higher risk of tail contact. Keep the nose attitude controlled after touchdown.
**AeroAssist follow-up questions.**
- Q: Which gear shows red and does the gear lever show DOWN? → Step 1–2.
- Q: Did the recycle work? → If no, §3.2.
- Q: Do you have a visual confirmation from tower or cabin? → Step 4.
**Verification sheet V-3.1 (page 13-07), alternates.**
- Step 1 (Stabilise: hold or go around if below 1,000 ft and unstable); if it fails or is cancelled: go-around (Section 9.4), then hold
- Step 2 (Gear lever UP, 5 seconds, then DOWN (recycle)); if it fails or is cancelled: go to step 3
- Step 3 (Gravity extension (Section 3.2)); if it fails or is cancelled: request a tower flyby to look at the gear; prepare for abnormal landing
- Step 4 (Confirm gear with tower or cabin); if it fails or is cancelled: use a second observer; inform ATC of the doubt
- Step 5 (Prepare for landing with abnormal gear); if it fails or is cancelled: longest runway, foam if available, cabin briefed
**Safe-State Picture.** three green triangles; no gear message on the E/WD; gear lever DOWN; SD WHEEL page shows all gears down

## §3.2 Landing Gear Gravity Extension
Page: 3-03
Reference EM-3.2 · Phase: approach · Applies to: A320neo, A321neo
**Problem.** Normal hydraulic gear extension has failed. The gear must be lowered manually using gravity.
**Alarms.** Same as §3.1.
**Visible indications.** L/G GEAR NOT DOWNLOCKED or hydraulic fault; GRAVITY GEAR EXTN handwheel on pedestal.
**Memory items.** None.
**Actions.**
1. Reduce speed to the gear-extension limit (VLE speed).
2. LDG GEAR lever — DOWN.
3. GRAVITY GEAR EXTN handcrank — turn CLOCKWISE (about 3 turns) until stop.
4. Check three green triangles on the gear panel.
5. Do not retract the gear. Continue approach with flaps as required.
6. Landing: nose wheel steering and normal braking may be inoperative; apply §3.5.
**Practical solution.** Allow time. Gravity extension is slow and needs a moderate speed. Brief cabin crew for a possible hard landing. After gravity extension the gear cannot be raised again.
**A320 vs A321.** None, except A321 approach speed is higher: confirm gear-extension speed limits.
**AeroAssist follow-up questions.**
- Q: Are you at or below VLE speed? → Step 1.
- Q: Do you see three green triangles? → Step 4.
- Q: Is nose wheel steering available? → §3.5.
**Verification sheet V-3.2 (page 13-08), alternates.**
- Step 1 (Reduce speed to the gear-extension limit); if it fails or is cancelled: reduce power and use speedbrake if needed
- Step 2 (LDG GEAR lever DOWN); if it fails or is cancelled: leave at DOWN, go on
- Step 3 (Turn the GRAVITY GEAR EXTN handcrank clockwise, about 3 turns); if it fails or is cancelled: try again with both hands; if stuck, step 6 alternate
- Step 4 (Check three green triangles); if it fails or is cancelled: check the SD WHEEL page; ask for a tower check
- Step 5 (Do not retract; continue the approach); if it fails or is cancelled: none, gear stays down
- Step 6 (Plan landing: nose steering and brakes may be lost); if it fails or is cancelled: landing distance with alternate brakes, longest runway
**Safe-State Picture.** three green triangles and gear lever DOWN; no UNLK light

## §3.3 L/G GEAR NOT UPLOCKED / DOORS NOT CLOSED — After Takeoff
Page: 3-05
Reference EM-3.3 · Phase: initial climb · Applies to: A320neo, A321neo
**Problem.** Gear does not retract fully or gear doors stay open. The aircraft is left with drag and speed limits.
**Alarms.** Single chime, MASTER CAUT amber (becomes red only if gear in transit too long).
**Visible indications.**
- E/WD: L/G GEAR NOT UPLOCKED or L/G DOORS NOT CLOSED
- Gear panel: red UNLK or door light
- Reduced climb performance and higher fuel burn
**Memory items.** None.
**Actions.**
1. Reduce speed below the gear-extended limit (VLE).
2. LDG GEAR lever — DOWN; wait for three greens.
3. Keep the gear extended for the rest of the flight.
4. Compute landing distance and fuel for gear-down flight.
5. Return or divert; no extended-range operation.
**Practical solution.** Leave the gear down; do not repeatedly cycle. Gear-down cruise burns more fuel and reduces range; check fuel carefully before choosing diversion. Overweight landing may apply, see §9.5.
**A320 vs A321.** A321 may be heavier on return: overweight landing procedure is more likely.
**AeroAssist follow-up questions.**
- Q: Is the gear lever now DOWN with three greens? → Step 2.
- Q: What is your fuel on board? → Step 4.
**Verification sheet V-3.3 (page 13-09), alternates.**
- Step 1 (Reduce speed below VLE); if it fails or is cancelled: use speedbrake or reduce thrust
- Step 2 (LDG GEAR lever DOWN); if it fails or is cancelled: gravity extension (Section 3.2)
- Step 3 (Leave the gear down); if it fails or is cancelled: none
- Step 4 (Recompute landing distance and fuel for gear-down flight); if it fails or is cancelled: select the nearest suitable airport
- Step 5 (Return or divert); if it fails or is cancelled: ask ATC for a direct route
**Safe-State Picture.** three greens; gear lever DOWN; fuel plan confirmed

## §3.4 L/G BRAKES HOT / Tyre Damage
Page: 3-06
Reference EM-3.4 · Phase: taxi-out, takeoff, landing roll · Applies to: A320neo, A321neo
**Problem.** Brake temperature is above the limit after landing, rejected takeoff or heavy taxiing. Fire risk in the wheel well; tyre or fuse plug may release.
**Alarms.** Single chime, MASTER CAUT amber.
**Visible indications.**
- E/WD: L/G BRAKES HOT
- SD WHEEL page: brake temp above 300 °C (demo limit) in amber; hottest brake highlighted
- Tyre pressure low indication (if tyre damaged)
**Memory items.** None.
**Actions.**
1. After landing: stop the aircraft, do not set the parking brake if brakes are above the limit.
2. Chock the aircraft; use chocks instead of the parking brake.
3. Stay clear of wheels for at least 15 minutes (hot brakes may fail tyre or fuse plug).
4. Cooling: allow natural cooling or ground cooling fans.
5. Takeoff: if hot brakes are suspected, delay takeoff until the temperature is below the limit.
6. After takeoff with hot brakes: leave the gear extended for at least 5 minutes before retracting.
**Practical solution.** Use fire services if smoke is visible from the wheel well. Do not apply water to hot brakes; use dry powder or nitrogen. Inspect tyres before next flight.
**A320 vs A321.** A321 landing at higher weight produces more brake energy; use autobrake MEDIUM and use full reverse.
**AeroAssist follow-up questions.**
- Q: What is the brake temperature on the SD? → Compare with demo limit.
- Q: Is the aircraft parked, and is the parking brake set? → Step 1–2.
- Q: Do you see smoke or fire at the wheels? → Call for fire services.
**Verification sheet V-3.4 (page 13-10), alternates.**
- Step 1 (After landing, do not set the parking brake if hot); if it fails or is cancelled: if the aircraft must be held, use chocks and ground power
- Step 2 (Chock the aircraft); if it fails or is cancelled: keep brake pedals pressed lightly if no chocks
- Step 3 (Keep people clear of the wheels for 15 minutes); if it fails or is cancelled: ask fire services to station
- Step 4 (Cool the brakes); if it fails or is cancelled: ground cooling fans; wait
- Step 5 (Delay takeoff until below the limit); if it fails or is cancelled: cancel the departure
- Step 6 (After takeoff with hot brakes: keep the gear down 5 minutes); if it fails or is cancelled: if gear cannot stay down, return for landing
**Safe-State Picture.** all brake temperatures below the limit; no BRAKES HOT message; tyres normal

## §3.5 LOSS OF BRAKING — Memory Item Event
Page: 3-08
Reference EM-3.5 · Phase: landing roll, rejected takeoff · Applies to: A320neo, A321neo
**Problem.** Aircraft does not decelerate as expected after touchdown or during an RTO. Cause: hydraulic loss or brake system fault.
**Alarms.** CRC possible; "BRAKES" memo or ECAM BRAKES SYS 1(2) FAULT, ANTI SKID NWS OFF.
**Visible indications.**
- No deceleration; ground speed remains high
- BRAKES pressure gauge zero or low
- Autobrake lights off or fault
**Memory items.**
- REVERSE — MAX
- BRAKE PEDALS — RELEASE
- A/SKID & N/W STRG — OFF
- BRAKES PRESSURE — CHECK
**Actions.**
1. Apply the memory items in order without delay.
2. If braking is recovered, apply brakes smoothly using pedals.
3. If no braking: use the parking brake in short bursts, with caution.
4. Keep the aircraft on the centreline, use rudder.
5. If stopping is not possible: steer to the safest runway edge; consider evacuation after stop.
**Practical solution.** Release the pedals first: pedal release allows the alternate hydraulic source or accumulator to recover. Anti-skid off lets the alternate brake system work at pedal pressure; avoid locking the wheels.
**A320 vs A321.** A321 stops with less margin at higher weight and speed; recognise loss of braking early and use max reverse.
**AeroAssist follow-up questions.**
- Q: Are you on the runway and is the aircraft decelerating? → Triggers memory items.
- Q: Is reverse selected maximum? → Memory item 1.
- Q: Did you switch A/SKID and N/W STRG off? → Memory item 3.
**Verification sheet V-3.5 (page 13-11), alternates.**
- Step 1 (REVERSE maximum); if it fails or is cancelled: if reverse is unavailable (hydraulics), use brakes and ground spoilers
- Step 2 (BRAKE PEDALS release); if it fails or is cancelled: none
- Step 3 (A/SKID & N/W STRG OFF); if it fails or is cancelled: if the switch fails, release pedals and reapply gently
- Step 4 (BRAKES PRESSURE check); if it fails or is cancelled: no pressure: use the parking brake in short bursts
- Step 5 (Apply brakes smoothly; steer along the centreline); if it fails or is cancelled: steer to the runway edge, then evacuate if needed
**Safe-State Picture.** aircraft stopped on the runway or taxiway; parking brake set; engines off if danger

## §4.1 APU FIRE
Page: 4-01
Reference EM-4.1 · Phase: ground, in flight · Applies to: A320neo, A321neo
**Problem.** Fire is detected in the auxiliary power unit compartment.
**Alarms.** CRC; APU FIRE pushbutton light red; external horn on the nose gear panel (ground).
**Visible indications.**
- E/WD: APU FIRE (red)
- APU FIRE pushbutton illuminated; APU AGENT DISCH light
**Memory items.** None (ECAM-driven). On the ground the APU auto-shuts down and discharges.
**Actions.**
1. APU FIRE pushbutton — PUSH.
2. After 10 seconds, if the fire warning persists: APU AGENT — DISCH.
3. APU MASTER SW — OFF.
4. On the ground: evacuate if the fire continues; inform ground crew and ATC.
5. In flight: continue to the nearest suitable airport.
**Practical solution.** Without the APU, continue on engine generators and bleed. If this occurs while on only one engine, check electrical load.
**A320 vs A321.** None.
**AeroAssist follow-up questions.**
- Q: Is the fire warning still on after the agent? → Step 2–4.
- Q: Are you on the ground and are there passengers on board? → Evacuation step.
**Verification sheet V-4.1 (page 13-12), alternates.**
- Step 1 (APU FIRE pushbutton PUSH); if it fails or is cancelled: APU MASTER SW OFF first, then push again
- Step 2 (After 10 s, if the warning persists: APU AGENT DISCH); if it fails or is cancelled: on the ground, ask the ground crew to use the external fire handle on the nose gear panel
- Step 3 (APU MASTER SW OFF); if it fails or is cancelled: pull the APU BAT / master supply as the ECAM directs
- Step 4 (Ground: evacuate if fire continues. Flight: continue to the nearest suitable airport); if it fails or is cancelled: fire continues in flight → descend and land immediately
**Safe-State Picture.** APU FIRE message cleared; pushbutton light off; APU RPM zero; APU bleed and generator off line

## §4.2 SMOKE / FUMES / AVIONICS SMOKE
Page: 4-04
Reference EM-4.2 · Phase: any · Applies to: A320neo, A321neo
**Problem.** Smoke or fumes in the cockpit or cabin, source unknown. Risk: incapacitation, electrical failure, fire.
**Alarms.** CRC and MASTER WARN red if detectors fire; AVIONICS SMOKE warning on the E/WD.
**Visible indications.**
- Smoke or smell in cockpit or cabin
- E/WD: SMOKE/FUMES/AVNCS SMOKE
- Possible multiple system failures
**Memory items.**
- CREW OXYGEN MASKS — ON (100%)
- SMOKE GOGGLES — ON
- COMMUNICATION — ESTABLISH
**Actions.**
1. Perform the memory items immediately.
2. Decide whether the source is identified. If yes, use the specific procedure (§4.1, §4.3, §4.4).
3. If the source is unknown: land at the nearest suitable airport; consider emergency descent.
4. Isolate electrical sources only as directed by ECAM; do not delay descent.
5. Cabin: smoke removal after landing.
**Practical solution.** The most dangerous phase is the first minutes. Oxygen masks, comms and a diversion plan are the priority. Do not experiment with electrics unless the checklist directs it.
**A320 vs A321.** A321 has a longer cabin: smoke detection may be delayed in the aft cabin; liaise with cabin crew.
**AeroAssist follow-up questions.**
- Q: Where is the smoke or smell: cockpit, cabin, avionics bay? → Step 2.
- Q: Are oxygen masks on and communication working? → Memory items.
- Q: Does the smoke continue or increase? → Step 3.
**Verification sheet V-4.2 (page 13-13), alternates.**
- Step 1 (Crew oxygen masks ON (100%)); if it fails or is cancelled: use the portable smoke hood or smoke goggles with a spare mask
- Step 2 (Smoke goggles ON); if it fails or is cancelled: wipe the lenses; if smoke is too thick, rely on the standby instruments
- Step 3 (Establish communication); if it fails or is cancelled: use hand signals and the headset second jack
- Step 4 (Identify the source (cockpit, avionics, cabin, cargo)); if it fails or is cancelled: source unknown → treat as unknown, go to step 5
- Step 5 (Land at the nearest suitable airport; consider emergency descent); if it fails or is cancelled: ask ATC for vectors and a priority landing
- Step 6 (Smoke removal after landing); if it fails or is cancelled: evacuation (Section 9.6)
**Safe-State Picture.** smoke stopped or contained; both pilots on oxygen and communicating; aircraft on a direct route to the nearest suitable airport; no loss of flight instruments

## §4.3 CARGO SMOKE FWD(AFT)
Page: 4-06
Reference EM-4.3 · Phase: any · Applies to: A320neo, A321neo
**Problem.** Smoke detected in a cargo compartment.
**Alarms.** CRC; MASTER WARN red; CARGO SMOKE pushbutton light.
**Visible indications.**
- E/WD: CARGO SMOKE FWD or AFT
- SD CRUISE / COND page: cargo ventilation closed
- DISCH pushbutton armed
**Memory items.** None.
**Actions.**
1. CARGO VENT isolation valves close automatically; verify.
2. CARGO SMOKE DISCH pushbutton — PUSH (agent bottle).
3. Land at the nearest suitable airport.
4. After landing: if smoke persists, evacuate; do not open the cargo door.
5. Second bottle discharges automatically or manually later in the flight, per ECAM.
**Practical solution.** Inform cabin crew and prepare the cabin. Do not open doors before fire services arrive. A cargo fire should be fought with agent while the aircraft descends.
**A320 vs A321.** A321 has longer holds and may carry ACT fuel tanks; coordinate with maintenance on tank status.
**AeroAssist follow-up questions.**
- Q: Forward or aft cargo? → Selects the correct DISCH.
- Q: Is the smoke warning still on after discharge? → Step 3–4.
**Verification sheet V-4.3 (page 13-14), alternates.**
- Step 1 (Verify the cargo ventilation is closed); if it fails or is cancelled: select the cargo vent switch OFF manually
- Step 2 (CARGO SMOKE DISCH pushbutton PUSH); if it fails or is cancelled: check the guard and push again; if no discharge, go to step 3
- Step 3 (Land at the nearest suitable airport); if it fails or is cancelled: ask ATC for priority and vectors
- Step 4 (After landing, do not open the cargo door); if it fails or is cancelled: evacuate if smoke persists in the cabin
- Step 5 (Second bottle discharge as directed by ECAM); if it fails or is cancelled: if it does not discharge, land sooner and brief for evacuation
**Safe-State Picture.** CARGO SMOKE message cleared or contained; vent valves closed; agent discharged; landing airport selected

## §4.4 LAV SMOKE
Page: 4-08
Reference EM-4.4 · Phase: any · Applies to: A320neo, A321neo
**Problem.** Smoke detected in a lavatory.
**Alarms.** Single chime or CRC per detector; MASTER CAUT amber.
**Visible indications.**
- E/WD: LAV SMOKE
- Cabin attendant panel: LAV SMOKE light
**Memory items.** None.
**Actions.**
1. Cabin crew inspect the lavatory with fire gloves and fire extinguisher.
2. If a fire is confirmed, extinguish and report.
3. If the source is not found or smoke continues: treat as §4.2.
4. Land at the nearest suitable airport if fire cannot be controlled.
**Practical solution.** Most LAV smoke events are caused by smoking or a bin fire; the cabin crew can extinguish them. Keep the door closed; monitor.
**A320 vs A321.** A321 has more lavatories; identify the location precisely.
**AeroAssist follow-up questions.**
- Q: Did the cabin crew find the source? → Step 2–3.
- Q: Is there still smoke after extinguishing? → Step 4.
**Verification sheet V-4.4 (page 13-15), alternates.**
- Step 1 (Cabin crew inspect the lavatory with fire gloves and extinguisher); if it fails or is cancelled: cabin crew use the nearest second extinguisher
- Step 2 (If fire is confirmed, extinguish); if it fails or is cancelled: use the second extinguisher; keep the door closed
- Step 3 (If the source is not found or smoke continues, treat as Section 4.2); if it fails or is cancelled: none, go to Section 4.2
- Step 4 (Land at the nearest suitable airport if fire is not controlled); if it fails or is cancelled: ask ATC for priority
**Safe-State Picture.** LAV SMOKE message cleared; cabin reports fire out; no smoke in the cabin

## §5.1 HYD G+Y SYS LO PR — Double Hydraulic Failure
Page: 5-01
Reference EM-5.1 · Phase: any · Applies to: A320neo, A321neo
**Problem.** Green and Yellow hydraulic systems have lost pressure. Only the Blue system remains.
**Alarms.** CRC and MASTER WARN red.
**Visible indications.**
- E/WD: HYD G+Y SYS LO PR, F/CTL ALTN LAW
- SD HYD page: G and Y pressure low; B system normal
- Flight control surfaces reduced; no normal brakes; no nose wheel steering
**Memory items.** None.
**Actions.**
1. Maintain speed; use Blue-only flight controls.
2. Do not use speedbrakes (limited availability).
3. Gear: gravity extension (§3.2).
4. Flaps: slow extension; use configuration as per ECAM.
5. Landing: no reverse thrust; use alternate brakes and accumulators; long landing distance.
6. Declare MAYDAY. Request the longest runway.
**Practical solution.** Plan a long straight-in approach with early gear extension. Land with VAPP higher than normal. Stop using alternate brake with gentle pedal pressure; keep the parking brake on after stopping.
**A320 vs A321.** A321 requires higher approach speed and longer landing distance with this failure; choose the longest runway available.
**AeroAssist follow-up questions.**
- Q: Which hydraulic systems show low pressure? → Confirms G+Y versus single failure.
- Q: Have you extended the gear manually? → §3.2.
- Q: What is the landing distance required? → Performance check.
**Verification sheet V-5.1 (page 13-16), alternates.**
- Step 1 (Maintain speed, fly manually if needed); if it fails or is cancelled: use smaller, smoother inputs; autopilot off if erratic
- Step 2 (Do not use speedbrakes); if it fails or is cancelled: use thrust and descent profile to lose speed
- Step 3 (Gravity gear extension (Section 3.2)); if it fails or is cancelled: Section 3.1 alternates
- Step 4 (Flaps by slow extension); if it fails or is cancelled: use the lower flap setting the ECAM allows; compute landing speed
- Step 5 (Plan landing with no reverse and alternate braking); if it fails or is cancelled: divert to a longer runway
- Step 6 (MAYDAY; request the longest runway); if it fails or is cancelled: 121.5, second radio
**Safe-State Picture.** Blue system pressure normal; aircraft controllable; gear down and locked; flaps set; longest runway selected; fire services on standby

## §5.2 HYD B SYS LO PR — Single Hydraulic Failure
Page: 5-04
Reference EM-5.2 · Phase: any · Applies to: A320neo, A321neo
**Problem.** Blue system low pressure. Flaps and slats move slowly; some spoilers may be lost.
**Alarms.** Single chime, MASTER CAUT amber.
**Visible indications.**
- E/WD: HYD B SYS LO PR
- SD HYD page: B pressure low; ELEC PUMP B may be required
**Memory items.** None.
**Actions.**
1. ELEC PUMP B — OFF, check pressure.
2. If pressure is not restored: fly with the remaining systems.
3. Flap extension is slower; use Config 3 landing if necessary.
4. Land at the nearest suitable airport.
**Practical solution.** The aircraft remains controllable. Add distance for slower flap extension and reduced spoilers.
**A320 vs A321.** A321 may need Config 3 or FULL at a higher speed; check landing distance.
**AeroAssist follow-up questions.**
- Q: Does ELEC PUMP B restore pressure? → Step 1–2.
- Q: Which flap configuration can you reach? → Step 3.
**Verification sheet V-5.2 (page 13-17), alternates.**
- Step 1 (ELEC PUMP B OFF, check pressure); if it fails or is cancelled: if pressure is zero, continue to step 2
- Step 2 (Fly with the remaining systems); if it fails or is cancelled: apply Section 5.1 alternates if a second system fails
- Step 3 (Plan a slower flap extension; Config 3 landing if needed); if it fails or is cancelled: use the lower flap setting and a higher speed
- Step 4 (Land at the nearest suitable airport); if it fails or is cancelled: ask ATC for priority
**Safe-State Picture.** only the B system faulted; G and Y at normal pressure; flaps set; landing planned

## §5.3 F/CTL ALTN LAW — Alternate Law
Page: 5-05
Reference EM-5.3 · Phase: any · Applies to: A320neo, A321neo
**Problem.** Flight control computers have reverted to alternate law; several protections are lost.
**Alarms.** Single chime or CRC depending on cause.
**Visible indications.**
- E/WD: F/CTL ALTN LAW (PROT LOST)
- PFD: amber X marks on speed limits; USE MAN PITCH TRIM (if in direct law)
- Maximum speed limited to 320 kt (demo)
**Memory items.** None.
**Actions.**
1. Disengage autopilot if behaviour is abnormal; fly manually.
2. Respect speed limits; avoid abrupt inputs.
3. Do not rely on stall or overspeed protection; monitor speed.
4. On gear extension, the system may revert to direct law: use manual pitch trim.
5. Land at the nearest suitable airport.
**Practical solution.** Alternate law is flyable. Small, smooth inputs; no sideslip.
**A320 vs A321.** A321 may have a higher stall margin requirement; check VAPP.
**AeroAssist follow-up questions.**
- Q: Is the display showing USE MAN PITCH TRIM? → Step 4.
- Q: What caused the downgrade (hydraulics, ADR, computer)? → Selects the linked entry.
**Verification sheet V-5.3 (page 13-18), alternates.**
- Step 1 (Autopilot off if behaviour is abnormal); if it fails or is cancelled: use the instinctive disconnect button
- Step 2 (Respect the speed limits); if it fails or is cancelled: reduce speed gently; no sudden inputs
- Step 3 (Do not rely on stall or overspeed protection); if it fails or is cancelled: PM calls speed every 10 seconds
- Step 4 (Expect direct law on gear extension; use manual pitch trim); if it fails or is cancelled: trim wheel by hand
- Step 5 (Land at the nearest suitable airport); if it fails or is cancelled: ask ATC for priority
**Safe-State Picture.** stable flight in alternate law; speed inside limits; manual trim ready; landing airport selected

## §5.4 NAV IAS DISCREPANCY — Unreliable Airspeed
Page: 5-07
Reference EM-5.4 · Phase: any · Applies to: A320neo, A321neo
**Problem.** Airspeed indications disagree or are clearly wrong. Typical cause: blocked pitot probes.
**Alarms.** Single chime or CRC; AP and A/THR may disconnect.
**Visible indications.**
- E/WD: NAV IAS DISCREPANCY
- PFD: speed differs between captain and F/O; speed flag or red SPD
- Overspeed or stall warning may be false
**Memory items.** (Only if safe conditions)
- AUTOPILOT — OFF
- AUTOTHRUST — OFF
- FLIGHT DIRECTORS — OFF
- PITCH and THRUST — SET per phase (takeoff and climb: TOGA and pitch 15°; cruise: pitch about 5° and CLB thrust — demo values)
**Actions.**
1. Apply the memory items.
2. Level off using pitch and thrust only.
3. Use GPS speed and attitude as references.
4. Follow the unreliable-speed table for pitch and thrust.
5. Land with flaps and gear as required.
**Practical solution.** Fly pitch and thrust, not speed. Declare PAN PAN. Use the flight-path table.
**A320 vs A321.** A321 tables differ slightly; use the correct table.
**AeroAssist follow-up questions.**
- Q: Do all three airspeed indications disagree? → Confirms entry.
- Q: Are you above or below transition altitude? → Selects pitch/thrust table.
**Verification sheet V-5.4 (page 13-19), alternates.**
- Step 1 (AP, A/THR and flight directors OFF (if safe)); if it fails or is cancelled: disconnect by hand; check the FMA
- Step 2 (Set pitch and thrust for the phase of flight); if it fails or is cancelled: use GPS altitude and ground speed as a reference
- Step 3 (Level off using pitch and thrust only); if it fails or is cancelled: use standby altimeter
- Step 4 (Use the unreliable-speed table for pitch and thrust); if it fails or is cancelled: fly known safe pitch and thrust; ask ATC for radar speed
- Step 5 (Land with flaps and gear as required); if it fails or is cancelled: divert to a long runway
**Safe-State Picture.** aircraft level; pitch and thrust stable; one reliable speed source identified or speed known from the table; ATC informed

## §6.1 CAB PR EXCESS CAB ALT — Rapid Decompression / Emergency Descent
Page: 6-01
Reference EM-6.1 · Phase: climb, cruise · Applies to: A320neo, A321neo
**Problem.** Cabin altitude exceeds 9,550 ft (demo) and rises: loss of pressurisation, possibly a structural or outflow-valve failure.
**Alarms.**
- CRC and MASTER WARN red
- Possible loud noise, mist in the cabin, ear pain
- Passenger masks drop at cabin altitude of about 14,000 ft
**Visible indications.**
- E/WD: CAB PR EXCESS CAB ALT
- SD CAB PRESS page: cabin altitude and delta-P in red; rising cabin vertical speed
**Memory items.**
- CREW OXYGEN MASKS — ON (100%)
- COMMUNICATION — ESTABLISH (crew to crew)
- EMERGENCY DESCENT — INITIATE if cabin altitude cannot be controlled
**Actions.**
1. Masks on, comms established. PF flies; PM coordinates.
2. Autopilot: set altitude to 10,000 ft or MEA, whichever is higher; pull to open descent.
3. Speed brakes — FULL; speed — MAX (not exceeding VMO/MMO).
4. ENGINE MODE SEL — IGN (if turbulence or icing).
5. Transponder — 7700; ATC — MAYDAY, state intentions.
6. Cabin crew: use portable oxygen; passengers remain seated with masks.
7. Level off at the safe altitude; assess diversion.
**Practical solution.** Descent should be started quickly; time of useful consciousness at FL390 is under one minute. After levelling, check terrain and fuel. If structural damage is suspected, descend at the reduced speed.
**A320 vs A321.** A321 has a larger cabin volume; passenger oxygen deployment may take longer to reach all rows. Aft cabin crew should confirm deployment.
**AeroAssist follow-up questions.**
- Q: What is the cabin altitude and is it increasing? → Confirms entry.
- Q: Are your oxygen masks on and communication established? → Memory items.
- Q: What is the safe altitude (MEA) in your area? → Step 2.
**Verification sheet V-6.1 (page 13-20), alternates.**
- Step 1 (Crew oxygen masks ON); if it fails or is cancelled: use the portable oxygen set
- Step 2 (Establish communication); if it fails or is cancelled: use hand signals, second jack
- Step 3 (Altitude knob: set 10,000 ft or MEA, pull to descend); if it fails or is cancelled: select vertical speed and manual descent
- Step 4 (Speedbrake FULL, speed MAX); if it fails or is cancelled: lower the nose to maintain speed, stay within VMO/MMO
- Step 5 (ENG MODE SEL to IGN if needed); if it fails or is cancelled: leave it, it is not essential
- Step 6 (Squawk 7700 and MAYDAY); if it fails or is cancelled: 121.5, second radio
- Step 7 (Level off at the safe altitude; check cabin altitude); if it fails or is cancelled: continue descent to the lower safe altitude and check structure
**Safe-State Picture.** cabin altitude below 10,000 ft and falling; aircraft level at the safe altitude; both pilots on oxygen; passengers on masks; ATC informed

## §6.2 ELEC EMER CONFIG
Page: 6-04
Reference EM-6.2 · Phase: any · Applies to: A320neo, A321neo
**Problem.** Total loss of main AC power: both engine generators and APU generator are lost. The aircraft is on the Ram Air Turbine (RAT) and batteries.
**Alarms.** CRC; MASTER WARN red; RAT deployment noise.
**Visible indications.**
- E/WD: ELEC EMER CONFIG
- Only captain's PFD and ND (and E/WD) available; several displays dark
- Standby instruments visible
**Memory items.** None (ECAM-driven).
**Actions.**
1. Fly manually if the autopilot disconnects; keep speed above 140 kt (demo).
2. RAT — confirm deployed (MAN ON if required).
3. Attempt engine generator reset only as directed by ECAM.
4. Gear: gravity extension (§3.2).
5. Land at the nearest suitable airport.
6. Landing speed is higher; no reverse thrust available on some systems.
**Practical solution.** Battery life is limited. Prioritise a direct approach to the nearest runway. Use only the available flight instruments.
**A320 vs A321.** A321 landing distance is longer in this configuration; choose the longest runway.
**AeroAssist follow-up questions.**
- Q: Is the RAT deployed? → Step 2.
- Q: Which displays are available? → Confirms emergency configuration.
- Q: Where is the nearest suitable runway? → Step 5.
**Verification sheet V-6.2 (page 13-21), alternates.**
- Step 1 (Fly manually and keep speed above 140 kt); if it fails or is cancelled: use the standby instruments
- Step 2 (Confirm the RAT is deployed); if it fails or is cancelled: press the RAT MAN ON pushbutton
- Step 3 (Reset the generator only as the ECAM directs); if it fails or is cancelled: skip the reset; stay in emergency configuration
- Step 4 (Gravity gear extension (Section 3.2)); if it fails or is cancelled: Section 3.1 alternates
- Step 5 (Land at the nearest suitable airport); if it fails or is cancelled: ask ATC for vectors by radio
- Step 6 (Plan a higher landing speed and a longer roll); if it fails or is cancelled: choose the longest runway
**Safe-State Picture.** RAT extended; emergency generator on line; captain's PFD and ND available; gear down; runway selected

## §7.1 FUEL LEAK — Suspected
Page: 7-01
Reference EM-7.1 · Phase: any · Applies to: A320neo, A321neo
**Problem.** Fuel quantity decreases faster than expected, or fuel used does not match the fuel remaining.
**Alarms.** Single chime; MASTER CAUT amber.
**Visible indications.**
- E/WD: FUEL L(R) WING TK LO LVL or FUEL IMBALANCE; FOB differs from FOB + F.USED
- Visible fuel from the wing or engine (if seen from the cabin)
**Memory items.** None.
**Actions.**
1. Compare FOB with FOB + F.USED at fixed times.
2. If a leak is suspected from an engine: perform §2.1 (engine shutdown); close cross-feed.
3. If the leak is from a tank: isolate with the cross-feed shut.
4. Land at the nearest suitable airport; recompute fuel.
**Practical solution.** Do not cross-feed if the leak is suspected from one side. Consider the engine on the leaking side as the likely source.
**A321 vs A320.** A321 with ACT: check ACT transfer status.
**AeroAssist follow-up questions.**
- Q: Does FOB match FOB + F.USED? → Step 1.
- Q: Do you see fuel leaking from an engine or wing? → Step 2.
**Verification sheet V-7.1 (page 13-22), alternates.**
- Step 1 (Compare FOB with FOB + F.USED at fixed times); if it fails or is cancelled: use the FMS fuel prediction and flight-plan fuel
- Step 2 (If an engine leak is suspected, shut that engine down (Section 2.1 or 2.3)); if it fails or is cancelled: close cross-feed and isolate; Section 2.3 alternates
- Step 3 (If a tank leak, keep cross-feed closed); if it fails or is cancelled: close it manually by the pushbutton
- Step 4 (Land at the nearest suitable airport; recompute fuel); if it fails or is cancelled: assume the worst case and land sooner
**Safe-State Picture.** leak source isolated; fuel quantity steady; landing airport selected with enough fuel

## §7.2 Low Fuel — MINIMUM FUEL / MAYDAY FUEL
Page: 7-03
Reference EM-7.2 · Phase: any · Applies to: A320neo, A321neo
**Problem.** Fuel remaining is at or below the final reserve.
**Alarms.** Single chime; LOW FUEL amber at about 750 kg per tank (demo).
**Visible indications.**
- E/WD: FUEL L(R) WING TK LO LVL
- SD: fuel quantity in amber
**Memory items.** None.
**Actions.**
1. Declare MINIMUM FUEL if fuel at destination is predicted below final reserve.
2. Declare MAYDAY MAYDAY MAYDAY FUEL if predicted landing fuel is below final reserve.
3. Request priority landing.
4. Check fuel burn and descent profile.
**Practical solution.** Choose the shortest route. Avoid missed approach. Plan for one approach only.
**A320 vs A321.** A321 burns more fuel at the same range; compute the alternate sooner. If ACT fuel transfer is faulty, usable fuel may be less than indicated.
**AeroAssist follow-up questions.**
- Q: What is your fuel on board and predicted landing fuel? → Step 1–2.
- Q: Is your ACT transfer working? → A321 only.
**Verification sheet V-7.2 (page 13-23), alternates.**
- Step 1 (Declare MINIMUM FUEL if predicted landing fuel will be below the final reserve); if it fails or is cancelled: use any frequency; try 121.5
- Step 2 (Declare MAYDAY FUEL if the landing fuel is predicted below the final reserve); if it fails or is cancelled: second radio or ACARS
- Step 3 (Request a priority landing); if it fails or is cancelled: ask for the nearest runway and vectors
- Step 4 (Check burn and descent profile); if it fails or is cancelled: reduce thrust and speed to the best range or endurance speed
**Safe-State Picture.** priority landing granted; predicted landing fuel above zero with a single approach planned; no further fuel alarms

## §8.1 WINDSHEAR — Reactive and Predictive
Page: 8-01
Reference EM-8.1 · Phase: takeoff, approach, landing · Applies to: A320neo, A321neo
**Problem.** Sudden change in wind direction or speed on takeoff or approach, causing lift loss.
**Alarms.**
- Synthetic voice: "WINDSHEAR, WINDSHEAR, WINDSHEAR" (reactive)
- "WINDSHEAR AHEAD" (predictive, weather radar)
- Red W/S icon on PFD; amber predictive icon on ND
**Visible indications.** PFD: speed trend sudden drop; SRS guidance; red windshear symbol.
**Memory items.**
- TOGA (thrust)
- PITCH — follow SRS or full back stick if needed
- WINGS LEVEL
- DO NOT CHANGE CONFIGURATION unless required for terrain clearance
**Actions.**
1. Apply memory items immediately.
2. Autopilot may stay engaged until terrain clearance; PF may take manual control.
3. Continue until clear of the windshear.
4. Inform ATC, then re-brief and climb or divert.
**Practical solution.** Take-off with predictive windshear alert: delay takeoff. On approach: go-around, do not penetrate.
**A320 vs A321.** A321 is more sensitive to windshear at higher approach speeds; add speed margin and brief earlier.
**AeroAssist follow-up questions.**
- Q: Reactive or predictive windshear? → Selects action.
- Q: Are you above or below 1,000 ft? → Step 2.
**Verification sheet V-8.1 (page 13-24), alternates.**
- Step 1 (TOGA); if it fails or is cancelled: push the levers fully forward by hand
- Step 2 (Pitch: follow SRS; full back stick if needed); if it fails or is cancelled: pitch up to the maximum stick allows, protect speed
- Step 3 (Wings level); if it fails or is cancelled: use up to 15° bank only if required for terrain
- Step 4 (Do not change configuration); if it fails or is cancelled: none
- Step 5 (Continue until clear; inform ATC); if it fails or is cancelled: keep TOGA until the warning stops
**Safe-State Picture.** windshear warning off; positive climb; speed above VLS and rising; ATC informed

## §8.2 GPWS — TERRAIN / PULL UP
Page: 8-02
Reference EM-8.2 · Phase: any, mainly approach · Applies to: A320neo, A321neo
**Problem.** Ground Proximity Warning System detects an unsafe closure to terrain.
**Alarms.**
- "TERRAIN TERRAIN, PULL UP" or "PULL UP"
- "SINK RATE", "DON'T SINK", "TOO LOW TERRAIN", "GLIDESLOPE"
- Red GPWS PULL UP light
**Visible indications.** ND: terrain in red; red GPWS light.
**Memory items.**
- AUTOPILOT — OFF
- PITCH — FULL BACK STICK and follow guidance
- THRUST — TOGA
- SPEED BRAKES — RETRACT
- WINGS — LEVEL (unless escape is needed)
- DO NOT CHANGE CONFIGURATION
**Actions.**
1. Apply memory items for PULL UP or TERRAIN with red indication.
2. Continue until the warning stops.
3. Inform ATC and re-plan.
**Practical solution.** Do not debate the warning. Pull up first, analyse later. Visual conditions with clear terrain knowledge may permit a caution ("SINK RATE") to be corrected without a go-around.
**A320 vs A321.** A321 approach speed is higher: sink rate warnings can occur on steeper approaches.
**AeroAssist follow-up questions.**
- Q: Which GPWS call did you hear? → Distinguishes caution from warning.
- Q: Is the warning still active? → Step 2.
**Verification sheet V-8.2 (page 13-25), alternates.**
- Step 1 (Autopilot OFF); if it fails or is cancelled: instinctive disconnect button
- Step 2 (Pitch: full back stick); if it fails or is cancelled: if the stick will not move, pull with both hands
- Step 3 (Thrust TOGA); if it fails or is cancelled: push levers fully
- Step 4 (Speedbrakes retract); if it fails or is cancelled: none
- Step 5 (Wings level); if it fails or is cancelled: bank only as needed for a known terrain escape
- Step 6 (Hold until the warning stops); if it fails or is cancelled: keep climbing to the safe altitude
**Safe-State Picture.** GPWS silent; terrain not red on the ND; climbing at a safe speed above the MEA

## §8.3 TCAS — TA and RA
Page: 8-04
Reference EM-8.3 · Phase: any · Applies to: A320neo, A321neo
**Problem.** Another aircraft is on a conflicting flight path.
**Alarms.**
- "TRAFFIC, TRAFFIC" (Traffic Advisory)
- "CLIMB, CLIMB", "DESCEND, DESCEND", "MONITOR VERTICAL SPEED", "CLEAR OF CONFLICT" (Resolution Advisory)
**Visible indications.** ND traffic symbols (amber and red); PFD red and green vertical speed arc.
Memory items (RA).
- FOLLOW THE RA (disconnect AP if it does not follow, or use AP/FD TCAS mode)
- DO NOT MANOEUVRE AGAINST AN RA
- Notify ATC: "TCAS RA"
**Actions.**
1. TA: look for traffic, no manoeuvre.
2. RA: follow the vertical speed guidance with smooth inputs.
3. When clear: "CLEAR OF CONFLICT", return to clearance, inform ATC.
**Practical solution.** An RA takes priority over an ATC instruction. Report promptly.
**A320 vs A321.** None.
**AeroAssist follow-up questions.**
- Q: TA or RA? → Step 1 or 2.
- Q: Are you following the red/green arc? → Step 2.
**Verification sheet V-8.3 (page 13-26), alternates.**
- Step 1 (TA: look for the traffic); if it fails or is cancelled: ask ATC for traffic information
- Step 2 (RA: follow the vertical speed guidance); if it fails or is cancelled: disconnect the autopilot and fly the arc by hand
- Step 3 (When "CLEAR OF CONFLICT" is heard, return to the clearance); if it fails or is cancelled: ask ATC for a new clearance
- Step 4 (Report "TCAS RA" to ATC); if it fails or is cancelled: second radio
**Safe-State Picture.** "CLEAR OF CONFLICT" heard; traffic symbols not red; back on the assigned level; ATC informed

## §8.4 STALL WARNING — STALL STALL
Page: 8-05
Reference EM-8.4 · Phase: any · Applies to: A320neo, A321neo
**Problem.** Angle of attack has reached the stall warning threshold.
**Alarms.** Cricket sound and voice "STALL, STALL"; MASTER WARN red.
**Visible indications.** PFD: speed below VLS; AOA information; possible buffet.
**Memory items.**
- NOSE DOWN PITCH CONTROL — APPLY
- BANK — WINGS LEVEL
- THRUST — TOGA
- SPEED BRAKES — RETRACT
- DO NOT CHANGE CONFIGURATION unless required
**Actions.**
1. Apply memory items to reduce AOA until the warning stops.
2. Recover speed, then level the aircraft or climb.
3. Re-assess.
**Practical solution.** Reduce AOA first; do not rely on bank to recover. Use full thrust only if needed.
**A320 vs A321.** None.
**AeroAssist follow-up questions.**
- Q: Is the stall warning still sounding? → Step 1.
- Q: Is the airspeed indication reliable? → §5.4.
**Verification sheet V-8.4 (page 13-27), alternates.**
- Step 1 (Nose-down pitch control); if it fails or is cancelled: push the stick forward until the warning stops
- Step 2 (Wings level); if it fails or is cancelled: use rudder and aileron gently
- Step 3 (Thrust TOGA); if it fails or is cancelled: push levers fully
- Step 4 (Speedbrakes retract); if it fails or is cancelled: none
- Step 5 (Recover speed, then level off or climb); if it fails or is cancelled: check speed reliability, go to Section 5.4
**Safe-State Picture.** stall warning silent; speed above VLS; altitude steady or climbing

## §8.5 OVERSPEED
Page: 8-06
Reference EM-8.5 · Phase: climb, cruise, descent · Applies to: A320neo, A321neo
**Problem.** Speed above VMO or MMO.
**Alarms.** CRC ("OVERSPEED" aural) and MASTER WARN red.
**Visible indications.** PFD: speed above VMO/MMO; red speed band.
**Memory items.** None.
**Actions.**
1. Reduce thrust to idle.
2. Use speedbrakes if required (not above VMO + 40 kt).
3. Disengage autopilot if the autopilot does not recover.
4. Return to normal speed.
**Practical solution.** Overspeed is usually from wind changes or high descent rate; prompt recovery avoids structural stress.
**A320 vs A321.** None.
**AeroAssist follow-up questions.**
- Q: What speed are you at and what is VMO? → Confirms entry.
- Q: Is the autopilot engaged? → Step 3.
**Verification sheet V-8.5 (page 13-28), alternates.**
- Step 1 (Reduce thrust to idle); if it fails or is cancelled: A/THR off, set idle by hand
- Step 2 (Speedbrakes if required (not above VMO + 40 kt)); if it fails or is cancelled: raise the nose smoothly
- Step 3 (Autopilot off if it does not recover); if it fails or is cancelled: instinctive disconnect
- Step 4 (Return to normal speed); if it fails or is cancelled: check for a faulty speed source (Section 5.4)
**Safe-State Picture.** speed below VMO/MMO; overspeed message off; speedbrakes retracted; aircraft steady

## §9.1 REJECTED TAKEOFF (RTO) — Non-Engine Causes
Page: 9-01
Reference EM-9.1 · Phase: takeoff roll · Applies to: A320neo, A321neo
**Problem.** A malfunction, warning or unsafe condition occurs during the takeoff roll.
**Alarms.** CRC, MASTER WARN; takeoff configuration warning ("CONFIG") if flaps, slats or trim are wrong; ECAM warning inhibited from 80 kt.
**Visible indications.** E/WD warning; thrust loss; tyre noise or vibration; airframe abnormality.
**Memory items.**
- Captain: "STOP"
- THRUST LEVERS — IDLE; REVERSE — MAX
- MAX BRAKING (autobrake MAX if armed)
- GROUND SPOILERS — CONFIRM
**Actions.**
1. Below 100 kt: reject for any ECAM warning, fire or abnormal sound.
2. Between 100 kt and V1: reject for fire, engine failure, thrust loss, unsafe condition, or loss of control.
3. Above V1: continue unless the aircraft is unable to fly.
4. After stopping: parking brake, ATC, cabin crew, fire services if needed; do not evacuate unless fire or danger.
5. Brake temperature check: see §3.4.
**Practical solution.** The decision belongs to the Captain. Reject smoothly and early; do not delay the first action. Hot brakes and fuse-plug release are likely after an RTO from high speed; chock and wait.
**A320 vs A321.** A321 stops later at the same speed; RTO from high speed with a heavy A321 has the highest brake energy.
**AeroAssist follow-up questions.**
- Q: What is your ground speed and V1? → Steps 1–3.
- Q: Did the aircraft stop and are brakes hot? → §3.4.
**Verification sheet V-9.1 (page 13-29), alternates.**
- Step 1 (Captain calls "STOP" and closes the thrust levers to IDLE); if it fails or is cancelled: close levers by hand if the call is not heard
- Step 2 (Reverse maximum); if it fails or is cancelled: if reverse fails, use maximum braking and spoilers
- Step 3 (Maximum braking); if it fails or is cancelled: manual braking
- Step 4 (Ground spoilers confirm); if it fails or is cancelled: if not deployed, use the maximum braking and reversers
- Step 5 (After stopping: parking brake, ATC, cabin, fire services); if it fails or is cancelled: tell ATC and fire services; Section 9.6 if fire
**Safe-State Picture.** aircraft stopped, parking brake on, brake temperature checked, no fire, passengers safe

## §9.2 TAIL STRIKE
Page: 9-03
Reference EM-9.2 · Phase: rotation, landing flare · Applies to: A320neo, A321neo (higher risk on A321)
**Problem.** The rear fuselage touches the runway during takeoff or landing.
**Alarms.** No standard aural alarm; crew may feel a thump or hear a scraping sound; cabin crew may report.
**Visible indications.**
- Possible pressurisation problem (pack or outflow valve damage)
- Pitch attitude above the tail-strike limit at rotation (demo: 11.7° A320 / 10.0° A321 with gear on ground)
- CAB PR warnings if the pressure bulkhead is damaged
**Memory items.** None.
**Actions.**
1. Continue climb to a safe altitude; keep the cabin altitude under control.
2. Do not pressurise above the pressure limit until inspected.
3. If cabin pressure cannot be maintained: §6.1.
4. Land at the nearest suitable airport; inform ATC and cabin crew.
5. Tower to check the aircraft by flyby if possible.
**Practical solution.** Treat a suspected tail strike as a pressure-bulkhead damage case. Fly with the cabin unpressurised if necessary at a lower altitude.
**A320 vs A321.** A321 is longer, so the tail contact angle is smaller. Avoid over-rotation and high flare angles; stay on the SRS or the normal rotation rate.
**AeroAssist follow-up questions.**
- Q: Did you feel or hear a tail contact? → Step 1.
- Q: Is the cabin pressure stable? → Step 2–3.
- Q: Which aircraft type? → Selects A320 or A321 angle.
**Verification sheet V-9.2 (page 13-30), alternates.**
- Step 1 (Continue the climb to a safe altitude); if it fails or is cancelled: hand-fly
- Step 2 (Do not pressurise above the limit until inspected); if it fails or is cancelled: stay below 10,000 ft if pressurisation is doubtful
- Step 3 (If cabin pressure cannot be held, apply Section 6.1); if it fails or is cancelled: descent per Section 6.1
- Step 4 (Land at the nearest suitable airport; inform ATC and the cabin); if it fails or is cancelled: ask for a flyby inspection
- Step 5 (Tower to check the aircraft by flyby if possible); if it fails or is cancelled: ground crew inspect after landing
**Safe-State Picture.** cabin pressure steady, no CAB PR message, ATC and cabin informed, landing airport chosen

## §9.3 BIRD STRIKE / FOREIGN OBJECT DAMAGE
Page: 9-04
Reference EM-9.3 · Phase: takeoff, initial climb, approach · Applies to: A320neo, A321neo
**Problem.** Impact with a bird or object: engine damage, windshield, probe or airframe.
**Alarms.** Depends on damage: engine fail (§2.3), vibration advisory (§2.4), windshield crack.
**Visible indications.**
- Thump, smell of burning in the cabin
- Engine parameters abnormal (EGT, N1, vibration)
- Windshield damage; airspeed indication abnormal
**Memory items.** None.
**Actions.**
1. Fly the aircraft; continue the takeoff if above V1.
2. Check engine parameters; apply §2.3 or §2.4 if indicated.
3. Check pitot probe indications; apply §5.4 if unreliable.
4. Cabin: inspect, report smell or smoke (§4.2).
5. Land at the nearest suitable airport.
**Practical solution.** Birds are more frequent at low altitude. Engine ingestion with smell or vibration should be treated as engine damage.
**A320 vs A321.** None.
**AeroAssist follow-up questions.**
- Q: Do any engine parameters look abnormal? → Step 2.
- Q: Is the airspeed reliable? → Step 3.
**Verification sheet V-9.3 (page 13-31), alternates.**
- Step 1 (Fly the aircraft; continue if above V1); if it fails or is cancelled: PM calls speed and altitude
- Step 2 (Check engine parameters; apply Section 2.3 or 2.4); if it fails or is cancelled: treat any abnormal parameter as damage
- Step 3 (Check pitot probe indications; Section 5.4 if unreliable); if it fails or is cancelled: use the standby speed
- Step 4 (Cabin: inspect for smell or smoke (Section 4.2)); if it fails or is cancelled: Section 4.2
- Step 5 (Land at the nearest suitable airport); if it fails or is cancelled: ask ATC for priority
**Safe-State Picture.** engine parameters normal; speeds agree; no smoke or smell; landing planned

## §9.4 GO-AROUND WITH A FAILURE
Page: 9-05
Reference EM-9.4 · Phase: approach, landing · Applies to: A320neo, A321neo
**Problem.** The approach is unstable or a failure requires a go-around, possibly with one engine inoperative.
**Alarms.** Configuration warnings; GPWS "SINK RATE" or "TOO LOW" when relevant.
**Visible indications.** PFD: speed, flight path, green dot, SRS on go-around.
**Memory items.**
- TOGA — apply
- PITCH — SRS
- FLAPS — RETRACT ONE STEP
- POSITIVE RATE — GEAR UP
**Actions.**
1. Apply TOGA; call "GO-AROUND, FLAPS".
2. Follow the SRS and the go-around path.
3. With one engine: rudder for yaw, retract flaps on schedule, accelerate to Green Dot.
4. Notify ATC; re-plan the approach or divert.
**Practical solution.** A go-around is the safest option if the approach is not stable by 1,000 ft IMC or 500 ft VMC.
**A320 vs A321.** A321 has less tail clearance: avoid pitching above the SRS target during the go-around.
**AeroAssist follow-up questions.**
- Q: Are you above or below the decision altitude? → Decides go-around.
- Q: Is one engine out? → Step 3.
**Verification sheet V-9.4 (page 13-32), alternates.**
- Step 1 (TOGA and call "GO-AROUND, FLAPS"); if it fails or is cancelled: push the levers manually
- Step 2 (Follow SRS; flap one step up); if it fails or is cancelled: if flaps stick, Section 5.3
- Step 3 (Positive rate: gear UP); if it fails or is cancelled: leave down, Section 3.3
- Step 4 (One engine out: rudder, Green Dot, accelerate); if it fails or is cancelled: rudder trim, MCT
**Safe-State Picture.** climbing on the go-around path; speed at or above Green Dot; configuration clean; ATC informed

## §9.5 OVERWEIGHT LANDING / LONG LANDING / RUNWAY OVERRUN RISK
Page: 9-06
Reference EM-9.5 · Phase: landing · Applies to: A320neo, A321neo
**Problem.** Landing above the maximum landing weight, or landing long on a short or wet runway.
**Alarms.** No specific alarm; ECAM may show LDG WT ABOVE MAX (demo).
**Visible indications.** Gross weight greater than the maximum landing weight (A320: demo 67,400 kg; A321: demo 79,200 kg); higher VAPP; reduced margin.
**Memory items.** None.
**Actions.**
1. Confirm the weight and the landing distance with the performance tool.
2. Use Config FULL if allowed, autobrake MEDIUM or HIGH.
3. Aim for the touchdown zone; no float.
4. After touchdown: reversers MAX, brakes smoothly, then check brake temperature.
5. If the runway is short or contaminated: divert to a longer runway.
**Practical solution.** An overweight landing is acceptable in an emergency, but the aircraft must be inspected afterwards. Burn fuel if time allows.
**A320 vs A321.** The A321 is more frequently overweight after return; plan fuel burn early.
**AeroAssist follow-up questions.**
- Q: What is your landing weight and runway length? → Step 1.
- Q: Is the runway wet or contaminated? → Step 5.
**Verification sheet V-9.5 (page 13-33), alternates.**
- Step 1 (Confirm weight and landing distance); if it fails or is cancelled: use the quick landing distance table
- Step 2 (Select Config FULL if allowed; autobrake MEDIUM or HIGH); if it fails or is cancelled: Config 3 and a higher speed
- Step 3 (Touch down in the touchdown zone, no float); if it fails or is cancelled: go-around if the touchdown point is missed
- Step 4 (Reversers MAX; brakes smoothly); if it fails or is cancelled: manual braking
- Step 5 (Check brake temperature); if it fails or is cancelled: Section 3.4
**Safe-State Picture.** aircraft stopped within the runway; brake temperatures normal or handled under Section 3.4; overweight landing reported for inspection

## §9.6 EMERGENCY EVACUATION
Page: 9-07
Reference EM-9.6 · Phase: ground · Applies to: A320neo, A321neo
**Problem.** Fire, smoke or other danger requires an immediate evacuation of passengers.
**Alarms.** Captain's command; cabin PA; evacuation alarm; EVAC pushbutton light.
**Visible indications.** Fire warning; smoke visible; Captain decision; fire services standing by.
**Memory items.**
- PARKING BRAKE — SET
- ENG MASTERS — OFF
- ENG FIRE PUSHBUTTONS — PUSH (as required)
- EVACUATE command
**Actions.**
1. Captain: "EVACUATE, EVACUATE."
2. Cabin crew: open exits, direct passengers. Do not use exits with fire or smoke outside.
3. Cockpit: ATC and fire services notified; APU shut down if applicable.
4. Both pilots leave the aircraft after the checklist is completed.
**Practical solution.** Evacuation within 90 seconds is the design target (demo). Leave baggage. Use slides; do not use exits on the side of the fire.
**A320 vs A321.** A321 has four exit pairs (demo: two over-wing exits, two door pairs forward/aft, extra door pair at the rear). Cabin crew must brief which exit is active.
**AeroAssist follow-up questions.**
- Q: Is there fire or smoke outside the aircraft on one side? → Step 2.
- Q: Are passengers still on board? → Step 1.
**Verification sheet V-9.6 (page 13-34), alternates.**
- Step 1 (Parking brake SET); if it fails or is cancelled: chock the wheels via ground crew
- Step 2 (ENG MASTERS OFF; ENG FIRE pushbuttons PUSH as required); if it fails or is cancelled: shut down by the fire pushbuttons only
- Step 3 (Captain orders "EVACUATE, EVACUATE"); if it fails or is cancelled: PA and EVAC pushbutton; cabin crew shout the command
- Step 4 (Cabin crew open exits not blocked by fire and direct passengers); if it fails or is cancelled: use the other exits; do not use exits with fire or smoke outside
- Step 5 (Cockpit: ATC and fire services notified; both pilots leave); if it fails or is cancelled: use the cockpit window rope or the slide
**Safe-State Picture.** all passengers and crew out and moving away from the aircraft; fire services in attendance; no one aboard
