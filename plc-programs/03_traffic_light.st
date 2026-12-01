(* ======================================================================
   03 - Traffic Light (two roads) - state machine with one timer
   Road A: green 20 s -> yellow 3 s, then Road B: green 20 s -> yellow 3 s.
   Night mode flashes both yellows.
   ====================================================================== *)
PROGRAM TrafficLight
VAR
    Enable       : BOOL;   (* %IX0.0 system ON *)
    Night_Mode   : BOOL;   (* %IX0.1 flash yellow *)

    A_Red, A_Yellow, A_Green : BOOL;   (* %QX0.0 - %QX0.2 *)
    B_Red, B_Yellow, B_Green : BOOL;   (* %QX0.3 - %QX0.5 *)

    State        : INT := 0;
    StepTimer    : TON;
    StepTime     : TIME;
    Flash        : BLINK_PULSE;        (* see FB below *)
END_VAR

IF NOT Enable THEN
    State := 0;
END_IF

CASE State OF
    0: StepTime := T#20S;                               (* A green, B red *)
    1: StepTime := T#3S;                                (* A yellow, B red *)
    2: StepTime := T#20S;                               (* A red, B green *)
    3: StepTime := T#3S;                                (* A red, B yellow *)
END_CASE

StepTimer(IN := Enable AND NOT Night_Mode, PT := StepTime);
IF StepTimer.Q THEN
    State := (State + 1) MOD 4;
    StepTimer(IN := FALSE);                             (* restart timer *)
END_IF

Flash(Period := T#1S);

IF Night_Mode THEN
    A_Red := FALSE; A_Green := FALSE; A_Yellow := Flash.Q;
    B_Red := FALSE; B_Green := FALSE; B_Yellow := Flash.Q;
ELSE
    A_Green  := Enable AND State = 0;
    A_Yellow := Enable AND State = 1;
    A_Red    := NOT Enable OR State >= 2;
    B_Green  := Enable AND State = 2;
    B_Yellow := Enable AND State = 3;
    B_Red    := NOT Enable OR State <= 1;
END_IF
END_PROGRAM


(* Simple 50 % duty blinker *)
FUNCTION_BLOCK BLINK_PULSE
VAR_INPUT
    Period : TIME;
END_VAR
VAR_OUTPUT
    Q : BOOL;
END_VAR
VAR
    T : TON;
END_VAR
T(IN := NOT T.Q, PT := Period / 2);
IF T.Q THEN
    Q := NOT Q;
END_IF
END_FUNCTION_BLOCK
