import traci

sumo_cmd = [
    "sumo-gui",
    "-c",
    "../network/heavy_traffic.sumocfg"
]

traci.start(sumo_cmd)

last_phase = -1

while traci.simulation.getMinExpectedNumber() > 0:

    traci.simulationStep()

    current_time = traci.simulation.getTime()
    current_phase = traci.trafficlight.getPhase("J")

    # Only make a decision when the signal phase changes
    if current_phase == last_phase:
        continue

    last_phase = current_phase

    # Only make decisions during green phases
    if current_phase != 0 and current_phase != 2:
        continue

    # Count queued vehicles
    queues = {
        "N_in": 0,
        "S_in": 0,
        "E_in": 0,
        "W_in": 0
    }

    vehicles = traci.vehicle.getIDList()

    for vehicle in vehicles:

        road = traci.vehicle.getRoadID(vehicle)
        speed = traci.vehicle.getSpeed(vehicle)

        if road in queues and speed < 0.1:
            queues[road] += 1

    # Combine opposite directions
    ns_queue = queues["N_in"] + queues["S_in"]
    ew_queue = queues["E_in"] + queues["W_in"]

    print()
    print("===================================")
    print("Time:", current_time)
    print("Phase:", current_phase)
    print("N/S queue:", ns_queue)
    print("E/W queue:", ew_queue)

    # N/S green
    if current_phase == 0:

        if ew_queue > ns_queue:

            print("Decision: E/W needs priority")
            print("Action: Shorten N/S green")

            traci.trafficlight.setPhaseDuration("J", 5)

        elif ns_queue > ew_queue:

            print("Decision: N/S has more traffic")
            print("Action: Extend N/S green")

            traci.trafficlight.setPhaseDuration("J", 20)

        else:

            print("Decision: Queues are equal")
            print("Action: Keep normal timing")

    # E/W green
    elif current_phase == 2:

        if ns_queue > ew_queue:

            print("Decision: N/S needs priority")
            print("Action: Shorten E/W green")

            traci.trafficlight.setPhaseDuration("J", 5)

        elif ew_queue > ns_queue:

            print("Decision: E/W has more traffic")
            print("Action: Extend E/W green")

            traci.trafficlight.setPhaseDuration("J", 20)

        else:

            print("Decision: Queues are equal")
            print("Action: Keep normal timing")


traci.close()

print()
print("Heavy traffic adaptive controller completed.")