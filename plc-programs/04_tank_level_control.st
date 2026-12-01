(* ======================================================================
   04 - Tank Level Control: duty / standby pumps with alternation
   - 4-20 mA level transmitter (0-5 m) on an analog input, raw 0-27648
   - Pump-out station: start a pump at HIGH level, stop at LOW level (hysteresis)
   - Pumps alternate every cycle; standby pump starts if the duty pump fails
     or the level keeps rising to HIGH-HIGH
   - Alarms: transmitter fault, high-high, low-low
   ====================================================================== *)
PROGRAM TankLevelControl
VAR
    Level_Raw     : INT;     (* %IW64  4-20 mA -> 0..27648 *)
    Auto_Mode     : BOOL;    (* %IX0.0 *)
    P1_Fault      : BOOL;    (* %IX0.1 overload / VFD fault *)
    P2_Fault      : BOOL;    (* %IX0.2 *)
    Alarm_Ack     : BOOL;    (* %IX0.3 *)

    Pump1         : BOOL;    (* %QX0.0 *)
    Pump2         : BOOL;    (* %QX0.1 *)
    Alarm_Horn    : BOOL;    (* %QX0.2 *)

    Level_m       : REAL;    (* to SCADA *)
    SP_Start      : REAL := 3.5;   (* m - start pumping *)
    SP_Stop       : REAL := 1.0;   (* m - stop pumping *)
    SP_HighHigh   : REAL := 4.5;   (* m - assist pump + alarm *)
    SP_LowLow     : REAL := 0.5;   (* m - dry-run protection *)

    Pumping       : BOOL;
    DutyIsP1      : BOOL := TRUE;
    PumpingEdge   : F_TRIG;
    AlmTxFault, AlmHighHigh, AlmLowLow : BOOL;
    AlarmLatched  : BOOL;
END_VAR

(* --- Scale 0..27648 -> 0..5 m, detect broken transmitter (< ~3.6 mA) --- *)
Level_m    := INT_TO_REAL(Level_Raw) / 27648.0 * 5.0;
AlmTxFault := Level_Raw < -691;      (* ~3.6 mA on a Siemens-style 4-20 mA card *)

(* --- Hysteresis control --- *)
IF Auto_Mode AND NOT AlmTxFault THEN
    IF Level_m >= SP_Start THEN
        Pumping := TRUE;
    ELSIF Level_m <= SP_Stop THEN
        Pumping := FALSE;
    END_IF
ELSE
    Pumping := FALSE;
END_IF

(* --- Alternate duty pump at the end of every pumping cycle --- *)
PumpingEdge(CLK := Pumping);
IF PumpingEdge.Q THEN
    DutyIsP1 := NOT DutyIsP1;
END_IF

AlmHighHigh := Level_m >= SP_HighHigh AND NOT AlmTxFault;
AlmLowLow   := Level_m <= SP_LowLow  AND NOT AlmTxFault;

(* --- Pump outputs: duty pump, standby on duty failure or high-high --- *)
IF DutyIsP1 THEN
    Pump1 := Pumping AND NOT P1_Fault;
    Pump2 := (Pumping AND P1_Fault) OR (AlmHighHigh AND Auto_Mode);
ELSE
    Pump2 := Pumping AND NOT P2_Fault;
    Pump1 := (Pumping AND P2_Fault) OR (AlmHighHigh AND Auto_Mode);
END_IF

(* Dry-run protection overrides everything *)
IF AlmLowLow THEN
    Pump1 := FALSE;
    Pump2 := FALSE;
END_IF
Pump1 := Pump1 AND NOT P1_Fault;
Pump2 := Pump2 AND NOT P2_Fault;

(* --- Alarm horn: latched until acknowledged --- *)
IF AlmTxFault OR AlmHighHigh OR AlmLowLow OR P1_Fault OR P2_Fault THEN
    AlarmLatched := TRUE;
END_IF
IF Alarm_Ack THEN
    AlarmLatched := FALSE;
END_IF
Alarm_Horn := AlarmLatched;
END_PROGRAM
