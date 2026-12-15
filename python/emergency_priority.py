
import traci

SUMO_CMD = [
    "sumo-gui",
    "-c",
    "../network/heavy_traffic.sumocfg"
]

TLS_ID = "J"

EMERGENCY_TYPES = {"ambulance", "firetruck", "police"}

# Traffic-light phase IDs
NS_GREEN = 0
NS_YELLOW = 1
EW_GREEN = 2
EW_YELLOW = 3

# Incoming road -> required green phase
APPROACH_PHASES = {
    "N_in": NS_GREEN,
    "S_in": NS_GREEN,
    "E_in": EW_GREEN,
    "W_in": EW_GREEN,
}

# Correct yellow phase for each currently active green phase
GREEN_TO_YELLOW = {
    NS_GREEN: NS_YELLOW,
    EW_GREEN: EW_YELLOW,
}

# Minimum green time maintained while an emergency vehicle
# is still approaching or crossing the junction.
# This duration is renewed while priority remains active.
EMERGENCY_GREEN_SECONDS = 8

traci.start(SUMO_CMD)

print("\nEmergency priority controller started.")

# Emergency vehicle currently receiving priority
active_emergency = None
active_green = None

# Emergency vehicle waiting for a safe signal transition
pending_emergency = None
pending_green = None

# Avoid printing the same detection message repeatedly
last_reported = set()


while traci.simulation.getMinExpectedNumber() > 0:
    traci.simulationStep()

    now = traci.simulation.getTime()
    vehicle_ids = set(traci.vehicle.getIDList())

    # --------------------------------------------------
    # 1. Find emergency vehicles on incoming approaches
    # --------------------------------------------------
    emergency_here = []

    for vehicle_id in vehicle_ids:
        vehicle_type = traci.vehicle.getTypeID(vehicle_id)

        if vehicle_type not in EMERGENCY_TYPES:
            continue

        road_id = traci.vehicle.getRoadID(vehicle_id)

        if road_id not in APPROACH_PHASES:
            continue

        emergency_here.append(
            (vehicle_id, vehicle_type, road_id)
        )

        if vehicle_id not in last_reported:
            print(
                f"Detected {vehicle_type}: {vehicle_id} "
                f"approaching from {road_id} "
                f"at t={now:.1f}s"
            )
            last_reported.add(vehicle_id)

    # --------------------------------------------------
    # 2. Maintain priority for the active emergency
    # --------------------------------------------------
    if active_emergency is not None:

        # Check whether the vehicle still exists
        if active_emergency not in vehicle_ids:
            print(
                f"Emergency vehicle {active_emergency} "
                f"has left the simulation at t={now:.1f}s"
            )

            active_emergency = None
            active_green = None

        else:
            road_id = traci.vehicle.getRoadID(
                active_emergency
            )

            # Keep priority while the vehicle is still on
            # an incoming road or an internal junction edge.
            if (
                road_id in APPROACH_PHASES
                or road_id.startswith(":")
            ):
                current_phase = traci.trafficlight.getPhase(
                    TLS_ID
                )

                if current_phase == active_green:
                    # Renew the green duration while the
                    # emergency vehicle is approaching/crossing.
                    traci.trafficlight.setPhaseDuration(
                        TLS_ID,
                        EMERGENCY_GREEN_SECONDS
                    )

                else:
                    print(
                        f"WARNING: Signal left emergency "
                        f"green phase {active_green} at "
                        f"t={now:.1f}s. Check signal logic."
                    )

                # Do not start another priority request
                # while this emergency vehicle is active.
                continue

            # Vehicle has reached an outgoing road.
            # Release priority so the normal program can resume.
            print(
                f"Emergency vehicle {active_emergency} "
                f"cleared the junction at t={now:.1f}s"
            )

            current_phase = traci.trafficlight.getPhase(
                TLS_ID
            )

            if current_phase == active_green:
                traci.trafficlight.setPhaseDuration(
                    TLS_ID, 1
                )

            active_emergency = None
            active_green = None
            continue

    # --------------------------------------------------
    # 3. Handle an emergency waiting for a green phase
    # --------------------------------------------------
    if pending_emergency is not None:

        # Cancel if the vehicle disappeared before receiving
        # priority or has already left its approach/junction.
        if pending_emergency not in vehicle_ids:
            print(
                f"Pending emergency {pending_emergency} "
                f"no longer exists."
            )

            pending_emergency = None
            pending_green = None
            continue

        pending_road = traci.vehicle.getRoadID(
            pending_emergency
        )

        if (
            pending_road not in APPROACH_PHASES
            and not pending_road.startswith(":")
        ):
            print(
                f"Pending emergency {pending_emergency} "
                f"left the approach before priority "
                f"was granted."
            )

            pending_emergency = None
            pending_green = None
            continue

        current_phase = traci.trafficlight.getPhase(
            TLS_ID
        )

        # The desired green has now been reached.
        if current_phase == pending_green:
            active_emergency = pending_emergency
            active_green = pending_green

            traci.trafficlight.setPhaseDuration(
                TLS_ID,
                EMERGENCY_GREEN_SECONDS
            )

            print(
                f"Emergency priority granted to "
                f"{active_emergency}; green phase "
                f"{active_green} at t={now:.1f}s"
            )

            pending_emergency = None
            pending_green = None
            continue

        # If the conflicting direction has green, end it
        # through THAT green phase's corresponding yellow.
        if current_phase in GREEN_TO_YELLOW:
            yellow_phase = GREEN_TO_YELLOW[current_phase]

            print(
                f"Safe transition: phase {current_phase} "
                f"to yellow phase {yellow_phase} "
                f"at t={now:.1f}s"
            )

            traci.trafficlight.setPhase(
                TLS_ID, yellow_phase
            )

            traci.trafficlight.setPhaseDuration(
                TLS_ID, 3
            )

        # If already in a yellow phase, let it finish.
        # The controller checks again on the next step.
        continue

    # --------------------------------------------------
    # 4. Start a new emergency-priority request
    # --------------------------------------------------
    if emergency_here:

        vehicle_id, vehicle_type, road_id = emergency_here[0]
        desired_green = APPROACH_PHASES[road_id]

        current_phase = traci.trafficlight.getPhase(
            TLS_ID
        )

        print(
            f"DEBUG: {vehicle_id} on {road_id}, "
            f"current phase={current_phase}, "
            f"desired phase={desired_green}, "
            f"t={now:.1f}s"
        )

        # Remember the request so it is processed only once.
        pending_emergency = vehicle_id
        pending_green = desired_green

        if current_phase == desired_green:
            # Its direction already has green.
            active_emergency = vehicle_id
            active_green = desired_green

            traci.trafficlight.setPhaseDuration(
                TLS_ID,
                EMERGENCY_GREEN_SECONDS
            )

            pending_emergency = None
            pending_green = None

            print(
                f"Emergency vehicle {vehicle_id} already "
                f"has green phase {desired_green}; "
                f"priority hold started at t={now:.1f}s"
            )

        elif current_phase in GREEN_TO_YELLOW:
            # First clear the currently green direction.
            yellow_phase = GREEN_TO_YELLOW[current_phase]

            print(
                f"Emergency request for {vehicle_id}: "
                f"current phase {current_phase}, "
                f"switching to yellow phase {yellow_phase}"
            )

            traci.trafficlight.setPhase(
                TLS_ID, yellow_phase
            )

            traci.trafficlight.setPhaseDuration(
                TLS_ID, 3
            )

        # If a yellow phase is already active, the pending
        # request waits for the signal to progress safely.

traci.close()

print("\nEmergency priority simulation completed.")
