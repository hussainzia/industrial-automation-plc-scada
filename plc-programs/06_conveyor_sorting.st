(* ======================================================================
   06 - Conveyor Sorting (metal vs non-metal)
   An inductive sensor marks metal parts; a photo-eye further down sees every
   part. Metal parts are pushed off by a pneumatic cylinder when they reach
   the pusher. A FIFO queue keeps track of several parts on the belt at once.
   ====================================================================== *)
PROGRAM ConveyorSorting
VAR
    Start_PB       : BOOL;   (* %IX0.0 *)
    Stop_PB        : BOOL;   (* %IX0.1 NC *)
    Entry_Eye      : BOOL;   (* %IX0.2 photo-eye at the entry - every part *)
    Metal_Sensor   : BOOL;   (* %IX0.3 inductive sensor at the entry *)
    Pusher_Eye     : BOOL;   (* %IX0.4 photo-eye in front of the pusher *)

    Conveyor       : BOOL;   (* %QX0.0 *)
    Pusher         : BOOL;   (* %QX0.1 *)

    Running        : BOOL;
    EntryEdge      : R_TRIG;
    PusherEdge     : R_TRIG;
    PushTimer      : TP;     (* pusher stroke time *)

    Queue          : ARRAY[0..15] OF BOOL;   (* TRUE = metal *)
    Head, Tail     : INT := 0;
    Count          : INT := 0;
    MetalCount, OtherCount : DINT;
END_VAR

Running  := Stop_PB AND (Start_PB OR Running);
Conveyor := Running;

(* A part enters: remember whether it is metal *)
EntryEdge(CLK := Entry_Eye);
IF EntryEdge.Q AND Count < 16 THEN
    Queue[Tail] := Metal_Sensor;
    Tail := (Tail + 1) MOD 16;
    Count := Count + 1;
END_IF

(* The oldest part reaches the pusher: push it if it is metal *)
PusherEdge(CLK := Pusher_Eye);
IF PusherEdge.Q AND Count > 0 THEN
    IF Queue[Head] THEN
        PushTimer(IN := FALSE);          (* re-arm *)
        PushTimer(IN := TRUE, PT := T#600MS);
        MetalCount := MetalCount + 1;
    ELSE
        OtherCount := OtherCount + 1;
    END_IF
    Head := (Head + 1) MOD 16;
    Count := Count - 1;
ELSE
    PushTimer(IN := FALSE, PT := T#600MS);
END_IF

Pusher := PushTimer.Q;
END_PROGRAM
