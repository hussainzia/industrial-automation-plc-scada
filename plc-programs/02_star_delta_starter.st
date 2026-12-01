(* ======================================================================
   02 - Star-Delta (Y-D) Starter
   Start in STAR (reduced current ~1/3 of DOL), switch to DELTA after
   T_Star, with a short dead time so star and delta are never on together.
   Also add an electrical interlock with the contactors' NC auxiliary contacts.
   ====================================================================== *)
PROGRAM StarDeltaStarter
VAR
    Start_PB     : BOOL;   (* %IX0.0 NO *)
    Stop_PB      : BOOL;   (* %IX0.1 NC - TRUE = not pressed *)
    Overload_OK  : BOOL;   (* %IX0.2 NC - TRUE = healthy *)

    K_Main       : BOOL;   (* %QX0.0 main contactor *)
    K_Star       : BOOL;   (* %QX0.1 star contactor *)
    K_Delta      : BOOL;   (* %QX0.2 delta contactor *)

    Run          : BOOL;
    T_Star       : TON;    (* time in star *)
    T_DeadTime   : TON;    (* gap between star OFF and delta ON *)
END_VAR

Run := Stop_PB AND Overload_OK AND (Start_PB OR Run);

T_Star(IN := Run, PT := T#7S);
T_DeadTime(IN := T_Star.Q, PT := T#100MS);

K_Main  := Run;
K_Star  := Run AND NOT T_Star.Q AND NOT K_Delta;
K_Delta := Run AND T_DeadTime.Q AND NOT K_Star;
END_PROGRAM
