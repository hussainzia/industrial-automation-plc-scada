(* ======================================================================
   07 - PID Temperature Control (heater with SSR, time-proportioned output)
   A PT100 transmitter gives the temperature; a PI(D) block computes 0-100 %
   heater power, which is turned into ON/OFF time inside a 2 s window
   (time-proportioning) to drive a solid-state relay.

   Most PLCs have a ready PID block (PID_Compact, PIDE, CODESYS PID); this
   version shows how one works.
   ====================================================================== *)
PROGRAM TemperatureControl
VAR
    Temp_Raw      : INT;      (* %IW64  4-20 mA -> 0..27648 = 0..200 degC *)
    Enable        : BOOL;     (* %IX0.0 *)
    Heater_SSR    : BOOL;     (* %QX0.0 *)

    Temp_C        : REAL;
    Setpoint_C    : REAL := 80.0;
    Pid           : PID_SIMPLE;
    Window        : TON;
    OnTime        : TIME;
END_VAR

Temp_C := INT_TO_REAL(Temp_Raw) / 27648.0 * 200.0;

Pid(Enable := Enable, SP := Setpoint_C, PV := Temp_C,
    Kp := 8.0, Ti := 120.0, Td := 0.0, CycleTime := 0.1);   (* call every 100 ms task *)

(* Time-proportioning: 2 s window, ON for Output % of it *)
Window(IN := NOT Window.Q, PT := T#2S);
OnTime := REAL_TO_TIME(Pid.Output / 100.0 * 2000.0);         (* CODESYS/TwinCAT: REAL ms -> TIME *)
Heater_SSR := Enable AND (Window.ET < OnTime);
END_PROGRAM


FUNCTION_BLOCK PID_SIMPLE
VAR_INPUT
    Enable    : BOOL;
    SP, PV    : REAL;
    Kp        : REAL;            (* proportional gain, % per degC *)
    Ti        : REAL;            (* integral time, s (0 = off) *)
    Td        : REAL;            (* derivative time, s *)
    CycleTime : REAL := 0.1;     (* s, must match the task interval *)
    OutMin    : REAL := 0.0;
    OutMax    : REAL := 100.0;
END_VAR
VAR_OUTPUT
    Output    : REAL;
END_VAR
VAR
    Error, LastPV, Integral, Deriv : REAL;
END_VAR

IF NOT Enable THEN
    Integral := 0.0;
    Output := 0.0;
    LastPV := PV;
    RETURN;
END_IF

Error := SP - PV;

IF Ti > 0.0 THEN
    Integral := Integral + Kp * Error * CycleTime / Ti;
    (* anti-windup: keep the integral inside the output range *)
    Integral := LIMIT(OutMin, Integral, OutMax);
END_IF

(* derivative on measurement avoids a kick when the set-point changes *)
Deriv := -Kp * Td * (PV - LastPV) / CycleTime;
LastPV := PV;

Output := LIMIT(OutMin, Kp * Error + Integral + Deriv, OutMax);
END_FUNCTION_BLOCK
