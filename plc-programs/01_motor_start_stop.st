(* ======================================================================
   01 - Motor Start / Stop with seal-in, overload and E-stop
   IEC 61131-3 Structured Text (CODESYS / TwinCAT; Siemens SCL is similar)

   Wiring: Stop_PB and EStop_OK are NC contacts -> input is TRUE when healthy.
           Overload_OK is the NC auxiliary contact of the overload relay.
   The E-stop must ALSO cut the contactor coil through a safety relay;
   this PLC logic is only for indication and restart blocking.
   ====================================================================== *)
PROGRAM MotorStartStop
VAR
    (* Inputs *)
    Start_PB     : BOOL;   (* %IX0.0  NO push button *)
    Stop_PB      : BOOL;   (* %IX0.1  NC push button - TRUE = not pressed *)
    Overload_OK  : BOOL;   (* %IX0.2  NC overload contact - TRUE = healthy *)
    EStop_OK     : BOOL;   (* %IX0.3  from safety relay - TRUE = healthy *)
    Reset_PB     : BOOL;   (* %IX0.4  fault reset *)

    (* Outputs *)
    Motor_Run    : BOOL;   (* %QX0.0  main contactor *)
    Lamp_Run     : BOOL;   (* %QX0.1  green *)
    Lamp_Fault   : BOOL;   (* %QX0.2  red *)

    (* Internal *)
    Fault        : BOOL;
    StartEdge    : R_TRIG;
END_VAR

(* Latch a fault on overload or E-stop; clear it only with Reset when healthy *)
IF NOT Overload_OK OR NOT EStop_OK THEN
    Fault := TRUE;
ELSIF Reset_PB THEN
    Fault := FALSE;
END_IF

(* Start only on a fresh press, so a stuck button cannot auto-restart *)
StartEdge(CLK := Start_PB);

(* Classic seal-in rung *)
Motor_Run := Stop_PB AND NOT Fault AND (StartEdge.Q OR Motor_Run);

Lamp_Run   := Motor_Run;
Lamp_Fault := Fault;
END_PROGRAM
