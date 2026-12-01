(* ======================================================================
   05 - Bottle Filling Machine (state machine)
   Conveyor moves bottles; when a bottle reaches the filler, the conveyor
   stops, the nozzle lowers, the valve fills for a set time, the nozzle rises
   and the conveyor restarts. Bottles are counted into cases of 12.
   ====================================================================== *)
PROGRAM BottleFilling
VAR
    Start_PB      : BOOL;    (* %IX0.0 *)
    Stop_PB       : BOOL;    (* %IX0.1 NC *)
    Bottle_Sensor : BOOL;    (* %IX0.2 photo-eye at the filler *)
    Nozzle_Down   : BOOL;    (* %IX0.3 cylinder end switch *)
    Nozzle_Up     : BOOL;    (* %IX0.4 cylinder end switch *)
    Case_Reset_PB : BOOL;    (* %IX0.5 operator removed the full case *)

    Conveyor      : BOOL;    (* %QX0.0 *)
    Nozzle_Lower  : BOOL;    (* %QX0.1 5/2 solenoid valve *)
    Fill_Valve    : BOOL;    (* %QX0.2 *)
    Case_Full     : BOOL;    (* %QX0.3 lamp *)

    Running       : BOOL;
    Step          : INT := 0;
    FillTimer     : TON;
    StepWatchdog  : TON;     (* fault if a step takes too long *)
    Fault         : BOOL;
    BottleCount   : CTU;
    BottleDone    : BOOL;
END_VAR

(* Stop filling new bottles while the case is full *)
Running := Stop_PB AND NOT Fault AND NOT Case_Full AND (Start_PB OR Running);
IF NOT Running THEN
    Step := 0;
END_IF

CASE Step OF
    0:  (* idle / move conveyor until a bottle is under the filler *)
        Conveyor := Running;
        Nozzle_Lower := FALSE;
        Fill_Valve := FALSE;
        IF Running AND Bottle_Sensor THEN
            Conveyor := FALSE;
            Step := 10;
        END_IF

    10: (* lower the nozzle *)
        Nozzle_Lower := TRUE;
        IF Nozzle_Down THEN
            Step := 20;
        END_IF

    20: (* fill for a fixed time *)
        Fill_Valve := TRUE;
        IF FillTimer.Q THEN
            Fill_Valve := FALSE;
            Step := 30;
        END_IF

    30: (* raise the nozzle *)
        Nozzle_Lower := FALSE;
        IF Nozzle_Up THEN
            Step := 40;
        END_IF

    40: (* move the full bottle away from the sensor *)
        Conveyor := TRUE;
        IF NOT Bottle_Sensor THEN
            Step := 0;
        END_IF
END_CASE

FillTimer(IN := Step = 20, PT := T#4S);

(* Watchdog: a cylinder that never reaches its end switch is a fault *)
StepWatchdog(IN := Step = 10 OR Step = 30, PT := T#3S);
IF StepWatchdog.Q THEN
    Fault := TRUE;
END_IF
IF Start_PB AND NOT Running THEN
    Fault := FALSE;          (* operator restart clears the fault *)
END_IF

BottleDone := Step = 40;
BottleCount(CU := BottleDone, RESET := Case_Reset_PB, PV := 12);
Case_Full := BottleCount.Q;
END_PROGRAM
